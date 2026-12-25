"""Backend specifications linked to decision digests and build evidence."""

from .features import (
    BASE,
    C,
    S,
    load,
    inside,
    readfile,
    require,
    validate,
    nonempty,
    digest,
    sha,
    ident,
)
import json

B = BASE / "engineering/backend"
CARDS = load(B / "catalog.json")
TOPICS = load(B / "topics.json")
SIGNALS = {
    "backend",
    "cache",
    "mutation",
    "pubsub",
    "outbox",
    "jobs",
    "realtime",
    "distributed",
    "replica",
    "shard",
    "saga",
    "scale",
    "cdn",
    "gateway",
}


def assess_pack(index):
    require(
        set(CARDS) == {"be-%02d" % i for i in range(1, 25)}
        and set(TOPICS) == set(map(str, range(1, 31))),
        "incomplete Backend Pack",
    )
    for k, c in CARDS.items():
        require(
            c["owner"] in S
            and set(c["groups"]) <= C.keys()
            and c["fields"]
            and index[k]["title"] == c["title"],
            "invalid backend category " + k,
        )
    for n, t in TOPICS.items():
        require(
            t["resources"] and all(n in CARDS[k]["topics"] for k in t["resources"]),
            "topic mapping " + n,
        )
    return dict(backend_groups=len(CARDS), backend_topics=len(TOPICS))


def selection(raw, values):
    signals = set(raw)
    groups = set(values)
    # Public pages inherit a quota group even without a server.
    if (
        signals <= {"web", "public", "static", "seo"}
        and not groups.intersection(
            {"api", "transaction", "data", "events", "dependencies"}
        )
        and not any(values.get("quota", {}).values())
    ):
        return {}
    if "credentials" in signals:
        signals.add("auth")
    if "finance" in signals:
        signals.add("mutation")
    if signals & {"replica", "shard", "saga"}:
        signals.add("distributed")
    if signals & {"outbox", "pubsub", "jobs"}:
        signals.add("async")
    if signals & {"cdn", "gateway"}:
        signals.add("scale")
    if not (
        signals & SIGNALS
        or signals & {"auth", "async", "finance", "storage"}
        or groups & {"api", "transaction", "data", "events", "quota", "dependencies"}
    ):
        return {}
    signals.add("backend")
    if "outbox" in signals:
        signals.add("mutation")
    result = {}
    for k, c in CARDS.items():
        hit = sorted(groups.intersection(c["groups"])) + [
            "@" + s for s in sorted(signals.intersection(c["signals"]))
        ]
        if hit:
            result[k] = hit
    return result


def rows(plan):
    return {
        k: dict(
            action="APPLY",
            reason="",
            parameters={
                f: plan["backend"]["defaults"].get(k, {}).get(f, "")
                for f in CARDS[k]["fields"]
            },
            test="",
        )
        for k in plan["backend"]["selected"]
    }


def options(selected, values, enabled):
    defaults = {}
    for k, group in [("be-01", "api"), ("be-08", "quota")]:
        if k in selected:
            g = values.get(group, {})
            defaults[k] = {
                key: str(g[field])
                for key in CARDS[k]["fields"]
                for field in ["endpoint" if key == "path" else key]
                if type(g.get(field)) in (str, int)
            }
    return dict(
        selected=selected, defaults=defaults, required=bool(enabled and selected)
    )


def check(plan, review):
    validate(load(B / "review.schema.json"), review)
    require(set(review) == set(plan["backend"]["selected"]), "backend review coverage")
    require(not plan["blockers"], "blocked route")
    for k, r in review.items():
        require(nonempty(r), "incomplete " + k)
        if r["action"] == "APPLY":
            params = r["parameters"]
            require(params.keys() == set(CARDS[k]["fields"]), "missing parameters " + k)
            for key, value in plan["backend"]["defaults"].get(k, {}).items():
                require(params[key] == value, "feature mismatch " + k + "." + key)
            for name in ("limit", "windowSeconds", "timeoutMs", "poolMax", "replicas"):
                if name in params:
                    require(
                        params[name].isascii()
                        and params[name].isdigit()
                        and int(params[name]) > 0,
                        "positive integer " + name,
                    )
        else:
            require(
                r["parameters"] == {"exception": r["reason"]}
                and r["test"] == "EXCLUDED",
                "exclusion requires matching rationale",
            )
    require(
        any(r["action"] == "APPLY" for r in review.values()),
        "cannot exclude entire pack",
    )
    return dict(status="REVIEW_REQUIRED", basis=plan["basis"], digest=digest(review))


def results(root, info, doc, revision):
    return verify_evidence(root, info, doc, revision, "backend", B)


def verify_evidence(root, info, doc, revision, pack, folder):
    validate(load(folder / "results.schema.json"), doc)
    require(
        doc["feature"] == info["feature"]
        and doc["revision"] == revision
        and doc["decision_digest"] == info["decision_digest"],
        "stale " + pack + " evidence",
    )
    expected = {
        k: r["test"]
        for k, r in info[pack + "_review"].items()
        if r["action"] == "APPLY"
    }
    require(expected, "no approved " + pack + " test plan")
    actual = doc["results"]
    states = {}
    for k in sorted(expected.keys() | actual.keys()):
        if k not in expected:
            state = "OUT_OF_SCOPE"
        elif k not in actual:
            state = "MISSING"
        else:
            x = actual[k]
            f = inside(root, x["file"])
            if x["test"] != expected[k]:
                state = "WRONG_TEST"
            elif not f.is_file() or sha(f.read_bytes()) != x["sha256"]:
                state = "STALE"
            else:
                state = x["result"]
        states[k] = state
    return dict(
        feature=info["feature"],
        revision=revision,
        decision_digest=info["decision_digest"],
        digest=digest(doc),
        checks=states,
        status="MATCHED" if all(v == "PASS" for v in states.values()) else "BLOCKED",
    )


def cli(root, op, *args):
    from .engineering import route, assess

    if op == "catalog":
        return CARDS
    if op == "topics":
        return TOPICS
    if op == "topic":
        return TOPICS[args[0]]
    if op == "guide":
        return (
            (B / (ident(args[0].lower()) + ".md")).read_text(encoding="utf-8")
            if args[0].lower() in CARDS
            else CARDS[args[0]]
        )
    fid = ident(args[0])
    plan, _, _ = route(root, fid)
    if op == "plan":
        return dict(
            **plan["backend"],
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
    raise ValueError("unknown backend command")
