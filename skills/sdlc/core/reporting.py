"""Snapshot and human review service. Operates on a scope in the Governance ledger."""

from pathlib import Path
import json, time, re, html
from collections import Counter
from .engine import (
    D,
    B,
    load,
    require,
    validate,
    digest,
    encoded,
    status,
    verified,
    artifact,
)

R = D.parents[1] / "shared/reporting"
C = load(R / "catalog.json")
TYPES = list(C["types"])


def validate_contract(name, x):
    validate(load(R / (name + ".schema.json")), x)
    return x


def init(l):
    l.db.execute(
        "CREATE TABLE IF NOT EXISTS review_sources(scope TEXT,run TEXT,body BLOB,PRIMARY KEY(scope,run))"
    )
    l.db.execute(
        "CREATE TABLE IF NOT EXISTS reports(scope TEXT,name TEXT,rev INTEGER,body BLOB,PRIMARY KEY(scope,name,rev))"
    )
    l.db.execute(
        "CREATE TABLE IF NOT EXISTS review_ids(scope TEXT,id TEXT,PRIMARY KEY(scope,id))"
    )
    for cmd in ["DELETE", "UPDATE"]:
        l.db.execute(
            f"CREATE TRIGGER IF NOT EXISTS forbid_{cmd}_reports BEFORE {cmd} ON reports BEGIN SELECT RAISE(ABORT,'immutable reports'); END"
        )


def source(l, rid):
    data = l.db.execute(
        "SELECT body FROM review_sources WHERE scope=? AND run=?", (l.s, rid)
    ).fetchone()
    require(data, "run has no v10.3 report source")
    return json.loads(data[0])


def latest(l, name, n=None):
    row = l.db.execute(
        "SELECT body FROM reports WHERE scope=? AND name=? "
        + ("AND rev=?" if n is not None else "ORDER BY rev DESC LIMIT 1"),
        (l.s, name, n) if n is not None else (l.s, name),
    ).fetchone()
    if not row:
        return None
    data = json.loads(row[0])
    require(
        data["scope"] == l.s
        and data["report_id"] == name
        and digest({k: v for k, v in data.items() if k != "digest"}) == data["digest"],
        "report integrity",
    )
    return data


def save_source(l, r, p, q, w, event):
    init(l)
    l.read()
    old = (
        source(l, r["id"])
        if event["op"] != "create"
        else dict(
            nodes=w["nodes"],
            intent=w["intent"],
            objective=q["text"],
            profile=w["profile"],
            source=p["revision"],
            project=p["id"],
            environment=p["environment"],
            policy=digest(l.p),
            baselines=p["baselines"],
            attempts=[],
            mandatory=q.get("process", {}).get("mandatory", []),
        )
    )
    if (
        hasattr(l, "engineering")
        and q.get("engineering_digest") == l.engineering["decision_digest"]
    ):
        old["engineering"] = l.engineering
    if event["op"] == "dispatch":
        old["attempts"].append(
            dict(
                dispatch=r["dispatch"],
                usage=r["refs"]["estimate"],
                node=w["nodes"][r["cursor"]]["id"],
            )
        )
    if event["op"] == "return":
        old["attempts"][-1]["outcome"] = str(
            event.get("domain_status", event.get("status"))
        )[:100]
    l.db.execute(
        "INSERT OR REPLACE INTO review_sources VALUES(?,?,?)",
        (l.s, r["id"], encoded(old)),
    )
    if event["op"] in ["return", "pause", "cancel", "abandon", "reuse"]:
        snap = publish(l, r["id"], [r["id"]], "execution")
        return {
            k: snap[k]
            for k in [
                "report_id",
                "revision",
                "digest",
                "execution_status",
                "compliance_status",
                "acceptance_status",
            ]
        }


def clean(row):
    return {
        k: str(v)[:512]
        for k, v in row.items()
        if type(v) in [str, int, bool]
        and k not in ["policy_hash", "time_ns"]
        and str(v)
    }


def safe(fn):
    try:
        fn()
        return True
    except (KeyError, IndexError, ValueError):
        return False


def approved(l, k):
    x = l.ref(k, "baseline")
    require(l.live(k) and l.live(x["approval"]), "baseline expired")
    verified(l, x["target"], True)
    return l.ref(x["target"])


