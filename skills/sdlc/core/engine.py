"""SDLC 10 local coordinator. All external work belongs to a verified host."""

from . import optimize as opt
import time
import sys, json, re, unicodedata, subprocess, hashlib
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parents[1] / "shared/governance-contract"))
from govern import Ledger, require, load, B, C, sha, encoded


def reg(k):
    return load(D / "registry" / (k + ".json"))


S = reg("skills")
ROOT = reg("entrypoints")
INT = reg("intents")
A = ["read", "draft", "write", "release"]
T = ["EXPLORATORY", "LIGHTWEIGHT", "STANDARD", "HIGH_ASSURANCE", "REGULATED"]


def validate(s, x):
    if s is True:
        return
    if "const" in s:
        require(x == s["const"], "bad version")
        return
    typ = s["type"]
    require(
        type(x)
        == {
            "object": dict,
            "array": list,
            "string": str,
            "integer": int,
            "boolean": bool,
        }[typ],
        typ + " required",
    )
    if typ == "object":
        require(set(s.get("required", [])) <= x.keys(), "missing fields")
        for k, v in x.items():
            sub = s.get("properties", {}).get(k, s.get("additionalProperties"))
            require(sub, "unexpected " + k)
            validate(sub, v)
    elif typ == "array":
        for v in x:
            validate(s["items"], v)
    elif typ == "string":
        require(
            s.get("minLength", 0) <= len(x) <= s.get("maxLength", 512)
            and x in s.get("enum", [x]),
            "invalid field",
        )
    elif typ == "integer":
        require(s["minimum"] <= x <= s.get("maximum", 10**12), "range")


def check(n, x):
    validate(load(D / "contracts" / (n + ".schema.json")), x)
    return x


def example(n):
    return check(n, load(D / "examples" / (n + ".json")))


def digest(x):
    return sha(encoded(x))


def onboard(path, scope):
    p = Path(path).resolve()
    require(p.is_dir(), "workspace missing")
    seen = [
        n
        for n in [".git", "src", "pyproject.toml", "package.json", "README.md", ".spec"]
        if (p / n).exists()
    ]
    kind = (
        "existing"
        if (p / ".spec/definition").is_dir()
        else "partial" if ".spec" in seen else "legacy" if any(p.iterdir()) else "new"
    )
    return check(
        "project",
        dict(
            version="1.0",
            id=p.name or "project",
            scope=scope,
            environment="local",
            revision="UNVERIFIED",
            kind=kind,
            profile="STANDARD",
            risk="STANDARD",
            baselines={},
            observations=["OBSERVED " + n for n in seen],
        ),
    )


def revision(path):
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(path), *args], stderr=subprocess.DEVNULL
        )

    require(not git("status", "--porcelain"), "dirty workspace")
    return git("rev-parse", "HEAD").decode().strip()


def resolve(p):
    check("project", p)
    keys = sorted(p["baselines"])
    require(
        keys == [str(i + 1) for i in range(len(keys))] and len(keys) <= 6,
        "noncontiguous or ambiguous baselines",
    )
    return len(keys)


def profile(p, text):
    return T[
        max(
            T.index(p["profile"]),
            T.index(p["risk"]),
            (
                3
                if any(
                    w.strip() and w.casefold() in text.casefold()
                    for w in p.get("risk_terms", [])
                )
                or re.search("dữ liệu cá nhân|production", text.lower())
                else 0
            ),
        )
    ]


