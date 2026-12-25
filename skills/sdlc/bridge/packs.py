"""Specialty reviews and measured release criteria, starting in v18."""

from .features import (
    BASE,
    load,
    readfile,
    inside,
    ident,
    require,
    nonempty,
    digest,
    validate,
    S,
    encoded,
    sha,
)
from . import backend

B = BASE / "engineering/packs"
CAT = load(B / "catalog.json")
CARDS = load(B / "topics.json")
VERSION = max(c["major"] for c in CAT.values())


def assess_pack(index):
    require(
        {p["major"] for p in CAT.values()} == set(range(18, VERSION + 1)), "roadmap gap"
    )
    for k, c in CAT.items():
        require(
            c["owner"] in S
            and all(
                CARDS[t]["pack"] == k and index[t]["title"] == CARDS[t]["title"]
                for t in c["topics"]
            ),
            "pack index " + k,
        )
        require(set(c["depends"]) <= CAT.keys(), "unresolved pack")
    require(
        set(CARDS) == {t for c in CAT.values() for t in c["topics"]},
        "unassigned topics",
    )
    return dict(specialty_packs=len(CAT), specialty_topics=len(CARDS))


def select(s, values, profile):
    signals = set(s) | set(values) | {"all"}
    manual = profile.get("specialties", [])
    require(
        type(manual) == list
        and len(set(manual)) == len(manual)
        and set(manual) <= CAT.keys(),
        "unknown or repeated specialty",
    )
    active = {}
    waves = []
    for name, c in CAT.items():
        hits = sorted(signals.intersection(c["signals"]))
        if name in manual:
            hits.append("explicit")
        if hits:
            active[name] = hits

    def include(k, stack):
        require(k not in stack, "pack cycle")
        for dep in CAT[k]["depends"]:
            active.setdefault(dep, ["dependency:" + k])
            include(dep, stack + [k])

    for k in list(active):
        include(k, [])
    pending = set(active)
    while pending:
        ready = sorted(k for k in pending if not set(CAT[k]["depends"]) & pending)
        require(ready, "circular schedule")
        waves.append(ready)
        pending.difference_update(ready)
    return dict(
        active=active,
        waves=waves,
        selected={t: k for w in waves for k in w for t in CAT[k]["topics"]},
        required=profile.get("packs_review", False),
        registry=digest([CAT, CARDS]),
    )


def rows(plan):
    return {
        k: dict(
            action="APPLY",
            reason="",
            owner="",
            task="",
            test="",
            requirement="",
            metric=CARDS[k]["metric"],
            limit=0 if CARDS[k]["mode"] == "zero" else None,
        )
        for k in plan["packs"]["selected"]
    }


def check(plan, doc):
    validate(load(B / "review.schema.json"), doc)
    p = plan["packs"]
    require(
        not plan["blockers"] and p["selected"].keys() == doc.keys() and nonempty(doc),
        "specialty coverage",
    )
    seen = set()
    for k, r in doc.items():
        c = CARDS[k]
        require(c["metric"] == r["metric"], "metric mismatch")
        if r["action"] == "EXCLUDE":
            require(
                r["test"] == "EXCLUDED"
                and r["limit"] == 0
                and k not in ["architecture-09", "orchestration-07"],
                "invalid exclusion",
            )
            continue
        require(ident(r["test"]) != "EXCLUDED" and ident(r["task"]), "test required")
        from .artifacts import resolve

        for kind in ("requirement", "task", "test"):
            resolve(plan, kind, r[kind])
        seen.add(c["pack"])
        if c["mode"] == "zero":
            require(r["limit"] == 0, "fixed zero gate")
        if c["mode"] == "min":
            require(r["limit"] > 0, "positive threshold")
        if c["metric"].endswith("Bps") and c["mode"] == "min":
            require(r["limit"] <= 10000, "invalid ratio")
    require(seen == p["active"].keys(), "empty pack approval")
    return dict(status="REVIEW_REQUIRED", basis=plan["basis"], digest=digest(doc))