def validate_rule(rule):
    validate(load(R / "rule-format.json"), rule)
    if "disposition" in rule:
        require(rule.get("reason", "").strip(), "disposition needs rationale")


def compliance(l, outputs, mandatory, blocks):
    config = l.p.get("reporting", {}).get(l.s, {})
    rules = config.get("rules", [])
    baseline = config.get("baseline", "NONE")

    def valid():
        require(
            rules
            and len(set(rule["id"] for rule in rules)) == len(rules)
            and approved(l, baseline)["digest"] == digest(rules),
            "unsealed rules",
        )
        require(len({r["id"] for r in rules}) == len(rules), "duplicate rule")
        for rule in rules:
            validate_rule(rule)

    ok = safe(valid)
    if not ok:
        blocks.append("UNVERIFIED_RULE_BASELINE")
    if not rules:
        rules = [
            dict(id=c, kind="policy", text=c, skill="*", check=c)
            for c in sorted(set(l.p["checks"]) | mandatory)
        ]
    matrix = []
    for rule in rules:
        validate_rule(rule)
        targets = [k for k, n in outputs.items() if rule["skill"] in ("*", n)]
        statuses = []
        refs = []
        notes = []
        for target in targets:
            ev = l.find("evidence", target=target, check=rule["check"])
            gates = l.find("gate", target=target)
            waivers = (
                [
                    l.ref(k)
                    for k in gates[-1]["evidence"]
                    if l.ref(k)["op"] == "waiver" and l.ref(k)["check"] == rule["check"]
                ]
                if gates
                else []
            )
            if not l.live(target) or l.find("revision", target=target):
                st = "STALE"
            elif ev and not l.live(ev[-1]["id"]):
                st = "STALE"
            elif ev and ev[-1]["result"] == "PASS":
                st = "SATISFIED"
            elif (
                waivers
                and l.live(waivers[-1]["id"])
                and rule["check"] in l.p["waivable"]
                and rule["check"]
                not in mandatory | {"security", "authority", "approval"}
            ):
                st = "WAIVED"
                refs.append(waivers[-1]["id"])
            elif ev and ev[-1]["result"] == "FAIL":
                st = "VIOLATED"
            else:
                st = "UNVERIFIED"
            if ev:
                refs.append(ev[-1]["id"])
            statuses.append(st)
            notes.append(target + " " + st)
        st = next((v for v in ["VIOLATED", "STALE"] if v in statuses), None)
        if not st:
            if not targets:
                st = "MISSING"
            elif "UNVERIFIED" in statuses:
                st = "PARTIAL" if "SATISFIED" in statuses else "UNVERIFIED"
            elif "WAIVED" in statuses:
                st = "WAIVED"
            else:
                st = "SATISFIED"
        if ok and "disposition" in rule:
            st = rule["disposition"]
            notes = [rule["reason"]]
        matrix.append(
            dict(
                rule,
                status=st,
                targets=targets,
                evidence=refs,
                observed=", ".join(notes)[:512] or "Chưa có đầu ra phù hợp",
            )
        )
    coverage = dict(Counter(row["status"] for row in matrix))
    coverage["total"] = len(matrix)
    coverage["applicable"] = (
        len(matrix) - coverage.get("SUPERSEDED", 0) - coverage.get("NOT_APPLICABLE", 0)
    )
    if ok:
        for k, n in outputs.items():
            if not any(
                r["skill"] in ("*", n)
                and r.get("disposition") not in ("NOT_APPLICABLE", "SUPERSEDED")
                for r in rules
            ):
                blocks.append("OUT_OF_SCOPE " + k)
    return validate_contract(
        "compliance",
        dict(
            version="1.0",
            baseline=baseline,
            baseline_valid=ok,
            rows=matrix,
            blockers=sorted(set(blocks)),
            coverage=coverage,
        ),
    )