PAT = [
    ("incident", "sự cố|production.*(sai|lỗi|sập)|outage"),
    ("impact", "ảnh hưởng|tác động"),
    ("trace", "truy vết|truy xuất"),
    ("history", "lịch sử|tại sao"),
    ("pause", "tạm dừng|tạm ngưng"),
    ("read", "giải thích|mô tả hiện trạng"),
    ("status", "trạng thái|tiến độ"),
    ("resume", "tiếp tục|khôi phục phiên"),
    ("research", "nghiên cứu|research"),
    ("feasibility", "khả thi"),
    ("onboard", "tiếp nhận"),
    ("review", "review|đánh giá code"),
    ("test", "kiểm thử|chạy test"),
    ("retire", "ngừng sử dụng"),
    ("fix", "sửa lỗi|vá lỗi"),
    ("feature", r"thêm (tính năng|đăng nhập|chức năng|phương thức)"),
    ("change", "thay đổi|đổi (quyền|màu|tên|giao diện)"),
    ("release", "phát hành|deploy"),
    ("implement", "viết code|lập trình|triển khai code|hiện thực"),
    ("plan", "lập kế hoạch|chia task"),
    ("design", "thiết kế|kiến trúc"),
    ("specify", "đặc tả|yêu cầu nghiệp vụ"),
    ("init", "ý tưởng|xây dựng|tạo app"),
    ("clarify", "làm rõ"),
    ("optimize", "tối ưu"),
    ("maintain", "bảo trì"),
]


def analyze(q):
    check("request", q)
    text = unicodedata.normalize("NFC", q["text"].lower())
    hits = [k for k, v in PAT if re.search(v, text)]
    if "read" in hits:
        hits = [k for k in hits if k != "design"]
    if "pause" in hits:
        hits = [k for k in hits if k != "status"]
    chosen = q["intent"] if q["intent"] != "auto" else next(iter(hits), "unknown")
    if re.search(
        "chỉ (phân tích|nghiên cứu|xem)|chưa (sửa|code|viết|triển khai)|không (sửa|code|triển khai)|read.only",
        text,
    ):
        require(q["mode"] == "read", "analysis only")
    if (
        q["intent"] == "auto"
        and len(hits) > 1
        and not any(
            k in hits
            for k in ["impact", "incident", "history", "trace", "status", "research"]
        )
    ):
        raise ValueError("NEEDS_INPUT: multiple goals, select explicit intent")
    if chosen in ("read", "pause"):
        require(q["mode"] == "read", "preview only")
    if chosen == "unknown":
        raise ValueError("NEEDS_INPUT: clarify goal")
    require(chosen in INT or chosen in B and chosen != "sdlc", "unknown intent")
    return dict(primary=chosen, candidates=hits, mode=q["mode"])


def references(source, target, state, stack, remaining):
    mode = reg("references")[source][target]
    require(state in ["valid", "invalid", "missing", "stale"], "reference state")
    if mode == "ESCALATE":
        return mode
    if state == "valid":
        return "READ"
    if state == "invalid":
        return "BLOCK"
    if mode == "VERIFY":
        mode = S[source]["reference_resolution"].get(target, {}).get(state, "BLOCK")
    if mode == "CALL" and (
        target in stack or len(stack) >= opt.CONFIG["limits"]["depth"] or remaining <= 0
    ):
        return "BLOCK"
    return "NEEDS_INPUT" if mode == "READ" else mode


def change_route(c):
    require(
        c["level"] in ["L0", "L1", "L2", "L3", "L4", "L5"]
        and c.get("release_required", "false") in ["true", "false"],
        "change classification",
    )
    extra = [int(i) for i in c.get("additional_phases", "").split(",") if i]
    require(set(extra) <= set(range(1, 7)), "unknown phase")
    sys.path.insert(0, str(D.parent / "sdlc-maintenance/scripts"))
    from maintenance import route

    return route(
        dict(
            category=c["category"],
            level=c["level"],
            release_required=c.get("release_required") == "true",
            additional_phases=extra,
            criteria=[c["criteria"]],
        )
    )["skills"]


def graph(nodes):
    done = set()
    for x in nodes:
        require(
            x["skill"] in B and x["id"] not in done and set(x["needs"]) <= done,
            "invalid DAG",
        )
        done.add(x["id"])
    return nodes


