"""Phase 7 local change ledger and gate checks. No provider or scheduler."""

from pathlib import Path
import argparse, sys, json, sqlite3, os, re, tempfile, shutil, copy
from collections import deque

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME.parent / "sdlc-release/scripts"))
from release import (
    Release,
    validate,
    clean,
    fields,
    check,
    read,
    write,
    sha,
    stamp,
    utc,
    encode,
    values,
    number,
    imp,
)

POLICY = read(HOME / "change-policy.json")
PHASES = ["scope", "specification", "design", "plan", "implementation", "release"]
SKILLS = ["inception", "definition", "design", "planning", "implementation", "release"]
RECORDS = {
    "feedback": "source version summary expected actual",
    "issues": "source_ref classification severity priority confidence destination",
    "backlog": "category priority owner review_due status source_ref",
    "debt": "category reason risk owner review_due status source_ref",
    "problems": "symptom cause status owner source_ref",
    "actions": "owner due status criterion source_ref",
    "schedule": "owner next_due trigger source_ref status",
    "versions": "version status support_end source_ref",
    "compatibility": "consumer provider status evidence_ref",
    "knowledge": "topic summary version source_ref review_due",
    "postmortems": "incident_ref timeline_ref findings owner",
    "dependencies": "name version support_end source_ref",
    "lifecycle": "subject status owner authority_ref evidence_ref",
    "links": "source target relation reason",
}
READS = "status history trace impact route delta due changes check seal verify".split()
WRITES = "create triage analyze approve plan start phase evaluate learn close reopen invalidate checkpoint import-release".split()
TERMINAL = {"REJECTED", "CANCELLED", "DUPLICATE", "SUPERSEDED"}


def ident(s):
    check(
        isinstance(s, str) and re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", s),
        "Invalid ID",
    )
    return s


def report(root, ref):
    p = (root / ref).resolve()
    check(
        p.is_relative_to((root / "reports").resolve())
        and p.is_file()
        and p.stat().st_size,
        "Expected nonempty file inside reports",
    )
    return imp.digest(p)


def graph(state, base=None):
    links = []
    for a in state["links"].values():
        links.append((a["source"], a["target"], a["relation"], a["reason"]))
    for a in state["releases"].values():
        if not base or a["version"] == base:
            links.extend(a["edges"])
    for k in RECORDS:
        if k == "links":
            continue
        for a in state[k].values():
            for col in ["source_ref", "incident_ref", "supersedes"]:
                if col in a:
                    links.append((a[col], a["id"], "RELATED_TO", k))
    return links


def impact(state, seeds, base=None):
    adj = {}
    for src, dst, kind, reason in graph(state, base):
        adj.setdefault(src, []).append((dst, kind, reason))
    result = {k: dict(status="STALE", path=[k], reason="change seed") for k in seeds}
    todo = deque(seeds)
    while todo:
        node = todo.popleft()
        for dest, relation, reason in adj.get(node, []):
            soft = (
                relation in ("SOFT", "RELATED_TO")
                or result[node]["status"] == "CHECK_IMPACT"
            )
            if dest in result and (soft or result[dest]["status"] != "CHECK_IMPACT"):
                continue
            result[dest] = dict(
                status="CHECK_IMPACT" if soft else "REVIEW_REQUIRED",
                path=result[node]["path"] + [dest],
                reason=reason,
            )
            todo.append(dest)
    return dict(
        affected=result, unmapped=[k for k in seeds if k not in adj], unlisted="UNKNOWN"
    )


def route(c):
    phases = set(POLICY["routes"][c["category"]]) | set(c["additional_phases"])
    if c["release_required"]:
        phases.add(6)
    if c["level"] == "L5":
        phases.add(1)
    if c["level"] == "L4":
        phases.add(3)
    if c["level"] == "L3" and c["category"] in ("FEATURE", "BUSINESS_RULE_CHANGE"):
        phases.add(2)
    return dict(
        level=c["level"],
        entry=min(phases),
        phases=sorted(phases),
        skills=["sdlc-" + SKILLS[p - 1] for p in sorted(phases)],
        criteria=c["criteria"],
    )


