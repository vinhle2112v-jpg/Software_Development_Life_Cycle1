"""Local planning CLI. Requires Python 3.10+ and sibling sdlc-design."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1] / "sdlc-design/scripts/design.py"
POLICY = json.loads((HERE.parent / "execution-policy.json").read_text(encoding="utf-8"))
FILES = ["plan.json", "registry.json", "review.json", "approval.json"]
ACTIVE = {"ASSIGNED", "IN_PROGRESS", "IMPLEMENTED", "VERIFYING", "REVIEWING"}
NEXT = {
    "READY": ["ASSIGNED", "CANCELLED"],
    "PLANNED": ["CANCELLED"],
    "ASSIGNED": ["IN_PROGRESS", "READY"],
    "IN_PROGRESS": ["PAUSED", "BLOCKED", "IMPLEMENTED"],
    "PAUSED": ["READY"],
    "BLOCKED": ["READY"],
    "IMPLEMENTED": ["VERIFYING"],
    "VERIFYING": ["VERIFICATION_FAILED", "REVIEWING"],
    "VERIFICATION_FAILED": ["READY"],
    "REVIEWING": ["CHANGES_REQUESTED", "COMPLETED"],
    "CHANGES_REQUESTED": ["READY"],
    "COMPLETED": ["REOPENED"],
    "REOPENED": ["READY"],
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fields(row, keys):
    for k in keys.split():
        check(isinstance(row.get(k), str) and row[k].strip(), f"Missing {k} in {row.get('id','record')}")


def number(n, minimum=0):
    check(type(n) is int and n >= minimum, f"Invalid integer: {n}")
    return n


def stamp(s):
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    check(dt.tzinfo, "Missing timezone")
    return dt


def index(rows):
    check(isinstance(rows, list), "Expected array")
    result = {}
    for row in rows:
        fields(row, "id")
        check(row["id"] not in result, "Duplicate ID "+row["id"])
        result[row["id"]] = row
    return result


def values(row, key, required=False):
    seq = row[key]
    check(isinstance(seq, list) and (seq or not required) and
          all(isinstance(v, str) and v.strip() for v in seq) and
          len(set(seq)) == len(seq), f"Invalid {key}")
    return set(seq)


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=p.parent, delete=False) as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(f.name, p)


def authority(tags):
    check(tags, "Missing action tags")
    for level in POLICY["precedence"]:
        if set(tags).intersection(POLICY[level]):
            if level == "agent" and not set(tags) <= set(POLICY["agent"]):
                return "approval"
            return level
    return "approval"


class Sources:
    def __init__(self, base):
        paths = read(base/"inputs.json")
        self.spec = base/paths["spec"]/"baseline"
        self.design = base/paths["design"]/"baseline"
        proc = subprocess.run([sys.executable, DESIGN, "verify", self.design.parent,
                               self.spec.parent], capture_output=True, text=True, encoding="utf-8")
        check(proc.returncode == 0, proc.stderr)
        self.doc = read(self.spec/"dossier.json")
        self.design_doc = read(self.design/"design.json")
        meta = self.doc["metadata"]
        scope = read(base/paths["scope"])
        check(scope["scope_id"] == meta["scope_id"] and scope["revision"] == meta["revision"]
              and scope["state"] == "HANDOFF_READY" and scope["confirmation_ref"] == meta["handoff_ref"],
              "Scope handoff mismatch")
        self.binding = dict(scope_id=scope["scope_id"], revision=scope["revision"],
                            scope_digest=sha(scope), spec_version=meta["version"],
                            spec_digest=self.design_doc["spec_digest"],
                            design_version=self.design_doc["version"],
                            design_digest=json.loads(proc.stdout)["checksum"])
        self.rows = {r["id"]: r for group in self.doc.values() if isinstance(group, list)
                     for r in group if isinstance(r, dict) and "id" in r}
        self.art = index(read(self.design/"registry.json")["artifacts"])
        self.decisions = index(self.design_doc["decisions"])
        self.cases = {}
        for artifact in self.art.values():
            if artifact["type"] == "test_plan":
                for cid, case in index(read(self.design/artifact["path"])["cases"]).items():
                    check(cid not in self.cases, "Duplicate case "+cid)
                    self.cases[cid] = case

    def package(self, task):
        selected = set(task["refs"])
        pending = list(selected)
        while pending:
            for ref in self.rows[pending.pop()].get("refs", []):
                if ref not in selected:
                    pending.append(ref)
                    selected.add(ref)
        docs = {}
        decisions = {}
        for aid in task["artifacts"]:
            row = self.art[aid]
            path = self.design/row["path"]
            docs[aid] = dict(entry=row, content=read(path) if path.suffix==".json" else row["path"])
            for key in row.get("decision_ids", []):
                decisions[key] = self.decisions[key]
        packet = dict(binding=self.binding, task=task, artifacts=docs, decisions=decisions,
                      records={k:self.rows[k] for k in sorted(selected)})
        packet["estimated_input_tokens"] = (len(encode(packet).encode())+2)//3
        check(packet["estimated_input_tokens"] <= task["budget"]["input"], "Context too large "+task["id"])
        return packet


def overlap(x, y):
    return x == y or x.startswith(y+"/") or y.startswith(x+"/")


def conflict(a, b):
    if a["profile"] == b["profile"]:
        return True
    for first, second in ((a,b),(b,a)):
        for x in first["write"]:
            if any(overlap(x,y) for y in second["read"]+second["write"]):
                return True
    return bool(set(a["resources"]).intersection(b["resources"]))


def graph(plan):
    tasks = index(plan["tasks"])
    milestones = list(index(plan["milestones"]))
    check(tasks and milestones, "Empty plan")
    slots = number(plan["slots"],1)
    edges = defaultdict(list)
    for key,t in tasks.items():
        hard = values(t,"depends_on")
        soft = values(t,"prefers")
        check((hard | soft) <= tasks.keys() and key not in hard | soft and not hard & soft,
              "Invalid dependency "+key)
        for dep in hard:
            check(milestones.index(tasks[dep]["milestone"]) <= milestones.index(t["milestone"]),
                  "Backward milestone "+key)
            edges[dep].append(key)
    done, waves, distance, paths = set(), [], {}, {}
    while len(done) < len(tasks):
        remaining = [k for k in tasks if k not in done]
        stage = min(milestones.index(tasks[k]["milestone"]) for k in remaining)
        ready = [k for k in remaining if milestones.index(tasks[k]["milestone"]) == stage
                 and set(tasks[k]["depends_on"]) <= done]
        check(ready, "Hard cycle: "+str(remaining))
        def order(k):
            return (tasks[k]["priority"], len(set(tasks[k]["prefers"])-done), -len(edges[k]), k)
        batch = []
        for k in sorted(ready,key=order):
            if any(conflict(tasks[k],tasks[x]) for x in batch):
                continue
            batch.append(k)
            parents = tasks[k]["depends_on"]
            prev = max(parents,key=distance.get) if parents else None
            distance[k] = number(tasks[k]["minutes"],1)+distance.get(prev,0)
            paths[k] = paths.get(prev,[])+[k]
            if len(batch) == slots:
                break
        waves.append(batch)
        done.update(batch)
    last = max(distance,key=distance.get)
    conflicts = [[x,y] for x in tasks for y in tasks if x<y and conflict(tasks[x],tasks[y])]
    return dict(waves=waves, critical_path=paths[last], critical_minutes=distance[last],
                wave_minutes=sum(max(tasks[k]["minutes"] for k in w) for w in waves),
                conflicts=conflicts, dependents={k:sorted(edges[k]) for k in tasks})


def impact(plan, changed, sources):
    affected = set(changed)
    records = {**sources.rows, **sources.art, **sources.cases}
    tasks = index(plan["tasks"])
    check(affected and affected <= records.keys() | tasks.keys() | sources.decisions.keys() | sources.cases.keys(),
          "Unknown change ID")
    while True:
        more = set()
        for key,row in records.items():
            refs = row.get("refs",[])+row.get("depends_on",[])+row.get("decision_ids",[])+row.get("acceptance_ids",[])+row.get("checks",[])
            if affected.intersection(refs):
                more.add(key)
        for key,t in tasks.items():
            refs = t["artifacts"]+t["refs"]+t["depends_on"]+[v["case"] for v in t["verification"]]
            if affected.intersection(refs):
                more.add(key)
        if more <= affected:
            break
        affected.update(more)
    return dict(review_tasks=sorted(affected & tasks.keys()), preserved_candidates=sorted(tasks.keys()-affected),
                review_artifacts=sorted(affected & sources.art.keys()))


def validate(plan, src):
    fields(plan,"version workspace_revision")
    check(plan["binding"] == src.binding,"Baseline mismatch")
    check(plan["contract_version"]=="1.0", "Invalid Task Contract")
    values(plan,"approvers",True)
    tasks = index(plan["tasks"])
    profiles = index(plan["profiles"])
    stages = index(plan["milestones"])
    stories = index(plan["stories"])
    for row in stages.values():
        fields(row,"exit")
    for row in stories.values():
        fields(row,"epic feature outcome")
    coverage,artifacts,cases,checks = set(),set(),set(),set()
    total = 0
    required = {r["id"] for g in ["requirements","rules","nfr","risks"] for r in src.doc[g]
                if g=="rules" or r.get("priority")=="must" or r.get("level") in ("HIGH","CRITICAL")}
    for task in tasks.values():
        fields(task,"title objective type priority_reason size confidence risk story milestone profile dependencies_reason")
        check(task["contract_version"]=="1.0" and task["priority"] in ("P0","P1","P2","P3"),"Invalid task")
        check(task["risk"] in ("low","medium","high","critical") and task["size"] in ("XS","S","M","L","XL"),"Invalid risk or size")
        check(task["story"] in stories and task["milestone"] in stages,"Bad hierarchy")
        for key in ["include","outputs","constraints","ready","done","escalate"]:
            values(task,key,True)
        for key in ["exclude","optional_context","resources","conditions"]:
            values(task,key)
        for path in values(task,"read") | values(task,"write"):
            check(not Path(path).is_absolute() and ".." not in Path(path).parts and
                  Path(path).as_posix()==path and path!="." and not set('*?[]\\:').intersection(path),"Bad path "+path)
        profile=profiles[task["profile"]]
        check(values(task,"capabilities",True)<=values(profile,"capabilities",True),"Missing capability")
        check(values(task,"permissions",True)<=values(profile,"permissions",True),"Permission denied")
        level=authority(values(task,"actions",True))
        check(level not in ("phase_1","phase_2","phase_3"),"Return to "+level)
        if level=="approval":
            fields(task,"authorization_ref")
        fields(task["checkpoint"],"trigger rollback recovery")
        refs=values(task,"refs",True)
        check(refs<=src.rows.keys(),"Bad refs")
        coverage.update(refs)
        docs=values(task,"artifacts",True)
        check(docs<=src.art.keys(),"Bad artifact")
        artifacts.update(docs)
        budget=task["budget"]
        costs=sum(number(budget[k]) for k in ["input","output","review","retry"])
        total+=costs
        number(budget["tool_calls"],1)
        low,likely,high = [number(x) for x in task["estimate_tokens"]]
        check(low<=likely<=high and likely<=costs,"Estimate inconsistent")
        src.package(task)
        requirements=index(task["verification"])
        check(requirements,"Missing checks")
        for key,v in requirements.items():
            fields(v,"case expected method evidence")
            check(key not in checks,"Duplicate verification ID")
            checks.add(key)
            case=src.cases[v["case"]]
            check(set(case["acceptance_ids"])<=refs,"Task missing AC")
            cases.add(v["case"])
    check(required<=coverage,"Uncovered requirements: "+str(sorted(required-coverage)))
    check(artifacts==src.art.keys(),"Uncovered artifacts: "+str(sorted(src.art.keys()-artifacts)))
    check(cases==src.cases.keys(),"Uncovered test cases")
    check(total<=number(plan["token_limit"],1),"Over project budget")
    for group,field in [(stages,"milestone"),(stories,"story")]:
        for key,row in group.items():
            members=[t for t in tasks.values() if t[field]==key]
            check(members,"Empty group "+key)
            check(sum(sum(t["budget"][n] for n in ("input","output","review","retry")) for t in members)
                  <=number(row["token_limit"],1),"Over budget "+key)
    conditions=index(src.design_doc["conditions"])
    tracked={item for t in tasks.values() for item in t["conditions"]}
    check(tracked<=conditions.keys(),"Unknown condition")
    for cid,c in conditions.items():
        if c["status"]=="open":
            if c["due_phase"]<=4:
                fields(plan["closed_conditions"],cid)
            else:
                check(cid in tracked,"Unassigned condition "+cid)
    check(plan["blockers"]==[],"Open blockers")
    schedule=graph(plan)
    return dict(schedule=schedule,total_tokens=total,coverage=sorted(coverage),
                tasks={k:dict(story=t["story"],milestone=t["milestone"],refs=t["refs"],
                       artifacts=t["artifacts"],depends_on=t["depends_on"],dependents=schedule["dependents"][k])
                       for k,t in tasks.items()})


def gate(base,src,mode):
    path = base/"baseline" if mode=="verify" else base
    plan = read(path/FILES[0])
    registry = validate(plan,src)
    files = {"plan.json":plan,"registry.json":registry,"execution-policy.json":POLICY}
    result = dict(digest=sha(files))
    if mode=="check":
        check(not (base/"baseline").exists(),"Create a new draft version")
        write(base/FILES[1],registry)
        return result
    check(read(path/FILES[1])==registry,"Rebuild registry")
    report = read(path/FILES[2])
    fields(report,"reviewer at")
    checked=stamp(report["at"])
    check(report["digest"]==result["digest"] and report["status"]=="PASS","Review required")
    for finding in index(report["findings"]).values():
        fields(finding,"severity owner evidence impact verification status")
        check(finding["status"]=="closed" or finding["severity"] in ("MINOR","INFO"),"Blocking finding")
    files[FILES[2]]=report
    result["review_digest"]=sha(files)
    if mode=="review":
        return result
    receipt=read(path/FILES[3])
    fields(receipt,"by at confirmation_ref")
    check(receipt["by"] in plan["approvers"] and receipt["status"]=="approved" and
          stamp(receipt["at"])>=checked,"Invalid approval")
    check(receipt["version"]==plan["version"] and receipt["scope_id"]==src.binding["scope_id"]
          and all(receipt[k]==v for k,v in result.items()),"Approval mismatch")
    files[FILES[3]]=receipt
    result["checksum"]=sha(files)
    if mode=="verify":
        check(read(path/"execution-policy.json")==POLICY and read(path/"checksum.json")==result,"Invalid snapshot")
        return result
    dest=base/"baseline"
    if dest.exists():
        check(gate(base,src,"verify")==result,"Existing baseline differs")
        return result
    tmp=Path(tempfile.mkdtemp(dir=base))
    try:
        for name,obj in files.items():
            write(tmp/name,obj)
        write(tmp/"checksum.json",result)
        check(all(read(base/name)==files[name] for name in FILES),"Inputs changed")
        check(Sources(base).binding==src.binding,"Source changed")
        os.rename(tmp,dest)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return result


def snapshot(plan, events):
    tasks=index(plan["tasks"])
    state={k:"PLANNED" for k in tasks}
    spent={k:dict(tokens=0,tool_calls=0) for k in tasks}
    checkpoints={}
    owners={}
    ready=set()
    for event in events:
        key=event["task"]
        if "to" in event:
            state[key]=event["to"]
            if state[key]=="ASSIGNED":
                owners[key]=event["actor"]
            if state[key] not in ACTIVE:
                owners.pop(key,None)
        if event.get("checkpoint"):
            checkpoints[key]=event["checkpoint"]
        for unit in spent[key]:
            spent[key][unit]+=event.get("usage",{}).get(unit,0)
    ranks={r["id"]:n for n,r in enumerate(plan["milestones"])}
    over_budget = []
    for key,t in tasks.items():
        budget = t["budget"]
        if spent[key]["tokens"] > sum(budget[k] for k in ("input","output","review","retry")) or spent[key]["tool_calls"] > budget["tool_calls"]:
            over_budget.append(key)
        if state[key] not in ("PLANNED","READY"):
            continue
        deps_ok=all(state[p]=="COMPLETED" for p in t["depends_on"])
        previous_ok=all(state[p]=="COMPLETED" for p in tasks if ranks[tasks[p]["milestone"]]<ranks[t["milestone"]])
        if deps_ok and previous_ok:
            state[key]="READY"
            if len(owners)<plan["slots"] and not any(conflict(t,tasks[other]) for other in owners):
                ready.add(key)
        else:
            state[key]="PLANNED"
    if sum(row["tokens"] for row in spent.values()) > plan["token_limit"]:
        ready.clear()
    return dict(status=state,available=sorted(ready.difference(over_budget)),over_budget=over_budget,reservations=owners,checkpoints=checkpoints,
                usage=spent,total_tokens=sum(row["tokens"] for row in spent.values()),events=len(events))


def transition(plan,events,event):
    tasks=index(plan["tasks"])
    before=snapshot(plan,events)
    fields(event,"id task actor")
    key=event["task"]
    t=tasks[key]
    status=before["status"][key]
    new=event.get("to")
    owner=before["reservations"].get(key)
    if owner and status!="REVIEWING":
        check(owner==event["actor"],"Reservation owner mismatch")
    if "to" in event:
        check(isinstance(new,str),"Missing transition")
    if "usage" in event:
        usage=event["usage"]
        check(usage["basis"] in ("measured","estimated"),"Missing usage basis")
        number(usage["tokens"])
        number(usage["tool_calls"])
    if "checkpoint" in event:
        cp=event["checkpoint"]
        fields(cp,"revision next_action")
        for field in ("files","completed","remaining","issues","verification"):
            values(cp,field)
    if status=="REVIEWING" and new not in ("COMPLETED","CHANGES_REQUESTED"):
        check(owner==event["actor"],"Reservation owner mismatch")
    if new is None:
        check(status in ACTIVE and ("usage" in event or "checkpoint" in event),"No running work")
    else:
        check(new in NEXT.get(status,[]),f"Invalid transition {status} -> {new}")
        if new=="ASSIGNED":
            check(key in before["available"] and event["profile"]==t["profile"],"Not available or wrong profile")
            fields(event,"readiness_ref")
        if new in ("PAUSED","BLOCKED"):
            check(event.get("checkpoint"),"Checkpoint required")
        if new=="READY" and status=="PAUSED":
            cp=before["checkpoints"][key]
            check(event["workspace_revision"]==cp["revision"] and event["files"]==cp["files"],"Reconcile workspace")
            fields(event,"reconciliation_ref")
        if new in ("REOPENED","CANCELLED","CHANGES_REQUESTED","VERIFICATION_FAILED"):
            fields(event,"reason")
        if new=="CANCELLED":
            check(not any(key in item["depends_on"] and before["status"][child]!="CANCELLED" for child,item in tasks.items()),"Replan dependents before cancellation")
        if new=="REOPENED":
            check(not any(before["status"][child] not in ("READY","PLANNED","CANCELLED")
                          for child,row in tasks.items() if key in row["depends_on"]),"Replan dependents first")
        if new=="REVIEWING":
            for test in t["verification"]:
                result=event["evidence"][test["id"]]
                check(result["result"]=="PASSED","Required verification failed")
                fields(result,"ref")
            fields(event,"scope_check_ref")
        if new=="COMPLETED":
            fields(event,"review_ref")
            check(event["actor"]!=owner,"Independent reviewer required")
    after=snapshot(plan,events+[event])
    used=after["usage"][key]
    limit=t["budget"]
    over=(used["tokens"]>sum(limit[k] for k in ("input","output","review","retry")) or
          used["tool_calls"]>limit["tool_calls"] or after["total_tokens"]>plan["token_limit"])
    if over:
        check(new in (None,"BLOCKED","PAUSED","READY","VERIFICATION_FAILED","CHANGES_REQUESTED"),
              "Budget exceeded. Record usage separately and replan.")
        after["warning"]="OVER_BUDGET: replan"
    return after


def execution(base,plan,digest,command,event=None):
    path=base/"execution"
    path.mkdir(exist_ok=True)
    db=sqlite3.connect(path/"state.sqlite",timeout=10)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, id TEXT UNIQUE, digest TEXT, at TEXT, payload TEXT)")
        rows=list(db.execute("SELECT digest,at,payload FROM events ORDER BY seq"))
        check(all(row[0]==digest for row in rows),"Events tied to another baseline")
        events=[json.loads(row[2]) for row in rows]
        if command=="history":
            result=[dict(at=row[1],plan_digest=row[0],event=e) for row,e in zip(rows,events)]
        elif command=="event":
            check(not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='implementation'").fetchone() or not db.execute("SELECT 1 FROM implementation LIMIT 1").fetchone(),"Use Phase 5 run.py for this plan")
            old=index(events).get(event["id"])
            if old:
                check(old==event,"Event ID reused with different payload")
                result=snapshot(plan,events)
            else:
                result=transition(plan,events,event)
                db.execute("INSERT INTO events(id,digest,at,payload) VALUES (?,?,?,?)",
                           (event["id"],digest,datetime.now(timezone.utc).isoformat(),encode(event)))
        else:
            result=snapshot(plan,events)
        db.commit()
        return result
    finally:
        db.close()


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("authority").add_argument("tags",nargs="+")
    for name in ("sources","graph","impact","delta","check","review","seal","verify","context","status","history","event"):
        cmd=sub.add_parser(name)
        cmd.add_argument("base",type=Path)
        if name=="impact":
            cmd.add_argument("changed",nargs="+")
        if name=="delta":
            cmd.add_argument("other",type=Path)
        if name=="context":
            cmd.add_argument("task")
        if name=="event":
            cmd.add_argument("payload",type=Path)
    args=parser.parse_args()
    mode=args.command
    if mode=="authority":
        return authority(args.tags)
    base=args.base
    if mode=="graph":
        return graph(read(base/"plan.json"))
    if mode=="history":
        sums=read(base/"baseline/checksum.json")
        return execution(base,read(base/"baseline/plan.json"),sums["checksum"],"history")
    src=Sources(base)
    if mode=="sources":
        return src.binding
    if mode in ("check","review","seal","verify"):
        return gate(base,src,mode)
    result=gate(base,src,"verify")
    plan=read(base/"baseline/plan.json")
    if mode=="impact":
        return impact(plan,args.changed,src)
    if mode=="delta":
        old=index(plan["tasks"])
        latest=read(args.other/"plan.json")
        check(latest["version"]!=plan["version"] and latest["binding"]["scope_id"]==plan["binding"]["scope_id"],"Wrong revision")
        new=index(latest["tasks"])
        return dict(added=sorted(new.keys()-old.keys()),removed=sorted(old.keys()-new.keys()),
                    changed=sorted(k for k in old.keys()&new.keys() if old[k]!=new[k]),
                    source_changed=latest["binding"]!=plan["binding"])
    check(sha({name: read(base/"baseline"/name) for name in FILES+["execution-policy.json"]})==result["checksum"],"Baseline changed")
    if mode=="context":
        return src.package(index(plan["tasks"])[args.task])
    return execution(base,plan,result["checksum"],mode,read(args.payload) if mode=="event" else None)


if __name__=="__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError,AttributeError,IndexError,sqlite3.Error) as error:
        sys.exit(f"BLOCKED: {error}")