def knowledge_sections(l, rid, info, add, blocks):
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc).date().isoformat()
    decision = info["decision"]
    if hasattr(l, "feature_root"):
        from bridge.engineering import assess

        try:
            current = assess(l.feature_root, info["feature"], l)
            if (
                current["decision_digest"] != info["decision_digest"]
                or current["approval"] != info["approval"]
            ):
                blocks.append("CHANGED_ENGINEERING " + decision)
        except (KeyError, TypeError, ValueError, OSError):
            blocks.append("STALE_ENGINEERING_PROFILE " + decision)
    add(
        13,
        run=rid,
        feature=info["feature"],
        feature_digest=info["feature_digest"],
        basis=info["basis"],
        approval=info["approval"],
    )
    add(
        8,
        run=rid,
        feature=info["feature"],
        decision=decision,
        selected=info["choice"],
        source=info["decision_digest"],
        reason=info["sections"]["RPT-08"],
    )
    for key, row in info.get("backend_review", {}).items():
        add(
            8,
            run=rid,
            decision=decision,
            group=key,
            action=row["action"],
            reason=row["reason"],
            test=row["test"],
        )
    if "backend_results" in info:
        report = info["backend_results"]
        for k, state in report["checks"].items():
            add(
                10,
                run=rid,
                group=k,
                result=state,
                digest=report["digest"],
                revision=report["revision"],
            )
        if hasattr(l, "feature_root"):
            from bridge.backend import results, inside, readfile

            try:
                doc = readfile(
                    inside(
                        l.feature_root,
                        ".spec/backend-results/" + info["feature"] + ".json",
                    )
                )
                require(
                    results(l.feature_root, info, doc, report["revision"]) == report,
                    "evidence changed",
                )
            except (OSError, KeyError, ValueError, TypeError):
                blocks.append("STALE_BACKEND " + decision)
    for key, row in info.get("packs_review", {}).items():
        add(
            8,
            run=rid,
            decision=decision,
            group=key,
            action=row["action"],
            reason=row["reason"],
            test=row["test"],
        )
    if "packs_results" in info:
        report = info["packs_results"]
        for k, state in report["checks"].items():
            add(
                10,
                run=rid,
                group=k,
                result=state,
                digest=report["digest"],
                revision=report["revision"],
            )
        if hasattr(l, "feature_root"):
            from bridge.packs import results, inside, readfile

            try:
                doc = readfile(
                    inside(
                        l.feature_root,
                        ".spec/packs-results/" + info["feature"] + ".json",
                    )
                )
                require(
                    results(l.feature_root, info, doc, report["revision"]) == report,
                    "evidence changed",
                )
            except (OSError, KeyError, ValueError, TypeError):
                blocks.append("STALE_PACKS " + decision)
    for key, row in info.get("security_review", {}).items():
        add(
            8,
            run=rid,
            decision=decision,
            group=key,
            action=row["action"],
            reason=row["reason"],
            test=row["test"],
        )
    if "security_results" in info:
        report = info["security_results"]
        for k, state in report["checks"].items():
            add(
                10,
                run=rid,
                group=k,
                result=state,
                digest=report["digest"],
                revision=report["revision"],
            )
        if hasattr(l, "feature_root"):
            from bridge.security import results, inside, readfile

            try:
                doc = readfile(
                    inside(
                        l.feature_root,
                        ".spec/security-results/" + info["feature"] + ".json",
                    )
                )
                require(
                    results(l.feature_root, info, doc, report["revision"]) == report,
                    "evidence changed",
                )
            except (OSError, KeyError, ValueError, TypeError):
                blocks.append("STALE_SECURITY " + decision)
    if info.get("database_review"):
        add(
            8,
            run=rid,
            decision=decision,
            group="cross-pack",
            action=info["database"]["cross"]["status"],
            reason=info["database"]["cross"]["digest"],
            test="CROSS",
        )
        for name, items in info["data_contracts"].items():
            for item in items:
                add(
                    13,
                    run=rid,
                    decision=decision,
                    contract=name,
                    ref=item["id"],
                    requirement=item["requirement"],
                )
    for key, row in info.get("database_review", {}).items():
        add(
            8,
            run=rid,
            decision=decision,
            group=key,
            action=row["action"],
            reason=row["reason"],
            test=row["test"],
        )
    if "database_results" in info:
        report = info["database_results"]
        for k, state in report["checks"].items():
            add(
                10,
                run=rid,
                group=k,
                result=state,
                digest=report["digest"],
                revision=report["revision"],
            )
        if hasattr(l, "feature_root"):
            from bridge.database import results, inside, readfile

            try:
                doc = readfile(
                    inside(
                        l.feature_root,
                        ".spec/database-results/" + info["feature"] + ".json",
                    )
                )
                require(
                    results(l.feature_root, info, doc, report["revision"]) == report,
                    "evidence changed",
                )
            except (OSError, KeyError, ValueError, TypeError):
                blocks.append("STALE_DATABASE " + decision)
    for key, row in info.get("frontend_review", {}).items():
        add(
            8,
            run=rid,
            decision=decision,
            group=key,
            action=row["action"],
            reason=row["reason"],
            test=row["test"],
        )
    if "frontend_results" in info:
        report = info["frontend_results"]
        for k, state in report["checks"].items():
            add(
                10,
                run=rid,
                group=k,
                result=state,
                environment=report["environments"].get(k, "unknown"),
                digest=report["digest"],
                revision=report["revision"],
            )
        if hasattr(l, "feature_root"):
            from bridge.frontend import results, inside, readfile

            try:
                doc = readfile(
                    inside(
                        l.feature_root,
                        ".spec/frontend-results/" + info["feature"] + ".json",
                    )
                )
                require(
                    results(l.feature_root, info, doc, report["revision"]) == report,
                    "evidence changed",
                )
            except (OSError, KeyError, ValueError, TypeError):
                blocks.append("STALE_FRONTEND " + decision)
    for ref in info["evidence"]:
        add(10, run=rid, decision=decision, reference=ref)
    add(
        12,
        run=rid,
        decision=decision,
        review_by=info["review_by"],
        revisit=info["sections"]["RPT-12"],
    )

    def live():
        approval = info["approval"]
        require(
            l.live(decision)
            and l.live(approval)
            and l.ref(approval, "approve")["target"] == decision
            and l.ref(decision, "decision")["source"] == info["decision_digest"],
            "invalid engineering approval",
        )

    if not safe(live) or info["review_by"] <= now:
        blocks.append("STALE_ENGINEERING " + decision)
    for k, r in info["resources"].items():
        add(
            13,
            run=rid,
            decision=decision,
            resource=k,
            version=r["version"],
            digest=r["digest"],
            origin=r["origin"],
        )
        if r["origin"] == "external" and r["expires"] <= now:
            blocks.append("STALE_KNOWLEDGE " + k)