def graph(doc):
    require(
        set(doc) == {"allowed", "actual"}
        and type(doc["allowed"]) == type(doc["actual"]) == dict
        and doc["allowed"],
        "need module maps",
    )
    allowed, actual = doc["allowed"], doc["actual"]
    for g in (allowed, actual):
        for k, v in g.items():
            ident(k)
            require(type(v) == list and len(v) == len(set(v)), "bad edges")
            for item in v:
                ident(item)
    unknown = sorted(actual.keys() ^ allowed.keys())
    bad = sorted(
        (k, d)
        for k, v in actual.items()
        for d in v
        if d not in allowed.get(k, []) or d not in actual
    )
    pending = set(actual)
    while pending:
        ready = {k for k in pending if not pending.intersection(actual[k])}
        if not ready:
            break
        pending -= ready
    return dict(
        status="BLOCKED" if bad or pending or unknown else "MATCHED",
        forbidden=bad,
        cycleOrDependent=sorted(pending),
        moduleDrift=unknown,
    )


def results(root, info, doc, revision):
    verdict = backend.verify_evidence(root, info, doc, revision, "packs", B)
    measures = {}
    for k, state in verdict["checks"].items():
        if state != "PASS":
            continue
        c = CARDS[k]
        r = info["packs_review"][k]
        entry = doc["results"][k]
        path = inside(root, entry["file"])
        obs = readfile(path)
        validate(load(B / "observation.schema.json"), obs)
        require(
            sha(path.read_bytes()) == entry["sha256"]
            and nonempty(obs)
            and obs["feature"] == info["feature"]
            and obs["revision"] == revision
            and obs["test"] == r["test"]
            and obs["metric"] == c["metric"],
            "unbound observation " + k,
        )
        a, b = obs["value"], r["limit"]
        measures[k] = dict(value=a, limit=b, mode=c["mode"], metric=c["metric"])
        if not (a >= b if c["mode"] == "min" else a <= b):
            verdict["checks"][k] = "THRESHOLD_FAILED"
    verdict.update(
        measures=measures,
        status=(
            "MATCHED"
            if all(v == "PASS" for v in verdict["checks"].values())
            else "BLOCKED"
        ),
    )
    return verdict


def page(plan, budget, offset):
    from .engineering import get_record

    ids = list(plan["packs"]["selected"])
    require(0 <= offset <= len(ids), "invalid cursor")
    items = {}
    for k in ids[offset:]:
        record = get_record(k, {})
        row = dict(
            title=record["title"],
            summary=record["summary"],
            metric=CARDS[k]["metric"],
            mode=CARDS[k]["mode"],
        )
        if len(encoded({**items, k: row})) > budget * 3:
            break
        items[k] = row
    require(items or offset == len(ids), "budget too small for next item")
    end = offset + len(items)
    return dict(
        items=items,
        basis=plan["basis"],
        # 4 bytes/token for these compact summaries only. Admission above
        # deliberately retains the conservative 3 byte ceiling.
        estimatedTokens=(len(encoded(items)) + 3) // 4,
        reservedTokens=(len(encoded(items)) + 2) // 3,
        next=end if end < len(ids) else None,
        deferred=len(ids) - end,
    )


def cli(root, op, *args):
    from .engineering import route, assess

    if op == "catalog":
        return CAT
    if op == "guide":
        require(args[0] in CAT, "unknown pack")
        return (B / (args[0] + ".md")).read_text(encoding="utf-8")
    if op == "graph":
        return graph(readfile(args[0]))
    fid = ident(args[0])
    plan, profile, _ = route(root, fid)
    if op == "plan":
        return dict(
            **plan["packs"],
            basis=plan["basis"],
            status=plan["status"],
            blockers=plan["blockers"],
        )
    if op == "template":
        return rows(plan)
    if op == "check":
        return check(plan, readfile(args[1]))
    if op == "report":
        info = assess(root, fid)
        return dict(
            results(root, info, readfile(args[1]), args[2]), approval="UNVERIFIED"
        )
    if VERSION >= 30 and op == "page":
        if len(args) > 1:
            require(
                len(args) == 3 and args[2] == plan["basis"],
                "cursor requires current basis",
            )
        require(not plan["blockers"], "blocked route")
        return page(plan, profile["budget"], int(args[1]) if len(args) > 1 else 0)
    if VERSION >= 30 and op == "schedule":
        return dict(
            waves=plan["packs"]["waves"],
            scope={
                n: list(plan[n]["selected"])
                for n in ("frontend", "backend", "database", "security", "packs")
            },
            required={
                n: plan[n]["required"]
                for n in ("frontend", "backend", "database", "security", "packs")
            },
            basis=plan["basis"],
            status=plan["status"],
            blockers=plan["blockers"],
        )
    raise ValueError("unknown packs operation")