def plan(q, p):
    count = resolve(p)
    require(q["scope"] == p["scope"], "scope mismatch")
    info = analyze(q)
    k = info["primary"]
    process = q.get("process", {})
    opt.boundary(q, [])
    if (
        process.get("changed")
        and count
        and k in ("init", "specify", "design", "plan", "implement", "release")
    ):
        raise ValueError("CHANGED_INPUT: revalidate baselines or use change")
    skip = []
    seq = []
    reason = "direct goal"
    stop = "goal"
    if k in ("change", "feature", "fix"):
        seq = [ROOT[6]]
        if q["change"]:
            seq += change_route(q["change"]) + ["sdlc-change-closure"]
            reason = "Phase 7 classification"
        else:
            stop = "classify before replanning"
    elif k in ["init", "specify", "design", "plan", "implement", "release"]:
        end = ROOT.index(INT[k]) + 1
        seq = ROOT[count:end]
        skip = ROOT[: min(count, end)]
        reason = "missing baseline"
        if not seq:
            stop = "verify existing baseline"
    elif INT.get(k) == "sdlc":
        stop = "local query " + k
    else:
        seq = [INT.get(k, k)]
    nodes = []
    for j, n in enumerate(seq):
        action = q["mode"]
        if k in [
            "review",
            "research",
            "impact",
            "incident",
            "feasibility",
            "audit",
            "verify",
            "onboard",
            "test",
        ]:
            action = "read"
        if S[n]["phase"] < 5 and action in ["write", "release"]:
            action = "draft"
        if S[n]["phase"] != 6 and action == "release":
            action = "write"
        nodes.append(
            dict(
                id="N" + str(j + 1),
                skill=n,
                action=action,
                needs=["N" + str(j)] if j else [],
                reason=reason,
            )
        )
    return check(
        "workflow",
        dict(
            version="1.0",
            id=q["id"],
            scope=p["scope"],
            intent=k,
            profile=profile(p, q["text"]),
            nodes=graph(nodes),
            skipped=skip,
            stop=stop,
        ),
    )


def adapter(a, identity, action):
    if a.get("version") == "1.1":
        validate(load(D.parents[1] / "integration/contracts/adapter.schema.json"), a)
        require(
            "file_read" in a["capabilities"]
            and a["session"] != "UNVERIFIED"
            and a["identity"] != "UNVERIFIED",
            "host verification missing",
        )
        if action in ("write", "draft"):
            require("file_write" in a["capabilities"], "file_write unavailable")
        if action == "release":
            require("deployment" in a["capabilities"], "deployment unavailable")
    else:
        check("adapter", a)
    require(
        a["verified"] and a["identity"] == identity and action in a["actions"],
        "host permission",
    )
    if action == "release":
        require(
            a["external"] and "deployment" in a["tools"], "release adapter unavailable"
        )


def memory(l, limit=4):
    return [
        x["id"]
        for x in l.rows
        if x["op"] in ["decision", "memory", "knowledge"] and l.live(x["id"])
    ][-limit:]


def context(p, skill, refs, ids, budget, stamp):
    data = dict(
        version="1.0",
        skill=skill,
        scope=p["scope"],
        revision=p["revision"],
        level=7 if ids else 5,
        refs=refs,
        memory=ids,
    )
    while len(encoded(data)) + 110 > budget and data["memory"]:
        data["memory"].pop()
    data["level"] = 7 if data["memory"] else 5
    data["key"] = digest([data, stamp, "1.8"])
    data["estimated_tokens"] = len(encoded(data)) + 32
    require(data["estimated_tokens"] <= budget, "context budget")
    return check("context", data)


def producer(output, skill=None):
    candidates = reg("producers").get(output, [])
    if skill:
        require(skill in candidates, "invalid producer")
        return skill
    require(len(candidates) == 1, "ambiguous or missing producer")
    return candidates[0]


def artifact(l, key):
    x = l.ref(key, "artifact", "revision")
    while x["op"] == "revision":
        x = l.ref(x["target"], "revision", "artifact")
    producer(x["output"], x["skill"])
    return x