def imported(path):
    rel = Release(path)
    result = rel.run("verify")
    rel.intake()
    edges = []
    rid = rel.id
    for row in read(rel.b / "traceability-matrix.json"):
        task = row["task"]
        for src in row["refs"] + row["artifacts"] + row["conditions"]:
            edges.append([src, task, "HARD", "Phase 5 trace"])
        for dest in row["executions"] + list(row["changes"]) + list(row["evidence"]):
            edges.append([task, dest, "HARD", "Phase 5 history"])
            edges.append([dest, rid, "HARD", "release " + rid])
        for v, case in row["cases"].items():
            for ac in case["acceptance"]:
                edges.append([ac, case["case"], "HARD", "AC"])
            edges.extend(
                [
                    [case["case"], v, "HARD", "test design"],
                    [v, task, "HARD", "verification"],
                ]
            )
    for a in rel.run("deployments"):
        edges.append([rid, a["deployment_id"], "HARD", "deployment"])
    for i, row in rel.run("incidents").items():
        if row["release"] == rid:
            edges.append([rid, i, "HARD", "incident"])
    return dict(
        id=rid,
        version=rel.r["version"],
        scope_id=rel.r["scope_id"],
        edges=edges,
        **result
    )


def trace(s, key):
    links = list(graph(s))
    for cid, change in s["changes"].items():
        c = change["contract"]
        for src in c["seeds"] + [c["origin_ref"]]:
            links.append((src, cid, "RELATED_TO", "Change request"))
        for dest in change["plans"] + list(change["after"].values()):
            links.append((cid, dest, "RELATED_TO", "Change cycle"))
    seen = {key}
    adj = {}
    for a, b, _, _ in links:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    q = deque(seen)
    while q:
        for other in adj.get(q.popleft(), set()) - seen:
            seen.add(other)
            q.append(other)
    return [a for a in links if a[0] in seen]


def fresh(contract, cycle, prev=None):
    return dict(
        contract=contract,
        cycle=cycle,
        status="PROPOSED" if not prev else "REOPENED",
        previous_closure=prev,
        plans=[],
        after=contract["baseline_before"].copy(),
        phases=[],
        gates=[1],
        reports={},
        usage=dict(tokens=0, minutes=0),
    )


def due(s, now):
    return [
        dict(registry=k, id=a["id"], due=a[col])
        for k in [
            "schedule",
            "actions",
            "debt",
            "backlog",
            "knowledge",
            "dependencies",
            "versions",
        ]
        for a in s[k].values()
        for col in ["next_due", "due", "review_due", "support_end"]
        if col in a
        and a.get("status") not in ("CLOSED", "RETIRED", "SUPERSEDED", "DISABLED")
        and stamp(a[col]) <= now
    ]


