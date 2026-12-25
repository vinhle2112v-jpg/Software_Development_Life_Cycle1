"""Run from the package root with python3 skills/sdlc/sdlc.py --help."""

from core.engine import *
from contextlib import closing

HELP = """SDLC 44.47.0 • local host bridge
  onboard PATH SCOPE | revision PATH | analyze REQUEST | plan PROJECT REQUEST
  approval-key PROJECT REQUEST NODE_ID
  lookup INDEX KEY | producer OUTPUT [SKILL] | contract NAME | check NAME FILE
  reference SOURCE TARGET STATE STACK_CSV REMAINING
  event GOVERNANCE_DIR PROJECT REQUEST ADAPTER EVENT
  status GOVERNANCE_DIR ACTOR SCOPE RUN
  trace|live|history|metrics GOVERNANCE_DIR ACTOR SCOPE [ID]
  optimize PROJECT REQUEST | questions REQUEST LIST | scope REQUEST ITEMS
  stop SIGNALS | compress CONTENT | delta BEFORE AFTER | benchmark ROOT ACTOR SCOPE
  report ROOT ACTOR SCOPE ID [json|md|REP-0|REP-1|REP-2|REP-3|delta|RPT-01..RPT-16]
  report-history ROOT ACTOR SCOPE ID | revision-report ROOT ACTOR SCOPE ID REV
  feedback|acceptance|aggregate|rework ROOT ACTOR SCOPE ID FILE
  evaluate [CASES] | doctor
Files are JSON. Use --help for this list. A plan never executes a tool."""


def main(cmd="--help", *args, workspace_root=None):
    if cmd in ["--help", "help"]:
        return HELP
    if cmd in ["accept", "reject", "reopen", "request-changes"]:
        kind = {
            "accept": "ACCEPTED",
            "reject": "REJECTED",
            "reopen": "REOPENED",
            "request-changes": "CHANGES_REQUESTED",
        }[cmd]
        require(load(args[4])["action"] == kind, "action mismatch")
        cmd = "acceptance"
    if cmd == "stop":
        return opt.terminate(load(args[0]))
    if cmd in (
        "report",
        "feedback",
        "acceptance",
        "aggregate",
        "rework",
        "report-history",
        "revision-report",
    ):
        from core.reporting import review, md, TYPES

        l = Ledger(*args[:3])
        l.feature_root = workspace_root or Path.cwd()
        with closing(l.db):
            name = args[3]
            value = args[4] if len(args) > 4 else "json"
            if cmd == "report-history":
                return review(l, "history", name)
            if cmd == "revision-report":
                return review(l, "revision", name, value)
            if cmd != "report":
                return review(l, cmd, name, load(value))
            item = review(l, cmd, name)
            value = {
                "changes": "RPT-07",
                "decisions": "RPT-08",
                "resources": "RPT-14",
                "deviations": "RPT-15",
                "pending": "RPT-16",
            }.get(value, value)
            if value == "compliance":
                return item["matrix"]
            if value == "json":
                return item
            if value == "delta":
                return item["delta"]
            if value in TYPES:
                return item["sections"][value]
            return md(item, None if value == "md" else value)
    if cmd == "onboard":
        return onboard(*args)
    if cmd == "revision":
        return revision(*args)
    if cmd == "analyze":
        return analyze(load(args[0]))
    if cmd == "optimize":
        q = load(args[1])
        return opt.split(q, plan(q, load(args[0])))
    if cmd in ["scope", "questions"]:
        return (opt.questions if cmd == "questions" else opt.boundary)(
            check("request", load(args[0])), load(args[1])
        )
    if cmd == "compress":
        return opt.compress(load(args[0]))
    if cmd == "delta":
        return opt.delta(load(args[0]), load(args[1]))
    if cmd == "benchmark":
        l = Ledger(*args)
        with closing(l.db):
            l.read()
            return opt.report(l.rows)
    if cmd == "plan":
        return plan(load(args[1]), load(args[0]))
    if cmd == "approval-key":
        p, q = map(load, args[:2])
        node = next(x for x in plan(q, p)["nodes"] if x["id"] == args[2])
        return digest([q, p, node])
    if cmd == "lookup":
        require(
            args[0]
            in "capabilities skills intents dependencies references producers consumers authority".split(),
            "index",
        )
        return reg(args[0])[args[1]]
    if cmd == "producer":
        return producer(*args)
    if cmd == "reference":
        return references(*args[:3], args[3].split(","), int(args[4]))
    if cmd in ["contract", "check"]:
        require(
            args[0] in ["request", "run", "workflow", "adapter", "project", "context"],
            "contract",
        )
        if cmd == "check":
            return check(args[0], load(args[1]))
        return load(D / "contracts" / (args[0] + ".schema.json"))
    if cmd == "event":
        root, p, q, a, e = args
        p, q, a, e = map(load, [p, q, a, e])
        l = Ledger(root, a["identity"], p["scope"])
        with closing(l.db):
            return run(l, p, q, a, e)
    if cmd in ("history", "trace", "metrics", "status", "live"):
        l = Ledger(*args[:3])
        with closing(l.db):
            return status(l, args[3]) if cmd == "status" else l.query(cmd, *args[3:])
    if cmd == "evaluate":
        return evaluate(load(args[0] if args else D / "examples/cases.json"))
    if cmd == "doctor":
        require(set(B) == set(S) and len(B) == 121 and len(C) == 30, "catalog drift")
        for name, b in B.items():
            require(
                (D.parent / name / "SKILL.md").is_file()
                and set(b["required"] + b["conditional"]) == set(C),
                "binding drift",
            )
        for n in ("run", "context", "request", "adapter", "project", "workflow"):
            example(n)
        t = main("evaluate")
        require(t["passed"] == t["total"], "routing regression")
        require(len(opt.CONFIG["mechanisms"]) == 15, "policy drift")
        return dict(
            skills=len(S),
            modules=len(C),
            contracts=6,
            cases=t["passed"],
            optimizations=15,
        )
    raise ValueError(HELP)


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        result = main(*sys.argv[1:])
        print(
            result
            if type(result) == str
            else json.dumps(result, ensure_ascii=False, indent=2)
        )
    except Exception as e:
        sys.exit("BLOCKED " + str(e))