def verified(l, key, approval=False):
    x = l.ref(key, "artifact", "revision")
    require(l.live(key), "artifact stale")
    g = l.find("gate", target=key)
    require(g, "missing gate")
    l.check(key, g[-1]["evidence"])
    if approval:
        require(
            any(l.live(a["id"]) for a in l.find("approve", target=key)),
            "WAITING_APPROVAL",
        )
    return artifact(l, key)


from uuid import uuid4

OUTPUT = [
    "handoff",
    "baseline",
    "design_baseline",
    "plan_baseline",
    "implementation_baseline",
    "release_baseline",
]


def baseline(l, key, phase):
    x = l.ref(key, "baseline")
    require(l.live(key) and l.live(x["approval"]), "invalid baseline")
    obj = verified(l, x["target"], True)
    require(
        B[obj["skill"]]["phase"] == phase and obj["output"] == OUTPUT[phase - 1],
        "wrong baseline",
    )
    return x["target"]


def start(q, p, actor, stamp):
    return check(
        "run",
        dict(
            version="1.0",
            id=q["id"],
            scope=p["scope"],
            actor=actor,
            stamp=stamp,
            status="PLANNED",
            cursor=0,
            calls=min(q["calls"], opt.limits(q)["calls"]),
            tokens=q["tokens"],
            cost=q["cost"],
            dispatch="none",
            history=[],
            refs={"started": str(int(time.time()))},
            lock="none",
        ),
    )


def reuse_key(l, p, q, skill, inputs):
    return digest(
        [
            p,
            l.p,
            skill,
            q["text"],
            q["mode"],
            q.get("process", {}),
            inputs,
            [
                x["id"]
                for x in l.rows
                if x["op"]
                in (
                    "constitution",
                    "profile",
                    "policy",
                    "security",
                    "decision",
                    "knowledge",
                )
            ],
        ]
    )