def calculate(l, runs):
    sections = {k: [] for k in TYPES}

    def add(i, **data):
        sections[TYPES[i - 1]].append(clean(data))

    states = []
    outputs = {}
    mandatory = set()
    blocks = l.blockers()
    profiles = []
    stamps = []
    for rid in runs:
        data = source(l, rid)
        r = status(l, rid)
        stamps.append(digest([r, data]))
        if "engineering" in data:
            knowledge_sections(l, rid, data["engineering"], add, blocks)
        profiles.append(data["profile"])
        mandatory.update(data["mandatory"])
        states.append(r["status"])
        if data["policy"] != digest(l.p):
            blocks.append("STALE_POLICY")
        for k in [
            *data["baselines"].values(),
            *[v for key, v in r["refs"].items() if key.startswith("phase")],
        ]:
            if not safe(lambda: approved(l, k)):
                blocks.append("STALE_BASELINE " + k)
        add(
            1,
            run=rid,
            project=data["project"],
            environment=data["environment"],
            intent=data["intent"],
            objective=data["objective"],
            source=data["source"],
            actor=r["actor"],
            status=r["status"],
            done=r["cursor"],
            nodes=len(data["nodes"]),
        )
        for node in data["nodes"]:
            out = r["refs"].get(node["id"])
            add(
                6,
                run=rid,
                node=node["id"],
                skill=node["skill"],
                action=node["action"],
                output=out or "PENDING",
            )
            if out:
                require(artifact(l, out)["skill"] == node["skill"], "producer mismatch")
                outputs[out] = node["skill"]
                add(13, run=rid, node=node["id"], output=out, skill=node["skill"])
                if not safe(
                    lambda: verified(l, out, B[node["skill"]]["human"])
                ) or l.find("revision", target=out):
                    blocks.append("STALE_GATE " + out)
                if (
                    data["profile"] in ["REGULATED", "HIGH_ASSURANCE"]
                    and node["action"] != "read"
                    and not any(l.live(a["id"]) for a in l.find("approve", target=out))
                ):
                    blocks.append("STALE_APPROVAL " + out)
                for check in data["mandatory"]:
                    ev = l.find("evidence", target=out, check=check)
                    if not ev or not l.live(ev[-1]["id"]) or ev[-1]["result"] != "PASS":
                        blocks.append("MISSING_CHECK " + check)
        for attempt in data["attempts"]:
            add(1, run=rid, **attempt)
            add(14, run=rid, **l.ref(attempt["usage"], "usage"))
            for metric in l.find("metric", measure=attempt["dispatch"]):
                add(14, run=rid, basis="measured", **metric)
        for k in r["history"]:
            add(13, run=rid, **l.ref(k, "audit"))
    for basis in ["estimated", "measured"]:
        metrics = [row for row in sections["RPT-14"] if row.get("basis") == basis]
        if metrics:
            sums = {
                k: sum(
                    (
                        int(row.get(k, 0))
                        if basis == "estimated"
                        else int(row["value"]) if row["unit"] == k else 0
                    )
                    for row in metrics
                )
                for k in ["tokens", "calls", "cost"]
            }
            add(14, basis=basis, summary="TOTAL", **sums)
    for row in l.rows:
        op = row["op"]
        part = {
            "decision": 8,
            "assumption": 9,
            "security": 11,
            "risk": 12,
            "change": 7,
            "impact": 7,
            "constitution": 5,
            "policy": 5,
            "profile": 5,
        }.get(op)
        if part:
            add(part, context="scope", **row)
        if row["id"] in outputs:
            add(7, **row)
        if row.get("target") in outputs and op in (
            "gate",
            "evidence",
            "approve",
            "waiver",
        ):
            add(10, live=l.live(row["id"]), **row)
        if op in ("link", "depends") and (
            row["target"] in outputs or row["other"] in outputs
        ):
            add(13, **row)
    matrix = compliance(l, outputs, mandatory, blocks)
    for item in matrix["rows"]:
        part = {
            "requirement": 2,
            "rule": 3,
            "acceptance": 4,
            "policy": 5,
            "scope": 6,
            "quality": 11,
        }[item["kind"]]
        info = dict(
            id=item["id"],
            rule=item["text"],
            status=item["status"],
            observed=item["observed"],
            proof=", ".join(item["evidence"]) or "—",
        )
        add(part, **info)
        if item["status"] not in ("SATISFIED", "NOT_APPLICABLE", "SUPERSEDED"):
            add(15, **info)
    for block in matrix["blockers"]:
        add(15, blocker=block)
    verdict = "COMPLIANT"
    counts = matrix["coverage"]
    for x in matrix["rows"]:
        add(
            13,
            rule=x["id"],
            baseline=matrix["baseline"],
            outputs=", ".join(x["targets"]) or "—",
            evidence=", ".join(x["evidence"]) or "—",
        )
    for k in outputs:
        for c in l.find("gate", target=k):
            add(11, gate=c["id"], output=k, checks=", ".join(c["evidence"]))
    if not matrix["baseline_valid"] or not outputs:
        verdict = "UNVERIFIED"
    elif counts.get("VIOLATED") or matrix["blockers"]:
        verdict = "NON_COMPLIANT"
    elif counts.get("SATISFIED", 0) + counts.get("WAIVED", 0) != counts["applicable"]:
        verdict = "PARTIALLY_COMPLIANT" if counts.get("SATISFIED") else "UNVERIFIED"
    return dict(
        matrix=matrix,
        sections=sections,
        execution_status=states[0] if len(set(states)) == 1 else "PARTIAL",
        compliance_status=verdict,
        depth=(
            "REP-3"
            if set(profiles) & {"HIGH_ASSURANCE", "REGULATED"} or counts.get("VIOLATED")
            else "REP-2" if len(runs) > 1 or sections[TYPES[14]] else "REP-1"
        ),
        basis=digest([stamps, sections, matrix]),
    )


