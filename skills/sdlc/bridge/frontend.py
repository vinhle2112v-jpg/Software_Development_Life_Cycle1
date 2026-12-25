"""Frontend specifications linked to decision digests and build evidence."""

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

B = BASE / "engineering/frontend"
CARDS = load(B / "catalog.json")
TOPICS = load(B / "topics.json")
import re

SIGNALS = {
    "frontend",
    "form",
    "interactive",
    "network",
    "client-cache",
    "analytics",
    "seo",
    "motion",
    "pwa",
    "offline",
}
PREFIX = "RND PRF STA NET CHE ARC SEC A11Y OBS".split()


def assess_pack(index):
    require(
        set(CARDS) == {"fe-%02d" % i for i in range(1, 25)}
        and set(TOPICS) == {f"{p}-{i:02}" for p in PREFIX for i in range(1, 21)},
        "incomplete Frontend Pack",
    )
    for k, c in CARDS.items():
        require(
            c["owner"] in S
            and set(c["groups"]) <= C.keys()
            and c["fields"]
            and index[k]["title"] == c["title"],
            "invalid frontend group " + k,
        )
        verify_content(k, c)
    for key, t in TOPICS.items():
        require(
            key in CARDS[t["resource"]]["topics"]
            and PREFIX[t["image"] - 1] + "-%02d" % t["position"] == key,
            "invalid topic " + key,
        )
    return dict(frontend_groups=len(CARDS), frontend_topics=len(TOPICS))


def selection(raw, values):
    signals = set(raw)
    groups = set(values)
    if not (
        signals & {"web", "ui", "frontend", "form", "pwa", "seo"}
        or groups & {"ui", "routing", "ux"}
    ):
        return {}
    if signals & {"pwa", "offline"}:
        signals.update(["offline", "pwa"])
    if "routing" in groups or signals & {"frontend", "form", "seo", "pwa"}:
        signals.add("web")
    if "credentials" in signals:
        signals.add("form")
    if "ui" in groups:
        signals.add("interactive")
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
                f: plan["frontend"]["defaults"].get(k, {}).get(f, "")
                for f in CARDS[k]["fields"]
            },
            test="",
        )
        for k in plan["frontend"]["selected"]
    }


def options(selected, values, enabled):
    for k in selected:
        verify_content(k, CARDS[k])
    defaults = {}
    for k, group in [
        ("fe-06", "api"),
        ("fe-10", "accessibility"),
        ("fe-11", "localization"),
        ("fe-14", "ui"),
        ("fe-15", "ux"),
        ("fe-19", "routing"),
    ]:
        if k in selected:
            g = values.get(group, {})
            defaults[k] = {
                key: str(g[field])
                for key in CARDS[k]["fields"]
                for field in [key]
                if type(g.get(field)) in (str, int)
            }
    return dict(
        selected=selected, defaults=defaults, required=bool(enabled and selected)
    )


def check(plan, review):
    validate(load(B / "review.schema.json"), review)
    require(
        set(review) == set(plan["frontend"]["selected"]), "frontend review coverage"
    )
    require(not plan["blockers"], "blocked route")
    for k, r in review.items():
        require(nonempty(r), "incomplete " + k)
        if r["action"] == "APPLY":
            params = r["parameters"]
            require(params.keys() == set(CARDS[k]["fields"]), "missing parameters " + k)
            for key, value in plan["frontend"]["defaults"].get(k, {}).items():
                require(params[key] == value, "feature mismatch " + k + "." + key)
            if "cls" in params:
                require(
                    re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", params["cls"]),
                    "nonnegative CLS",
                )
            if "durationMs" in params:
                require(
                    re.fullmatch("[0-9]+", params["durationMs"]), "nonnegative duration"
                )
            for name in ("timeoutMs", "lcpMs", "inpMs"):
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
    validate(load(B / "results.schema.json"), doc)
    require(
        doc["feature"] == info["feature"]
        and doc["revision"] == revision
        and doc["decision_digest"] == info["decision_digest"],
        "stale frontend evidence",
    )
    expected = {
        k: r["test"]
        for k, r in info["frontend_review"].items()
        if r["action"] == "APPLY"
    }
    require(expected, "no approved frontend test plan")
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
            if not nonempty(x["browser"]) or not re.fullmatch(
                "[1-9][0-9]{1,4}x[1-9][0-9]{1,4}", x["viewport"]
            ):
                state = "MISSING_ENVIRONMENT"
            elif x["test"] != expected[k]:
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
        environments={k: x["browser"] + " " + x["viewport"] for k, x in actual.items()},
        status="MATCHED" if all(v == "PASS" for v in states.values()) else "BLOCKED",
    )


def cli(root, op, *args):
    if op == "vitals":
        return vitals(readfile(args[0]))
    from .engineering import route, assess

    if op == "catalog":
        return CARDS
    if op == "modern-web-guidance":
        return (B / "modern-web-guidance.md").read_text(encoding="utf-8")
    if op == "topics":
        if not args:
            return TOPICS
        prefix = args[0].upper()
        require(prefix in PREFIX, "unknown image code")
        return {k: t for k, t in TOPICS.items() if k.startswith(prefix + "-")}
    if op == "topic":
        return TOPICS[args[0].upper()]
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
            **plan["frontend"],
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
    raise ValueError("unknown frontend command")


def vitals(doc):
    """Compare nearest-rank p75 against project budgets. Never equate lab with field."""
    import math

    keys = {"lcpMs", "inpMs", "cls"}
    require(
        set(doc) == {"cohort", "source", "minimum", "budgets", "samples"}
        and doc["source"] in ("lab", "field"),
        "invalid metric set",
    )
    require(
        isinstance(doc["cohort"], str)
        and nonempty(doc["cohort"])
        and type(doc["minimum"]) == int
        and doc["minimum"] > 0,
        "cohort and minimum required",
    )
    require(
        set(doc["samples"]) == keys == set(doc["budgets"]), "expected LCP, INP and CLS"
    )
    metrics = {}
    for k in sorted(keys):
        values = doc["samples"][k]
        limit = doc["budgets"][k]
        require(
            type(values) == list
            and all(
                type(x) in (int, float) and 0 <= x <= 1e12 and math.isfinite(x)
                for x in [limit, *values]
            ),
            "invalid measurement",
        )
        n = len(values)
        p75 = sorted(values)[math.ceil(0.75 * n) - 1] if n else None
        state = (
            "INSUFFICIENT"
            if n < doc["minimum"]
            else "OVER" if p75 > limit else "WITHIN"
        )
        metrics[k] = dict(n=n, p75=p75, budget=limit, state=state)
    status = (
        "LAB_ONLY"
        if doc["source"] == "lab"
        else (
            "WITHIN_BUDGET"
            if all(m["state"] == "WITHIN" for m in metrics.values())
            else "BLOCKED"
        )
    )
    return dict(
        status=status, cohort=doc["cohort"], source=doc["source"], metrics=metrics
    )


def verify_content(k, c):
    r = load(B.parent / "resources" / (k + ".json"))
    require(
        "topic-digest:" + digest({t: TOPICS[t] for t in c["topics"]})
        in r["references"],
        "topic changed " + k,
    )
    if k == "fe-02":
        require(
            "guide-sha256:" + sha((B / "modern-web-guidance.md").read_bytes())
            in r["references"],
            "modern guidance changed",
        )