class Maintenance:
    def __init__(self, root):
        self.f = Path(root).resolve()
        self.cfg = read(self.f / "project.json")
        fields(self.cfg, "project_id scope_id")
        for k in ("operators", "reviewers", "approvers"):
            values(self.cfg, k, True)
        self.project = self.cfg["project_id"]
        check(
            type(self.cfg.get("simulation", False)) == bool,
            "Expected boolean simulation flag",
        )

    def run(self, cmd, arg=None, cycle=None):
        db = sqlite3.connect(self.f / "maintenance.sqlite", timeout=15)
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY,id TEXT UNIQUE,data TEXT,digest TEXT)"
            )
            s = {
                k: {}
                for k in [*RECORDS, "changes", "plans", "releases", "closures", "spent"]
            }
            history = []
            prev = sha(
                [self.project, self.cfg["scope_id"], self.cfg.get("simulation", False)]
            )
            seen = {}
            for data, h in db.execute("SELECT data,digest FROM ledger ORDER BY seq"):
                z = json.loads(data)
                check(
                    z["previous"] == prev and sha(z) == h, "History integrity mismatch"
                )
                history.append(z)
                seen[z["event"]["id"]] = z
                for k, updates in z["updates"].items():
                    s[k].update(updates)
                prev = h
            if (
                cmd in READS
                or cmd in RECORDS
                and not isinstance(arg, dict)
                or cmd == "plan"
                and arg is None
            ):
                return self.query(cmd, arg, cycle, s, history, prev)
            x = arg
            fields(x, "id op actor")
            clean(x)
            check(cmd in ["event", x["op"]], "Wrong event type")
            key = ident(x["id"])
            if key in seen:
                check(seen[key]["event"] == x, "Event ID conflict")
                return seen[key]["result"]
            op = x["op"]
            actor = x["actor"]
            check(op in WRITES or op in RECORDS, "Unknown operation")
            role = POLICY["roles"].get(op, "operators")
            check(actor in self.cfg[role], "Unauthorized actor for " + op)
            old = copy.deepcopy(s)
            result = self.apply(s, x, history)
            updates = {
                k: {i: v for i, v in m.items() if old[k].get(i) != v}
                for k, m in s.items()
                if old[k] != m
            }
            z = dict(
                previous=prev,
                at=utc().isoformat(),
                event=x,
                updates=updates,
                result=result,
                policy=sha([self.cfg, POLICY]),
            )
            db.execute(
                "INSERT INTO ledger(id,data,digest) VALUES(?,?,?)",
                (key, encode(z), sha(z)),
            )
            db.commit()
            return result
        finally:
            db.close()

    def query(self, cmd, arg, cycle, s, log, head):
        changes = s["changes"]
        if cmd == "status":
            return dict(
                simulation=self.cfg.get("simulation", False),
                project=self.project,
                changes={
                    k: dict(
                        cycle=a["cycle"],
                        status=a["status"],
                        outcome=a.get("outcome"),
                        after=a["after"],
                    )
                    for k, a in changes.items()
                },
                due=due(s, utc()),
                head=head,
                events=len(log),
                releases={k: v["version"] for k, v in s["releases"].items()},
            )
        if cmd == "history":
            return [
                dict(at=z["at"], event=z["event"], result=z["result"], digest=sha(z))
                for z in log
                if not arg or arg in encode(z["event"])
            ]
        if cmd == "due":
            return due(s, stamp(arg) if arg else utc())
        if cmd == "trace":
            key = ident(arg)
            return dict(
                relationships=trace(s, key),
                events=[z["event"]["id"] for z in log if key in encode(z["event"])],
                cycles=[item for item in s["closures"] if item.startswith(key + "@")],
            )
        if cmd == "impact":
            return (
                impact(
                    s,
                    changes[arg]["contract"]["seeds"],
                    changes[arg]["contract"]["baseline_before"]["release"],
                )
                if arg in changes
                else impact(s, [ident(arg)])
            )
        if cmd == "plan":
            return s["plans"]
        if cmd in RECORDS or cmd == "changes":
            if cmd == "knowledge" and not arg:
                return [
                    v
                    for v in s[cmd].values()
                    if v["status"] == "CURRENT" and stamp(v["review_due"]) > utc()
                ]
            return s[cmd][arg] if arg else s[cmd]
        a = changes[ident(arg)]
        if cmd == "route":
            return route(a["contract"])
        if cmd == "check":
            self.reports(a)
            return dict(
                status=a["status"],
                cycle=a["cycle"],
                gates=a["gates"],
                digest=sha(a),
                route=route(a["contract"]),
                remaining=[
                    p for p in route(a["contract"])["phases"] if p not in a["phases"]
                ],
                graph_current=a.get("impact")
                == impact(
                    s,
                    a["contract"]["seeds"],
                    a["contract"]["baseline_before"]["release"],
                ),
            )
        if cmd in ("seal", "verify", "delta"):
            n = number(cycle if cycle is not None else a["cycle"], 1)
            if cmd == "delta" and n == a["cycle"]:
                row = a
            else:
                row = s["closures"][arg + "@" + str(n)]
            if cmd == "delta":
                return {
                    k: dict(before=row["contract"]["baseline_before"][k], after=v)
                    for k, v in row["after"].items()
                    if v != row["contract"]["baseline_before"][k]
                }
            self.reports(row)
            dest = self.f / "changes" / arg / str(n) / "baseline"
            receipt = next(
                z for z in log if arg + "@" + str(n) in z["updates"].get("closures", {})
            )
            data = {
                "change.json": row,
                "closure.json": receipt["event"],
                "plans.json": [s["plans"][m] for m in row["plans"]],
                "head.json": dict(head=sha(receipt), project=self.project),
            }
            result = dict(
                simulation=self.cfg.get("simulation", False),
                change_id=arg,
                cycle=n,
                outcome=row["outcome"],
                checksum=sha(data),
            )
            data["checksum.json"] = result
            if cmd == "verify" or dest.exists():
                check(
                    all(read(dest / f) == v for f, v in data.items()),
                    "Snapshot mismatch",
                )
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                tmp = Path(tempfile.mkdtemp(dir=dest.parent))
                try:
                    for f, v in data.items():
                        write(tmp / f, v)
                    os.rename(tmp, dest)
                finally:
                    if tmp.exists():
                        shutil.rmtree(tmp)
            return result
        raise ValueError("Unknown command")

    def reports(self, a):
        for name, h in a["reports"].items():
            check(report(self.f, name) == h, "Evidence changed " + name)

    def record(self, s, x):
        k = x["op"]
        a = x["record"]
        fields(a, "id " + RECORDS[k])
        key = ident(a["id"])
        old = s[k].get(key)
        if old:
            check(k not in ("knowledge", "links", "feedback"), "Use a new ID")
            check(
                x.get("previous_digest") == sha(old), "Missing or stale record digest"
            )
            fields(x, "reason")
        for name in ["review_due", "next_due", "due", "support_end"]:
            if name in a:
                stamp(a[name])
        if k == "knowledge":
            if a.get("supersedes"):
                previous = s[k][a["supersedes"]]
                check(
                    previous["status"] != "SUPERSEDED"
                    and previous["topic"] == a["topic"],
                    "Knowledge chain mismatch",
                )
                previous.update(status="SUPERSEDED", superseded_by=key)
            a = dict(a, status="CURRENT")
        if k == "lifecycle":
            stages = [
                "ACTIVE",
                "DEPRECATION_PROPOSED",
                "DEPRECATED",
                "MIGRATION_PERIOD",
                "SUNSET",
                "REMOVAL_APPROVED",
                "REMOVED",
                "VERIFIED",
            ]
            check(
                a["status"] in stages
                and (
                    stages.index(a["status"]) == stages.index(old["status"]) + 1
                    if old
                    else a["status"] == "ACTIVE"
                ),
                "Lifecycle order",
            )
            if a["status"] in ["REMOVAL_APPROVED", "REMOVED"]:
                fields(a, "consumer_check_ref recovery_ref")
        if k == "postmortems":
            values(a, "action_refs", True)
        if k == "links":
            check(a["source"] != a["target"], "Self edge")
        if k == "compatibility":
            check(
                a["status"] in ["SUPPORTED", "PARTIAL", "UNSUPPORTED", "UNKNOWN"],
                "Bad compatibility",
            )
        if k in ["actions", "debt", "problems", "backlog"] and a["status"] == "CLOSED":
            fields(a, "evidence_ref reason")
        if k == "schedule" and old and a["next_due"] != old["next_due"]:
            fields(a, "last_result evidence_ref")
        s[k][key] = a
        return dict(id=key, registry=k, digest=sha(a))

    def apply(self, s, x, history):
        op = x["op"]
        actor = x["actor"]
        if op in RECORDS:
            return self.record(s, x)
        if op == "import-release":
            r = imported((self.f / x["path"]).resolve())
            check(
                r["scope_id"] == self.cfg["scope_id"] and r["id"] not in s["releases"],
                "Release mismatch or duplicate",
            )
            s["releases"][r["id"]] = r
            return dict(release_id=r["id"], checksum=r["checksum"])
        if op == "plan":
            m = x["contract"]
            validate(read(HOME / "maintenance-schema.json"), m)
            mid = ident(m["maintenance_id"])
            check(
                mid not in s["plans"]
                and m["project_id"] == self.project
                and stamp(m["window_start"]) < stamp(m["window_end"]),
                "Bad maintenance window or ID",
            )
            for ref in m["change_refs"]:
                a = s["changes"][ref["change_id"]]
                check(
                    a["cycle"] == ref["cycle"]
                    and a["status"] in ["APPROVED", "PLANNED"],
                    "Unapproved or wrong cycle",
                )
                check(
                    a["impact"]
                    == impact(
                        s,
                        a["contract"]["seeds"],
                        a["contract"]["baseline_before"]["release"],
                    ),
                    "Reassess impact",
                )
                if a["contract"]["category"] == "HOTFIX":
                    check(m["strategy"] == "EMERGENCY", "Hotfix needs emergency plan")
                a["plans"].append(mid)
                a.update(status="PLANNED")
                if 6 not in a["gates"]:
                    a["gates"].append(6)
            s["plans"][mid] = m
            s["spent"][mid] = dict(tokens=0, minutes=0)
            return dict(id=mid, changes=m["change_refs"])
        cid = ident(x["change_id"])
        a = s["changes"].get(cid)
        if op in ("create", "reopen"):
            c = x["contract"]
            validate(read(HOME / "change-schema.json"), c)
            check(
                c["change_id"] == cid
                and c["project_id"] == self.project
                and c["scope_id"] == self.cfg["scope_id"],
                "Wrong scope",
            )
            if op == "create":
                check(x.get("cycle", 1) == 1, "New change starts at 1")
                check(a is None, "Existing CR")
                a = fresh(c, 1)
            else:
                fields(x, "reason receipt")
                check(
                    a["status"] == "CLOSED" and a["cycle"] == x["cycle"], "Not closed"
                )
                prior = self.query("verify", cid, a["cycle"], s, history, None)
                check(
                    prior["checksum"] == x["previous_checksum"]
                    and prior["cycle"] == a["cycle"],
                    "Previous closure required",
                )
                check(
                    c["baseline_before"] == a["after"] or x.get("reconciliation_ref"),
                    "Reconcile baseline",
                )
                a = fresh(c, a["cycle"] + 1, prior)
            s["changes"][cid] = a
        else:
            check(
                a and a["cycle"] == number(x["cycle"], 1) and a["status"] != "CLOSED",
                "Missing, closed or stale cycle",
            )
            self.transition(s, a, x)
        return dict(
            change_id=cid,
            cycle=a["cycle"],
            status=a["status"],
            digest=sha(a),
            gates=a["gates"],
        )

    def transition(self, s, a, x):
        op = x["op"]
        status = a["status"]
        actor = x["actor"]
        c = a["contract"]
        cid = c["change_id"]
        if op in ["approve", "start", "phase", "evaluate"] or (
            op == "close" and status == "VERIFIED"
        ):
            check(a["issue"] == s["issues"][a["issue"]["id"]], "Reassess updated issue")

        def need(*allowed):
            check(status in allowed, "Invalid transition " + status + " -> " + op)

        def gate(n):
            if n not in a["gates"]:
                a["gates"].append(n)

        def proof():
            name = x["report"]
            h = report(self.f, name)
            check(name not in a["reports"], "Use a new evidence file")
            a["reports"][name] = h
            return dict(path=name, digest=h)

        if op == "triage":
            need("PROPOSED", "REOPENED")
            fields(x, "issue_id")
            issue = s["issues"][x["issue_id"]]
            check(
                issue["source_ref"] == c["origin_ref"] or x.get("link_ref"),
                "Issue origin mismatch",
            )
            a.update(issue=issue, status="TRIAGED")
            gate(2)
        elif op == "analyze":
            need("TRIAGED", "DEFERRED", "ANALYZING")
            fields(x, "assessment_ref rationale coverage_ref")
            check(x["route"] == route(c), "Route mismatch")
            if a["issue"] != s["issues"][a["issue"]["id"]]:
                fields(x, "triage_review_ref")
                a["issue"] = copy.deepcopy(s["issues"][a["issue"]["id"]])
            if c["category"] == "HOTFIX":
                fields(x, "mitigation_ref incident_ref")
            a.update(
                impact=impact(s, c["seeds"], c["baseline_before"]["release"]),
                assessment=x["assessment_ref"],
                route=x["route"],
                analysis_ref=x["coverage_ref"],
                rationale=x["rationale"],
                status="AWAITING_APPROVAL",
            )
            gate(3)
            gate(4)
        elif op == "approve":
            need("AWAITING_APPROVAL")
            fields(x, "decision receipt reason")
            check(
                x["digest"] == sha(a)
                and a["impact"]
                == impact(s, c["seeds"], c["baseline_before"]["release"]),
                "Stale approval",
            )
            choice = x["decision"]
            check(
                choice in TERMINAL | {"DEFERRED", "APPROVED", "ANALYZING"},
                "Unknown decision",
            )
            allowed = self.cfg.get("category_approvers", {}).get(
                c["category"], self.cfg["approvers"]
            )
            check(actor in allowed, "Wrong decision authority")
            if choice == "DUPLICATE":
                fields(x, "duplicate_of")
                check(
                    x["duplicate_of"] != cid and x["duplicate_of"] in s["changes"],
                    "Unknown duplicate",
                )
            a.update(status=choice, decision=x)
            if choice in TERMINAL | {"APPROVED"}:
                gate(5)
        elif op == "invalidate":
            fields(x, "reason")
            need(
                "TRIAGED",
                "ANALYZING",
                "AWAITING_APPROVAL",
                "DEFERRED",
                "APPROVED",
                "PLANNED",
                "IN_PROGRESS",
                "IMPLEMENTED",
                "RELEASED",
                "OBSERVING",
                "VERIFIED",
                "CHANGES_REQUESTED",
            )
            for k in x.get("knowledge_ids", []):
                rec = s["knowledge"][k]
                if rec["status"] == "CURRENT":
                    rec["status"] = "REVIEW_REQUIRED"
            if "contract" in x:
                new = x["contract"]
                validate(read(HOME / "change-schema.json"), new)
                check(
                    all(
                        new[k] == c[k]
                        for k in ("project_id", "scope_id", "change_id", "origin_ref")
                    ),
                    "Wrong change revision",
                )
                if new["baseline_before"] != c["baseline_before"]:
                    fields(x, "reconciliation_ref")
                a["contract"] = c = new
            a.update(
                status="ANALYZING",
                gates=[n for n in a["gates"] if n <= 2],
                plans=[],
                phases=[],
                after=c["baseline_before"].copy(),
                reports={},
                usage=dict(tokens=0, minutes=0),
            )
            for k in (
                "decision",
                "evaluation",
                "knowledge",
                "operator",
                "impact",
                "route",
                "assessment",
                "checkpoint",
                "maintenance_id",
                "steps",
                "outcome",
                "release_id",
                "restoration",
                "release_outcome",
            ):
                a.pop(k, None)
        elif op == "start":
            need("PLANNED")
            check(
                x["maintenance_id"] in a["plans"]
                and a["impact"]
                == impact(s, c["seeds"], c["baseline_before"]["release"]),
                "Plan or impact changed",
            )
            fields(x, "authority_ref")
            check(a["decision"]["actor"] != actor, "Separate operator from approver")
            if not self.cfg.get("simulation"):
                m = s["plans"][x["maintenance_id"]]
                check(
                    stamp(m["window_start"]) <= utc() <= stamp(m["window_end"]),
                    "Outside maintenance window",
                )
            a.update(
                operator=actor,
                maintenance_id=x["maintenance_id"],
                status="IN_PROGRESS",
                steps=[],
            )
        elif op in ("phase", "checkpoint"):
            need("IN_PROGRESS")
            check(actor == a["operator"], "Operator mismatch")
            mid = a["maintenance_id"]
            m = s["plans"][mid]
            usage = a["usage"]
            for key in ("tokens", "minutes"):
                delta = number(x["usage"][key])
                usage[key] += delta
                s["spent"][mid][key] += delta
            if op == "checkpoint":
                fields(x, "revision next_action")
                a["checkpoint"] = x
                return
            check(
                a["impact"] == impact(s, c["seeds"], c["baseline_before"]["release"]),
                "Impact changed",
            )
            for k, limit in [("tokens", "token_limit"), ("minutes", "effort_minutes")]:
                check(
                    s["spent"][mid][k] <= m["budget"][limit],
                    "Budget exceeded. Record checkpoint and replan",
                )
            n = number(x["phase"], 1)
            check(n == a["route"]["phases"][len(a["phases"])], "Unexpected phase")
            fields(x, "revision receipt")
            if n == 6:
                check(x["revision"] == m["target_version"], "Wrong release version")
                if self.cfg.get("simulation") is not True:
                    release = s["releases"][x["release_id"]]
                    a["release_id"] = x["release_id"]
                    check(
                        release["version"] == x["revision"]
                        and release["outcome"]
                        in ["RELEASED", "ROLLED_BACK", "RECOVERED"]
                        and release["checksum"] == x["receipt"],
                        "Unverified release",
                    )
                    a["release_outcome"] = release["outcome"]
                    if release["outcome"] != "RELEASED":
                        fields(x, "recovery_ref actual_version")
                        a["restoration"] = dict(
                            reference=x["recovery_ref"], version=x["actual_version"]
                        )
            a["steps"].append(
                dict(
                    phase=n,
                    receipt=x["receipt"],
                    evidence=proof(),
                    revision=x["revision"],
                )
            )
            a["after"][PHASES[n - 1]] = x["revision"]
            if "restoration" in a:
                a["after"]["release"] = a["restoration"]["version"]
            a["phases"].append(n)
            if a["phases"] == a["route"]["phases"]:
                gate(7)
                a["status"] = (
                    "OBSERVING"
                    if "restoration" in a
                    else ("RELEASED" if n == 6 else "IMPLEMENTED")
                )
        elif op == "evaluate":
            need("RELEASED", "IMPLEMENTED", "OBSERVING")
            check(actor != a["operator"], "Reviewer must be independent")
            check(set(x["results"]) == set(c["criteria"]), "Incomplete criteria")
            for row in x["results"].values():
                fields(row, "before after verdict evidence_ref")
            verdicts = {v["verdict"] for v in x["results"].values()}
            check(
                verdicts <= {"PASS", "FAIL", "UNKNOWN", "REGRESSION"}, "Invalid verdict"
            )
            outcome = x["outcome"]
            if "restoration" in a:
                check(
                    outcome not in ("EFFECTIVE", "PARTIALLY_EFFECTIVE"),
                    "Release not applied",
                )
            if outcome == "EFFECTIVE":
                check(verdicts == {"PASS"}, "Objectives not met")
            elif outcome == "PARTIALLY_EFFECTIVE":
                check(verdicts == {"PASS", "FAIL"}, "Need partial evidence")
            elif outcome == "REGRESSION_DETECTED":
                check("REGRESSION" in verdicts, "No regression")
            elif outcome == "INEFFECTIVE":
                check("FAIL" in verdicts, "No failing criterion")
            else:
                check(
                    outcome in ["OBSERVATION_REQUIRED", "INSUFFICIENT_EVIDENCE"],
                    "Outcome",
                )
            self.reports(a)
            a.update(
                evaluation=dict(
                    outcome=outcome, results=x["results"], actor=actor, proof=proof()
                )
            )
            if outcome in ["OBSERVATION_REQUIRED", "INSUFFICIENT_EVIDENCE"]:
                a["status"] = "OBSERVING"
            elif outcome in ["REGRESSION_DETECTED", "INEFFECTIVE"]:
                a["status"] = "CHANGES_REQUESTED"
            else:
                a["status"] = "VERIFIED"
                gate(8)
        elif op == "learn":
            need("VERIFIED", "CHANGES_REQUESTED")
            kn = s["knowledge"][x["knowledge_id"]]
            check(
                kn["status"] == "CURRENT"
                and stamp(kn["review_due"]) > utc()
                and kn["source_ref"] == cid,
                "Knowledge mismatch",
            )
            a["knowledge"] = copy.deepcopy(kn)
            gate(9)
        elif op == "close":
            need("VERIFIED", "CHANGES_REQUESTED", *TERMINAL)
            fields(x, "receipt reason outcome")
            check(
                x["digest"] == sha(a) and actor != a.get("operator"), "Invalid closure"
            )
            check(
                actor
                in self.cfg.get("category_approvers", {}).get(
                    c["category"], self.cfg["approvers"]
                ),
                "Closure authority",
            )
            result = x["outcome"]
            if status in TERMINAL:
                check(result == status, "Wrong branch")
            else:
                self.reports(a)
                check(
                    9 in a["gates"]
                    and s["knowledge"][a["knowledge"]["id"]] == a["knowledge"]
                    and stamp(a["knowledge"]["review_due"]) > utc(),
                    "Refresh knowledge",
                )
                if status == "VERIFIED":
                    check(
                        a["impact"]
                        == impact(s, c["seeds"], c["baseline_before"]["release"]),
                        "Impact changed",
                    )
                    expected = (
                        "SUCCESSFUL"
                        if a["evaluation"]["outcome"] == "EFFECTIVE"
                        else "PARTIAL_ACCEPTED"
                    )
                    check(result == expected, "Wrong outcome")
                else:
                    check(result in ("ROLLED_BACK", "UNSUCCESSFUL"), "Invalid outcome")
                if result != "SUCCESSFUL":
                    fields(x, "followup_ref owner")
                if result == "ROLLED_BACK":
                    fields(x, "recovery_ref")
                    a["after"]["release"] = a.get("restoration", {}).get(
                        "version", c["baseline_before"]["release"]
                    )
            gate(10)
            a.update(status="CLOSED", outcome=result, closure=x)
            s["closures"][cid + "@" + str(a["cycle"])] = copy.deepcopy(a)
        else:
            raise ValueError("Unknown transition")


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=sorted(set(READS + WRITES + list(RECORDS) + ["event"]))
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument("arg", nargs="?")
    parser.add_argument("--cycle", type=int)
    args = parser.parse_args()
    try:
        val = args.arg
        if args.command not in READS and val and val.endswith(".json"):
            val = read(Path(val))
        print(
            json.dumps(
                Maintenance(args.folder).run(args.command, val, args.cycle),
                ensure_ascii=False,
                indent=2,
            )
        )
    except (
        OSError,
        ValueError,
        KeyError,
        AttributeError,
        TypeError,
        IndexError,
        sqlite3.Error,
        OverflowError,
    ) as err:
        sys.exit("BLOCKED " + str(err))