def delta(prev, current):
    old = {x["id"]: x for x in prev["matrix"]["rows"]} if prev else {}
    now = {x["id"]: x for x in current["matrix"]["rows"]}
    return dict(
        added=sorted(now.keys() - old.keys()),
        removed=sorted(old.keys() - now.keys()),
        changed=[
            k + " " + old[k]["status"] + " → " + now[k]["status"]
            for k in sorted(old.keys() & now.keys())
            if old[k]["status"] != now[k]["status"]
        ],
        evidence_updated=[
            k
            for k in sorted(old.keys() & now.keys())
            if old[k]["status"] == now[k]["status"]
            and old[k]["evidence"] != now[k]["evidence"]
        ],
        runs=(
            []
            if not prev or prev["runs"] == current["runs"]
            else [
                ", ".join(prev["runs"])[:240] + " → " + ", ".join(current["runs"])[:240]
            ]
        ),
        states=[
            k + " " + prev[k] + " → " + current[k]
            for k in ["execution_status", "compliance_status", "acceptance_status"]
            if prev and prev[k] != current[k]
        ],
        feedback=[
            x["id"] for x in current["actions"][len(prev["actions"]) if prev else 0 :]
        ],
    )


def pending(actions):
    closed = {x["reference"] for x in actions if x["action"] == "RESOLVE"}
    return [x for x in actions if x["action"] in C["routes"] and x["id"] not in closed]