def run(l, p, q, a, event):
    w = plan(q, p)
    require(w["nodes"], "use query or verify existing baseline")
    require(
        l.s == p["scope"] and p["revision"] != "UNVERIFIED",
        "scope or source not verified",
    )
    require(re.fullmatch("[a-zA-Z0-9_.-]{1,48}", q["id"]), "run id")
    adapter(a, l.a, "read")
    stamp = digest([p, q, a, l.p, w, opt.CONFIG, "32.11.0"])
    with l.db:
        l.db.execute("BEGIN IMMEDIATE")
        l.db.execute(
            "CREATE TABLE IF NOT EXISTS core_runs(scope TEXT,id TEXT,body BLOB,PRIMARY KEY(scope,id))"
        )
        l.read()
        l.db.execute(
            "CREATE TABLE IF NOT EXISTS core_scopes(scope TEXT PRIMARY KEY, project TEXT, environment TEXT)"
        )
        l.db.execute(
            "INSERT OR IGNORE INTO core_scopes VALUES(?,?,?)",
            (l.s, p["id"], p["environment"]),
        )
        require(
            l.db.execute(
                "SELECT project,environment FROM core_scopes WHERE scope=?", (l.s,)
            ).fetchone()
            == (p["id"], p["environment"]),
            "project or environment mismatch",
        )

        def emit(op, **fields):
            return l.append_in_transaction(dict(op=op, id="E" + uuid4().hex, **fields))[
                "id"
            ]

        old = l.db.execute(
            "SELECT body FROM core_runs WHERE scope=? AND id=?", (l.s, q["id"])
        ).fetchone()
        op = event["op"]
        require((op == "create") == (old is None), "duplicate or missing run")
        r = check("run", json.loads(old[0])) if old else start(q, p, l.a, stamp)
        require(
            r["actor"] == l.a
            and r["status"] not in ["COMPLETED", "CANCELLED", "FAILED"],
            "run closed or actor mismatch",
        )
        require(event.get("seq") == len(r["history"]), "stale event")
        require(op in ("cancel", "abandon") or r["stamp"] == stamp, "drift: replan")
        l.rights("sdlc", "read")
        response = {}
        if op not in ("cancel", "pause", "abandon"):
            for ph, key in p["baselines"].items():
                baseline(l, key, int(ph))
            if op == "dispatch":
                for name, value in r["refs"].items():
                    if name.startswith("phase"):
                        baseline(l, value, int(name[5:]))
                    if re.fullmatch("N[0-9]+", name):
                        verified(l, value)
        node = w["nodes"][r["cursor"]]
        skill = node["skill"]
        state = r["status"]
        if (
            op in ("dispatch", "reuse", "resume", "return", "reconcile")
            and S[skill]["phase"] in (4, 5, 6)
            and (q["mode"] != "read" or node["action"] != "read")
        ):
            if hasattr(l, "feature_root"):
                from bridge.features import protect

                protect(l.feature_root, l, p, q, node)
            else:
                require(
                    not (
                        l.p.get("feature_required")
                        or l.p.get("engineering_required")
                        or q.get("engineering_digest")
                        or q.get("feature")
                        or q.get("feature_digest")
                    ),
                    "use feature-aware bridge",
                )

        if op in ("return", "resume", "reconcile"):
            require(
                r["refs"].get("controls")
                == digest(
                    [
                        x["id"]
                        for x in l.rows
                        if x["op"] in ("constitution", "profile", "policy", "security")
                    ]
                ),
                "controls changed",
            )
            for name, value in r["refs"].items():
                if name == "authorization":
                    require(l.live(value), "authorization expired")
                if name.startswith("input."):
                    require(l.live(value), "stale input")
                if name.startswith("phase"):
                    baseline(l, value, int(name[5:]))
                if re.fullmatch("N[0-9]+", name):
                    verified(l, value)
        if op == "create":
            response["policy"] = opt.split(q, w, r)
        elif op == "reuse":
            require(
                state == "PLANNED"
                and node["action"] == "read"
                and len(w["nodes"]) == 1
                and skill in ("sdlc-research", "sdlc-feasibility"),
                "reuse restricted",
            )
            out = event["output"]
            prev = status(l, event["prior"])
            require(
                prev["actor"] == l.a
                and prev["status"] == "COMPLETED"
                and prev["refs"].get("N1") == out,
                "missing origin",
            )
            require(
                not q.get("process", {}).get("changed")
                and prev["refs"].get("reuse_key")
                == reuse_key(l, p, q, skill, event["inputs"]),
                "stale reuse",
            )
            require(
                not l.blockers()
                and verified(l, out, B[skill]["human"])["skill"] == skill
                and not l.find("revision", target=out),
                "invalid reuse",
            )
            for obligation in q.get("process", {}).get("mandatory", []):
                evidence = l.find("evidence", target=out, check=obligation)
                require(
                    evidence
                    and evidence[-1]["result"] == "PASS"
                    and l.live(evidence[-1]["id"]),
                    "mandatory evidence missing",
                )
            for value in event["inputs"].values():
                require(not l.find("revision", target=value), "superseded input")
            l.preflight(
                dict(
                    skill=skill,
                    action="read",
                    inputs=event["inputs"],
                    conditional=[],
                    estimate=dict(calls=0, tokens=0, cost=0, basis="estimated"),
                )
            )
            require(
                all(
                    l.live(x) for x in json.loads(prev["refs"].get("memory", "[]")) if x
                ),
                "stale memory",
            )
            r["refs"]["N1"] = out
            r["status"] = "COMPLETED"
            r["cursor"] = 1
            response["reason"] = opt.terminate(dict(duplicate=True, verified=True))[
                "reason"
            ]
            response["depth"] = "D0"
        elif op == "dispatch":
            require(
                state in ["PLANNED", "WAITING_INPUT", "BLOCKED", "WAITING_APPROVAL"]
                and r["dispatch"] == "none",
                "not ready",
            )
            adapter(a, l.a, node["action"])
            if node["action"] != "read" and (
                w["profile"] in T[3:] or node["action"] == "release"
            ):
                authorization = l.ref(event["authorization"], "approve")
                change = l.ref(authorization["target"], "change")
                require(
                    l.live(authorization["id"])
                    and change["reason"] == digest([q, p, node]),
                    "wrong action approval",
                )
                r["refs"]["authorization"] = authorization["id"]
            inputs = event["inputs"]
            if time.time() - int(r["refs"]["started"]) > opt.limits(q)["seconds"]:
                raise ValueError("TIME_LIMIT")
            require(
                all(type(v) == str for v in inputs.values()),
                "input references required",
            )
            for k, ph in [
                ("baseline_spec", 2),
                ("design_baseline", 3),
                ("plan_baseline", 4),
                ("implementation_baseline", 5),
            ]:
                if k in inputs:
                    baseline(l, inputs[k], ph)
                    require(
                        inputs[k]
                        == r["refs"].get(
                            "phase" + str(ph), p["baselines"].get(str(ph))
                        ),
                        "unbound baseline",
                    )
            if r["cursor"] and skill == ROOT[1] and "phase1" in r["refs"]:
                require(
                    inputs["handoff"]
                    in [r["refs"]["phase1"], baseline(l, r["refs"]["phase1"], 1)],
                    "wrong handoff",
                )
            bounds = opt.guard(q, w, r, event, l)
            ids = memory(l) if event.get("history", False) else []
            ctx = context(
                p,
                skill,
                inputs,
                ids,
                min(
                    r["tokens"],
                    event["estimate"]["tokens"],
                    bounds["limits"]["context_bytes"],
                ),
                stamp,
            )
            r["refs"]["memory"] = json.dumps(ctx["memory"])
            r["refs"]["reuse_key"] = reuse_key(l, p, q, skill, inputs)
            usage = event["estimate"]
            require(
                set(usage) == {"calls", "cost", "tokens", "basis"}
                and usage["basis"] == "estimated"
                and usage["calls"] >= 1
                and usage["tokens"] >= ctx["estimated_tokens"],
                "estimate too low",
            )
            for key in ["calls", "cost", "tokens"]:
                require(usage[key] <= r[key], "budget exhausted")
                r[key] -= usage[key]
            conditional = set(event.get("conditional", []))
            if w["profile"] in T[3:]:
                conditional.update(["GOV-05", "MEM-05", "QUA-02"])
            if q["change"]:
                conditional.update(["ART-04", "ART-05"])
            if node["action"] != "read":
                conditional.add("RUN-05")
            if skill in ROOT[:6] and r["cursor"] + 1 < len(w["nodes"]):
                conditional.add("GOV-05")
            if B[skill]["human"]:
                conditional.add("GOV-05")
            if "previous" in r["refs"]:
                update = l.ref(event["resolution"], "audit")
                require(
                    update["action"] == r["id"]
                    and update["outcome"] == "RESOLVED"
                    and update["time_ns"] > l.ref(r["history"][-1])["time_ns"],
                    "resolution required",
                )
                del r["refs"]["previous"]
            for value in inputs.values():
                require(not l.find("revision", target=value), "superseded input")
            proof = l.preflight(
                dict(
                    skill=skill,
                    action=node["action"],
                    inputs=inputs,
                    conditional=sorted(conditional),
                    estimate=usage,
                )
            )
            emit("authorize", skill=skill, action=node["action"])
            if node["action"] != "read":
                r["lock"] = emit("lock", resource=p["id"] + "." + p["environment"])
            uid = emit("usage", **usage)
            r["refs"]["estimate"] = uid
            r["dispatch"] = emit(
                "workflow", skill=skill, goal=q["id"], reason=node["reason"]
            )
            emit("state", target=r["dispatch"], status="RUNNING")
            r["status"] = "RUNNING"
            r["refs"] = {
                k: v for k, v in r["refs"].items() if not k.startswith("input.")
            }
            r["refs"]["input_key"] = digest(inputs)
            r["refs"]["controls"] = digest(
                [
                    x["id"]
                    for x in l.rows
                    if x["op"] in ("constitution", "profile", "policy", "security")
                ]
            )
            for k, v in inputs.items():
                r["refs"]["input." + k] = v
            response = dict(
                context=ctx,
                optimization=bounds,
                warning=opt.warning(q, r),
                governance=proof,
                node=node,
                path="skills/" + skill + "/SKILL.md",
                remaining_calls=r["calls"],
            )
        elif op == "return":
            require(
                state in ["RUNNING", "WAITING_APPROVAL", "VERIFYING"]
                and event["dispatch"] == r["dispatch"],
                "invalid return",
            )
            adapter(a, l.a, node["action"])
            l.rights(skill, node["action"])
            require(
                digest(event["inputs"]) == r["refs"]["input_key"]
                and all(l.live(k) for k in event["inputs"].values()),
                "input drift",
            )
            require(not event.get("unknown", False), "pause and reconcile")
            if "measured" in event and state == "RUNNING":
                cap = l.ref(r["refs"]["estimate"], "usage")
                actual = event["measured"]
                require(
                    set(actual) == {"tokens", "calls", "cost"}, "invalid measurement"
                )
                for k, v in actual.items():
                    require(
                        type(v) == int and 0 <= v <= cap[k],
                        "BUDGET_EXHAUSTED: reconcile host overrun",
                    )
                    emit("metric", measure=r["dispatch"], value=v, unit=k)
            result = event["status"]
            if result != "COMPLETED" or event["domain_status"] not in (
                "PASS",
                "APPROVED",
                "READY",
                "VERIFIED",
                "SUCCESSFUL",
            ):
                r["status"] = {
                    "NEEDS_INPUT": "WAITING_INPUT",
                    "NEEDS_RESEARCH": "WAITING_INPUT",
                    "FAILED": "FAILED",
                }.get(result, "BLOCKED")
                emit(
                    "state",
                    target=r["dispatch"],
                    status="FAILED" if result == "FAILED" else "BLOCKED",
                )
                r["refs"]["previous"] = digest(event)
            else:
                out = event["output"]
                for obligation in q.get("process", {}).get("mandatory", []):
                    records = l.find("evidence", target=out, check=obligation)
                    require(
                        records
                        and records[-1]["result"] == "PASS"
                        and l.live(records[-1]["id"]),
                        "mandatory evidence missing",
                    )
                if state == "WAITING_APPROVAL":
                    require(out == r["refs"]["awaiting"], "approval subject changed")
                obj = verified(l, out)
                require(obj["skill"] == skill, "wrong producer")
                require(
                    l.ref(out)["time_ns"] > l.ref(r["dispatch"])["time_ns"],
                    "stale output",
                )
                require(
                    l.find("link", target=r["dispatch"], other=out, relation="result"),
                    "unlinked result",
                )
                if (
                    B[skill]["human"]
                    or w["profile"] in T[3:]
                    and node["action"] != "read"
                ):
                    if not any(l.live(x["id"]) for x in l.find("approve", target=out)):
                        r["status"] = "WAITING_APPROVAL"
                        r["refs"]["awaiting"] = out
                        return commit(
                            l,
                            r,
                            op,
                            emit,
                            dict(required="approval", target=out),
                            p,
                            q,
                            w,
                            event,
                        )
                if skill in ROOT[:6] and (
                    r["cursor"] + 1 < len(w["nodes"])
                    or node["action"] != "read"
                    and w["intent"] in ["implement", "release"]
                ):
                    ph = ROOT.index(skill) + 1
                    target = baseline(l, event["baseline"], ph)
                    require(
                        target == out
                        or l.find("link", target=out, other=target, relation="sealed"),
                        "unrelated baseline",
                    )
                    r["refs"]["phase" + str(ph)] = event["baseline"]
                emit("state", target=r["dispatch"], status="VERIFYING")
                emit("state", target=r["dispatch"], status="COMPLETED")
                r["refs"][node["id"]] = out
                r["cursor"] += 1
                r["status"] = (
                    "COMPLETED" if r["cursor"] == len(w["nodes"]) else "PLANNED"
                )
            if r["lock"] != "none":
                emit("unlock", target=r["lock"])
                r["lock"] = "none"
            r["dispatch"] = "none"
        elif op == "pause":
            require(state == "RUNNING", "not running")
            r["refs"]["checkpoint"] = emit(
                "checkpoint",
                target=r["dispatch"],
                digest=stamp,
                next_step=node["id"],
                external=event["external"],
            )
            r["status"] = "RECONCILING" if event["external"] == "UNKNOWN" else "PAUSED"
        elif op in ["resume", "reconcile"]:
            require(
                state == ("RECONCILING" if op == "reconcile" else "PAUSED"),
                "wrong recovery",
            )
            adapter(a, l.a, node["action"])
            l.rights(skill, node["action"])
            require(not l.blockers(), "open blockers")
            require(
                time.time() - int(r["refs"]["started"]) <= opt.limits(q)["seconds"],
                "TIME_LIMIT",
            )
            emit(
                "resume",
                target=r["refs"]["checkpoint"],
                digest=stamp,
                receipt=event.get("receipt", "none"),
            )
            r["status"] = "RUNNING"
        elif op == "abandon":
            require(r["dispatch"] != "none", "no active dispatch")
            receipt = l.ref(event["receipt"], "audit")
            require(
                receipt["action"] == r["dispatch"]
                and receipt["outcome"] == "RECONCILED"
                and receipt["time_ns"] > l.ref(r["history"][-1])["time_ns"],
                "reconciliation required",
            )
            if r["lock"] != "none":
                emit("unlock", target=r["lock"])
                r["lock"] = "none"
            if l.status(r["dispatch"]) == "RUNNING":
                emit("state", target=r["dispatch"], status="CANCELLED")
            r["status"] = "CANCELLED"
        elif op == "cancel":
            require(
                state not in ["RECONCILING", "RUNNING", "PAUSED", "WAITING_APPROVAL"],
                "reconcile or close active dispatch first",
            )
            r["status"] = "CANCELLED"
        else:
            raise ValueError("unknown event")
        if op == "return" and r["status"] == "COMPLETED":
            response["reason"] = opt.terminate(dict(objective=True, verified=True))[
                "reason"
            ]
        if r["status"] == "PLANNED":
            response["policy"] = opt.split(q, w, r)
        return commit(l, r, op, emit, response, p, q, w, event)


