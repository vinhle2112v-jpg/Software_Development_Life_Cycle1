"""Bounded process planning and runtime checks. No application rules."""

from pathlib import Path
import time, json, hashlib, math


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def raw(x):
    return json.dumps(
        x, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def key(x):
    return hashlib.sha256(raw(x)).hexdigest()


CONFIG = json.loads(Path(__file__).with_name("limits.json").read_text(encoding="utf-8"))


def limits(q):
    return {**CONFIG["limits"], **q.get("process", {}).get("limits", {})}


def boundary(q, items):
    p = q.get("process", {})
    groups = {
        "IN_SCOPE": p.get("targets", [q["scope"]]),
        "REQUIRED_DEPENDENCY": p.get("dependencies", []),
        "RELATED": p.get("related", []),
        "OUT_OF_SCOPE": p.get("excluded", []),
    }
    result = {}
    for group, values in groups.items():
        for v in values:
            require(v not in result, "CONFLICT_DETECTED")
            result[v] = group
    return {v: result.get(v, "DISCOVERED_ISSUE") for v in items}


def questions(q, rows):
    cap = limits(q)["questions"]
    grouped = {k: [] for k in ["Q0", "Q1", "Q2", "Q3", "Q4"]}
    for row in rows:
        require(row["priority"] in grouped, "unknown question priority")
        grouped[row["priority"]].append(row["id"])
    now = grouped["Q0"] + grouped["Q1"]
    return dict(
        ask=now[:cap],
        deferred=now[cap:] + grouped["Q2"],
        safe_default_candidates=grouped["Q3"],
        lookup=grouped["Q4"],
        blocking=grouped["Q0"],
    )


def compress(data):
    level = data["level"]
    require(type(level) == int and 0 <= level <= 3, "level")
    rows = data["sections"]
    chosen = set(data["selected"])
    require(chosen <= {r["id"] for r in rows}, "missing section")
    out = dict(
        source=data["source"], digest=key(rows), level=level, sections=[], omitted=[]
    )
    for r in rows:
        if level != 3 and r["id"] not in chosen:
            out["omitted"].append(r["id"])
            continue
        text = r["text"]
        view = [r["id"], text.split(". ")[0][:200], text, text][level]
        out["sections"].append(dict(id=r["id"], content=view, partial=view != text))
    require(len(raw(out)) <= data["budget"], "CONTEXT_LIMIT")
    return out


def depth(q, w, n):
    p = q.get("process", {})
    floor = {
        "EXPLORATORY": 1,
        "LIGHTWEIGHT": 1,
        "STANDARD": 1,
        "HIGH_ASSURANCE": 3,
        "REGULATED": 4,
    }[w["profile"]]
    phase = n["skill"]
    score = max(p.get("complexity", 2), p.get("impact", 1), floor)
    if phase in ["sdlc-research", "sdlc-inception", "sdlc-design", "sdlc-definition"]:
        score = max(score, p.get("uncertainty", 1), p.get("novelty", 1))
    if (
        phase in ["sdlc-release", "sdlc-deployment", "sdlc-security-verification"]
        or n["action"] == "release"
    ):
        score = max(score, 3)
    return score


def split(q, w, r=None):
    lim = limits(q)
    p = q.get("process", {})
    boundary(q, [])
    left = w["nodes"][(r or {}).get("cursor", 0) :]
    available = (r or q)["tokens"]
    reserve = math.ceil(q["tokens"] * lim["reserve_percent"] / 100)
    pool = max(0, available - reserve)
    weights = [depth(q, w, n) for n in left]
    slices = []
    for n, d in zip(left, weights):
        nq, ns, nr = CONFIG["research"][d]
        share = pool * d // sum(weights)
        slices.append(
            dict(
                node=n["id"],
                skill=n["skill"],
                objective=q["id"],
                depends_on=n["needs"],
                depth="D" + str(d),
                documentation="DOC-" + str(d),
                document=doc(
                    "DOC-" + str(d), p.get("changed", []), p.get("mandatory", [])
                ),
                target_tokens=share,
                research=dict(
                    questions=nq, sources=ns, rounds=min(nr, lim["research_rounds"])
                ),
                checkpoint=True,
                mandatory=p.get("mandatory", []),
            )
        )
    return dict(
        reuse=[
            dict(
                skill=x, depth="D0", documentation="DOC-0", condition="verify baseline"
            )
            for x in w["skipped"]
        ],
        slices=slices,
        limits=lim,
        reserve=reserve,
        available=pool,
        remaining_calls=min((r or q)["calls"], lim["calls"]),
        stop=w["stop"],
    )


def warning(q, r):
    caps = dict(q, calls=min(q["calls"], limits(q)["calls"]))
    used = max(
        [
            100 * (caps[k] - r[k]) / caps[k]
            for k in ("tokens", "calls", "cost")
            if caps[k]
        ]
        or [0]
    )
    return next(
        (
            tag
            for cutoff, tag in zip(
                reversed(CONFIG["thresholds"]),
                ["STOP", "CHECKPOINT", "ESSENTIAL", "NO_EXPANSION", "REASSESS"],
            )
            if used >= cutoff
        ),
        "NORMAL",
    )


def guard(q, w, r, e, l):
    policy = split(q, w, r)
    step = policy["slices"][0]
    lim = policy["limits"]
    h = r["refs"]
    usage = e["estimate"]
    require(
        all(
            type(usage[k]) == int and usage[k] >= 0 for k in ("tokens", "calls", "cost")
        ),
        "invalid reservation",
    )
    require(
        usage["tokens"] <= policy["available"]
        and usage["calls"] <= policy["remaining_calls"]
        and usage["cost"] <= r["cost"],
        "BUDGET_EXHAUSTED",
    )
    require(time.time() - int(h["started"]) <= lim["seconds"], "TIME_LIMIT")
    require(usage["calls"] >= 1 and type(usage["calls"]) == int, "calls")
    items = e.get("targets", [])
    groups = boundary(q, items)
    require(all(type(t) == str for t in items) and type(items) == list, "targets")
    require(
        set(groups.values()) <= {"IN_SCOPE", "REQUIRED_DEPENDENCY"}, "SCOPE_BOUNDARY"
    )
    if (
        "targets" in q.get("process", {})
        and w["nodes"][r["cursor"]]["action"] != "read"
    ):
        require(items, "targets required")
    if warning(q, r) in ["NO_EXPANSION", "ESSENTIAL", "CHECKPOINT", "STOP"]:
        require(
            "REQUIRED_DEPENDENCY" not in groups.values() or not e.get("expansions"),
            "SCOPE_BOUNDARY",
        )
    require(e.get("parallel", 1) == 1, "parallel disabled")
    require(
        type(e.get("depth", 1)) == int and 1 <= e.get("depth", 1) <= lim["depth"],
        "DEPTH_LIMIT",
    )
    for k in [
        "tools",
        "replans",
        "expansions",
        "alternatives",
        "reviews",
        "research_rounds",
        "sources",
        "research_questions",
        "questions",
    ]:
        value = e.get(
            k,
            int(
                (k == "reviews" and "review" in step["skill"])
                or (k == "research_rounds" and step["skill"] == "sdlc-research")
                or (k == "replans" and step["skill"] == "sdlc-replanning")
            ),
        )
        require(type(value) == int and value >= 0, "invalid counter")
        if (
            k == "research_rounds"
            and step["skill"] == "sdlc-research"
            or k == "reviews"
            and "review" in step["skill"]
            or k == "replans"
            and step["skill"] == "sdlc-replanning"
        ):
            require(value >= 1, "missing round")
        ceiling = {
            "sources": step["research"]["sources"],
            "research_questions": step["research"]["questions"],
            "research_rounds": step["research"]["rounds"],
        }.get(k, lim.get(k))
        idx = (
            ("run" if k in ["tools", "replans", "expansions"] else step["node"])
            + "."
            + k
        )
        total = value if k == "questions" else int(h.get(idx, "0")) + value
        require(total <= ceiling, k.upper() + "_LIMIT")
        h[idx] = str(total)
    attempts = step["node"] + ".attempts"
    require(int(h.get(attempts, "0")) <= lim["retries"], "RETRY_LIMIT")
    progress = []
    for eid in e.get("new_evidence", []):
        x = l.ref(
            eid, "evidence", "decision", "knowledge", "approve", "artifact", "revision"
        )
        require(
            l.live(eid) and x["time_ns"] > l.ref(r["history"][-1])["time_ns"],
            "stale evidence",
        )
        progress.append(
            x.get("digest")
            or key(
                {
                    k: x[k]
                    for k in ["selected", "target", "finding", "receipt"]
                    if k in x
                }
            )
        )
    fp = key([step["node"], e["inputs"], sorted(set(progress))])
    require("seen." + fp not in h, "NO_PROGRESS")
    if attempts in h and h.get(step["node"] + ".last") == key(e["inputs"]):
        require(any(("evidence." + v) not in h for v in progress), "NO_PROGRESS")
    h[step["node"] + ".last"] = key(e["inputs"])
    for v in progress:
        h["evidence." + v] = "1"
    h["seen." + fp] = "1"
    h[attempts] = str(int(h.get(attempts, "0")) + 1)
    return dict(slice=step, scope=groups, limits=lim, reserve=policy["reserve"])


def benchmark(records):
    report = {}
    for basis in ["estimated", "measured"]:
        subset = [x for x in records if x.get("basis") == basis]
        report[basis] = dict(
            samples=len(subset),
            tokens=sum(x["tokens"] for x in subset),
            calls=sum(x["calls"] for x in subset),
            cost=sum(x["cost"] for x in subset),
        )
    return report


def delta(old, new):
    return dict(
        added=sorted(new.keys() - old.keys()),
        removed=sorted(old.keys() - new.keys()),
        modified=sorted(k for k in old.keys() & new.keys() if old[k] != new[k]),
        unchanged=sorted(k for k in old.keys() & new.keys() if old[k] == new[k]),
    )


def report(rows):
    actual = {}
    records = []
    for row in rows:
        if row["op"] == "usage":
            records.append(row)
        if row["op"] == "metric" and row["unit"] in ["tokens", "cost", "calls"]:
            actual.setdefault(row["measure"], {})[row["unit"]] = row["value"]
    records.extend(dict(m, basis="measured") for m in actual.values() if len(m) == 3)
    return benchmark(records)


def terminate(signals):
    order = [
        ("cancelled", "USER_CANCELLED", "CANCELLED"),
        ("unknown_effect", "DEPENDENCY_BLOCKED", "RECONCILING"),
        ("conflict", "CONFLICT_DETECTED", "BLOCKED"),
        ("authority", "AUTHORITY_LIMIT", "BLOCKED"),
        ("risk", "RISK_THRESHOLD", "BLOCKED"),
        ("dependency", "DEPENDENCY_BLOCKED", "BLOCKED"),
        ("approval", "WAITING_APPROVAL", "WAITING_APPROVAL"),
        ("input", "WAITING_INPUT", "WAITING_INPUT"),
        ("duplicate", "DUPLICATE_WORK", "COMPLETED"),
        ("objective", "OBJECTIVE_MET", "COMPLETED"),
        ("scope", "SCOPE_COMPLETED", "COMPLETED"),
        ("sufficient", "SUFFICIENT_EVIDENCE", "COMPLETED"),
        ("budget", "BUDGET_EXHAUSTED", "PAUSED"),
        ("context", "CONTEXT_LIMIT", "PAUSED"),
        ("time", "TIME_LIMIT", "PAUSED"),
        ("retry", "RETRY_LIMIT", "BLOCKED"),
        ("depth", "DEPTH_LIMIT", "BLOCKED"),
        ("stalled", "NO_PROGRESS", "BLOCKED"),
        ("low_value", "NO_ADDITIONAL_VALUE", "PARTIAL"),
    ]
    require(
        set(signals) <= {k for k, _, _ in order} | {"verified"}
        and all(type(v) == bool for v in signals.values()),
        "unknown stop signal",
    )
    for k, reason, status in order:
        if signals.get(k):
            if status == "COMPLETED" and not signals.get("verified"):
                return dict(reason="DEPENDENCY_BLOCKED", status="BLOCKED")
            return dict(reason=reason, status=status)
    return dict(reason="CONTINUE", status="RUNNING")


def doc(depth, changed, required):
    require(depth in ["DOC-" + str(i) for i in range(5)], "invalid depth")
    parts = ["event", "delta", "criteria", "alternatives", "compliance"]
    return dict(
        sections=sorted(set(parts[: int(depth[-1]) + 1] + required)),
        mode="delta" if changed else "create",
        affected=changed,
    )