def publish(l, name, runs, level, action=None, replacement=None):
    require(
        level in C["levels"] and runs and len(set(runs)) == len(runs), "invalid group"
    )
    prev = latest(l, name)
    now = calculate(l, runs)
    if name.startswith("@"):
        children = [latest(l, x) for x in runs]
        now["basis"] = digest(
            [now["basis"], [x["digest"] if x else None for x in children]]
        )
        for child in children:
            if child:
                now["sections"]["RPT-13"].append(
                    dict(
                        run=child["report_id"],
                        snapshot=child["digest"],
                        acceptance=child["acceptance_status"],
                    )
                )
    same = bool(prev and prev["basis"] == now["basis"])
    if prev and same and not action:
        return prev
    actions = list(prev["actions"]) if prev else []
    state = prev["acceptance_status"] if same else "PENDING_REVIEW"
    if replacement:
        actions.append(replacement)
    if pending(actions) and state not in ("REJECTED", "REOPENED"):
        state = "CHANGES_REQUESTED"
    if action:
        require(prev and same, "STALE: refresh report before reviewing")
        op = action["action"]
        kind = "feedback" if op in C["routes"] or op == "RESOLVE" else "acceptance"
        validate_contract(kind, action)
        require(
            all(
                action[k] == prev[k]
                for k in ["scope", "report_id", "revision", "digest"]
            ),
            "wrong report revision",
        )
        require(
            l.role.get("human") is True and "approve" in l.role["operations"],
            "human reviewer required",
        )
        require(
            all(l.a != status(l, r)["actor"] for r in runs),
            "independent reviewer required",
        )
        require(
            all(action[k].strip() for k in ["id", "reason", "receipt"]),
            "missing review receipt",
        )
        l.db.execute("INSERT INTO review_ids VALUES(?,?)", (l.s, action["id"]))
        entry = dict(clean(action), actor=l.a)
        if kind == "feedback":
            require(state not in ["ACCEPTED", "CONDITIONALLY_ACCEPTED"], "reopen first")
            rows = {x["id"]: x for x in now["matrix"]["rows"]}
            require(action["rule"] in rows or action["rule"] == "*", "unknown rule")
            if op == "RESOLVE":
                item = next(
                    (x for x in pending(actions) if x["id"] == action["reference"]),
                    None,
                )
                require(
                    item and item["rule"] == action["rule"], "unknown pending feedback"
                )
                affected = (
                    [rows[action["rule"]]]
                    if action["rule"] != "*"
                    else list(rows.values())
                )
                require(
                    affected
                    and all(
                        x["status"] == "SATISFIED"
                        and all(
                            l.ref(ev)["time_ns"] > int(item["at"])
                            for ev in x["evidence"]
                        )
                        for x in affected
                    ),
                    "fresh passing evidence required",
                )
                if item["action"] == "CHANGE":
                    require(
                        now["matrix"]["baseline"] != item["baseline"]
                        and now["matrix"]["baseline_valid"],
                        "approved revision required",
                    )
                state = "PENDING_REVIEW"
            else:
                entry.update(route=C["routes"][op], baseline=now["matrix"]["baseline"])
                state = "CHANGES_REQUESTED"
        else:
            if op == "CHANGES_REQUESTED":
                require(bool(pending(actions)), "file actionable feedback first")
            require(
                all(x.strip() for x in action["conditions"])
                and len(encoded(action["conditions"])) <= 512,
                "invalid conditions",
            )
            entry["conditions"] = json.dumps(action["conditions"], ensure_ascii=False)
            if op == "REOPENED":
                require(
                    state in ["ACCEPTED", "CONDITIONALLY_ACCEPTED", "REJECTED"],
                    "not closed",
                )
            else:
                require(
                    state not in ["ACCEPTED", "CONDITIONALLY_ACCEPTED", "REJECTED"],
                    "reopen first",
                )
            if op in ["ACCEPTED", "CONDITIONALLY_ACCEPTED"]:
                for run_id in runs:
                    if run_id != name:
                        child = latest(l, run_id)
                        require(
                            child
                            and not pending(child["actions"])
                            and child["acceptance_status"]
                            not in ["CHANGES_REQUESTED", "REJECTED", "REOPENED"],
                            "open child feedback",
                        )
                require(
                    now["execution_status"] == "COMPLETED"
                    and now["compliance_status"] == "COMPLIANT"
                    and not pending(actions),
                    "not eligible",
                )
                require(
                    bool(action["conditions"]) == (op == "CONDITIONALLY_ACCEPTED"),
                    "conditions mismatch",
                )
                if now["matrix"]["coverage"].get("WAIVED"):
                    require(op == "CONDITIONALLY_ACCEPTED", "waiver must be explicit")
            state = op
        entry["at"] = str(time.time_ns())
        actions.append(entry)
        if pending(actions) and op == "RESOLVE":
            state = "CHANGES_REQUESTED"
    now.update(
        version="1.0",
        scope=l.s,
        report_id=name,
        revision=prev["revision"] + 1 if prev else 1,
        previous=prev["digest"] if prev else "GENESIS",
        created_ns=time.time_ns(),
        level=level,
        runs=runs,
        actions=actions,
        acceptance_status=state,
    )
    now["sections"]["RPT-16"] = [
        dict(status=state, open=str(len(pending(actions)))),
        *actions,
    ]
    now["delta"] = delta(prev, now)
    now["digest"] = digest(now)
    validate_contract("report", now)
    l.db.execute(
        "INSERT INTO reports VALUES(?,?,?,?)",
        (l.s, name, now["revision"], encoded(now)),
    )
    return now