def commit(l, r, op, emit, response, p, q, w, event):
    r["history"].append(emit("audit", action=op, outcome=r["status"], source=r["id"]))
    l.db.execute(
        "INSERT OR REPLACE INTO core_runs VALUES(?,?,?)",
        (l.s, r["id"], encoded(check("run", r))),
    )
    from .reporting import save_source

    ref = save_source(l, r, p, q, w, event)
    if ref:
        response["report"] = ref
    return dict(run=r, **response)


def status(l, key):
    if not l.db.in_transaction:
        l.read()
    row = l.db.execute(
        "SELECT body FROM core_runs WHERE scope=? AND id=?", (l.s, key)
    ).fetchone()
    require(row, "missing run")
    return check("run", json.loads(row[0]))


def evaluate(cases):
    results = []
    for case in cases:
        p = example("project")
        q = example("request")
        p.update(case.get("project", {}))
        q.update(case["request"])
        try:
            w = plan(q, p)
            actual = [x["skill"] for x in w["nodes"]]
            ok = actual == case["expected"] and not set(actual) & set(
                case.get("forbidden", [])
            )
        except ValueError as exc:
            actual = str(exc)
            ok = case["expected"] == "BLOCK" and case["error"] in actual
        results.append(dict(id=case["id"], actual=actual, passed=ok))
    return dict(
        total=len(results), passed=sum(x["passed"] for x in results), results=results
    )