def review(l, cmd, name, arg=None):
    with l.db:
        l.db.execute("BEGIN IMMEDIATE")
        l.read()
        require(l.p == load(l.root / "policy.json"), "policy drift")
        l.rights("sdlc", "read")
        init(l)
        prev = latest(l, name)
        if cmd == "aggregate":
            require(
                re.fullmatch("@[A-Za-z0-9_.-]{1,64}", name), "group name starts with @"
            )
            require(
                not prev
                or prev["level"] == arg["level"]
                and prev["runs"] == arg["runs"],
                "group membership locked",
            )
            return publish(l, name, arg["runs"], arg["level"])
        require(prev, "no report")
        if cmd == "revision":
            row = latest(l, name, int(arg))
            require(row, "unknown revision")
            return row
        if cmd == "history":
            chain = []
            for i in range(1, prev["revision"] + 1):
                row = latest(l, name, i)
                require(
                    row["previous"] == (chain[-1]["digest"] if chain else "GENESIS"),
                    "broken chain",
                )
                chain.append(
                    {
                        k: row[k]
                        for k in [
                            "revision",
                            "digest",
                            "created_ns",
                            "execution_status",
                            "compliance_status",
                            "acceptance_status",
                        ]
                    }
                )
            return chain
        if cmd in ["feedback", "acceptance"]:
            validate_contract(cmd, arg)
            return publish(l, name, prev["runs"], prev["level"], arg)
        if cmd == "rework":
            require(
                l.role.get("human") is True
                and "approve" in l.role["operations"]
                and prev["acceptance_status"]
                in ["CHANGES_REQUESTED", "REOPENED", "REJECTED", "PENDING_REVIEW"],
                "not open",
            )
            require(
                name.startswith("@")
                and arg["digest"] == prev["digest"]
                and arg["replace"] in prev["runs"],
                "group or revision mismatch",
            )
            rid = arg["with"]
            require(
                source(l, rid)["intent"] == source(l, arg["replace"])["intent"]
                and status(l, rid)["status"] == "COMPLETED",
                "replacement mismatch",
            )
            require(
                l.ref(status(l, rid)["history"][0])["time_ns"] > prev["created_ns"],
                "rework must follow report",
            )
            return publish(
                l,
                name,
                [rid if r == arg["replace"] else r for r in prev["runs"]],
                prev["level"],
                replacement=dict(
                    actor=l.a,
                    action="REWORK",
                    id="REWORK-" + str(prev["revision"]),
                    before=arg["replace"],
                    after=rid,
                    at=str(time.time_ns()),
                ),
            )
        if cmd == "report":
            return publish(l, name, prev["runs"], prev["level"])
        raise ValueError("unknown report operation")


def md(x, depth=None):
    depth = depth or x["depth"]
    require(depth in C["depths"], "depth")

    def esc(v):
        return (
            html.escape(str(v))
            .replace("|", "&#124;")
            .replace("\n", " ")
            .replace("\r", " ")
            .replace("[", "&#91;")
            .replace("]", "&#93;")
        )

    lines = [
        "# Báo cáo " + esc(x["report_id"]) + " · r" + str(x["revision"]),
        "",
        esc(x["scope"]) + " · " + x["level"] + " · " + depth,
        "",
        "| Thực thi | Tuân thủ | Nghiệm thu |",
        "|---|---|---|",
        "| "
        + " | ".join(
            x[k] for k in ["execution_status", "compliance_status", "acceptance_status"]
        )
        + " |",
        "",
        "Mã đối chiếu `" + x["digest"] + "`",
    ]
    if depth == "REP-0":
        return "\n".join(lines)
    m = x["matrix"]
    c = m["coverage"]
    lines += [
        "",
        f"Đạt {c.get('SATISFIED',0)}/{c['applicable']} · Miễn trừ {c.get('WAIVED',0)} · Baseline {esc(m['baseline'])} · "
        + ("đã xác minh" if m["baseline_valid"] else "chưa xác minh"),
        "",
        "## Việc cần xem xét",
    ]
    issues = [
        *m["blockers"],
        *[
            r["id"] + " · " + r["status"] + " · " + r["text"]
            for r in m["rows"]
            if r["status"] not in ("SATISFIED", "NOT_APPLICABLE", "SUPERSEDED")
        ],
        *[a["id"] + " · " + a["reason"] for a in pending(x["actions"])],
    ]
    lines += ["- " + esc(t) for t in issues] or ["Không có sai lệch đã ghi nhận."]
    lines += ["", "## Thay đổi so với bản trước"]
    lines += [
        "- " + k + " · " + esc(", ".join(v)) for k, v in x["delta"].items() if v
    ] or ["Không đổi."]
    if depth != "REP-1":
        lines += [
            "",
            "## Đối chiếu từng rule",
            "",
            "| ID | Quy định | Kiểm tra | Quan sát | Bằng chứng | Kết luận |",
            "|---|---|---|---|---|---|",
        ]
        for r in m["rows"]:
            lines += [
                "| "
                + " | ".join(
                    map(
                        esc,
                        [
                            r["id"],
                            r["text"],
                            r["check"],
                            r["observed"],
                            ", ".join(r["evidence"]) or "—",
                            r["status"],
                        ],
                    )
                )
                + " |"
            ]
    labels = {
        "added": "Rule mới",
        "removed": "Rule đã bỏ",
        "changed": "Kết quả đổi",
        "evidence_updated": "Đổi bằng chứng",
        "runs": "Lượt thực thi",
        "states": "Trạng thái",
        "feedback": "Phản hồi và quyết định",
    }
    lines = [
        next(
            (
                v.replace("- " + k + " ·", "- " + label + " ·")
                for k, label in labels.items()
                if v.startswith("- " + k + " ·")
            ),
            v,
        )
        for v in lines
    ]
    for k, title in C["types"].items():
        rows = x["sections"][k]
        if depth == "REP-1" and k not in ["RPT-01", "RPT-16"]:
            continue
        if depth == "REP-2" and (
            not rows or k in ["RPT-02", "RPT-03", "RPT-04", "RPT-15"]
        ):
            continue
        lines += ["", "## " + k + " · " + title, ""]
        if not rows:
            lines += ["Chưa có dữ liệu."]
            continue
        for row in rows[:3] if depth == "REP-1" else rows:
            lines += ["- " + " · ".join(esc(a) + "=" + esc(b) for a, b in row.items())]
        if depth == "REP-1" and len(rows) > 3:
            lines += ["Xem REP-3 để đọc đầy đủ."]
    return "\n".join(lines) + "\n"
