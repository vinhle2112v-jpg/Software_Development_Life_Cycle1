"""Offline SDLC entry point, integration commands and legacy runtime bridge."""

from .install import manage, describe
from .project import *
import argparse, sys
import sdlc as legacy


def lifecycle(root, op, args):
    parse = argparse.ArgumentParser(prog="sdlc " + op)
    parse.add_argument("--agent", choices=["auto", *HOSTS])
    parse.add_argument("--mode", choices=["minimal", "standard", "full"])
    parse.add_argument(
        "--dry-run", "--plan", "--check", dest="dry_run", action="store_true"
    )
    parse.add_argument(
        "--instructions", action=argparse.BooleanOptionalAction, default=None
    )
    parse.add_argument("--version", choices=[V])
    g = parse.add_mutually_exclusive_group()
    for name in ("project", "workspace", "global"):
        g.add_argument("--" + name, dest="location", action="store_const", const=name)
    options = parse.parse_args(args)
    if options.location == "global":
        root = Path.home().resolve()
    require(
        root != BASE and root.is_dir(),
        "choose a target project outside the framework root",
    )
    return manage(root, op, options)


def diagnostics(root):
    c = legacy.main("doctor")
    registry = load(I / "bindings.json")
    require(set(registry) == set(S), "missing bindings")
    for p in (I / "contracts").glob("*.schema.json"):
        name = p.name.split(".")[0]
        contract(name, examples(name))
    for name in agents():
        contract("adapter", load(I / "adapters" / (name + ".json")))
    for name, group in [("hook", "hooks"), ("tool", "tools"), ("command", "commands")]:
        for value in load(I / (group + ".json")).values():
            contract(name, value)
    require(len(load(I / "modules.json")) == 30, "module mismatch")
    from .features import C, BIND, F

    require(
        len(C) == 36
        and len(load(F / "mechanisms.json")) == 24
        and set(S) == set(BIND)
        and all(S[k]["feature"] == b for k, b in BIND.items()),
        "feature registry mismatch",
    )
    from .engineering import audit

    engineering = audit()
    from .engineering import INDEX, backend

    engineering.update(backend.assess_pack(INDEX))
    from . import packs

    engineering.update(packs.assess_pack(INDEX))
    from . import security

    engineering.update(security.assess_pack(INDEX))
    from . import database

    engineering.update(database.assess_pack(INDEX))
    from . import frontend

    engineering.update(frontend.assess_pack(INDEX))
    from .conversation import bindings
    engineering["conversation_bindings"] = len(bindings())
    from .advice import bindings as advice_bindings, CAT
    engineering.update(advisory_bindings=advice_bindings(), decision_groups=len(CAT))
    from .guide import LIB
    pins=load(LIB/"index.json")
    require(set(pins)==set(S) and all(meta.get("contract_version")=="2.0" for meta in S.values()),"skill contract drift")
    engineering.update(skill_contract="2.0",context_maps=len(pins))
    install = describe(root)
    return dict(
        c,
        **engineering,
        version=V,
        installation=install,
        health=(
            "ATTENTION"
            if install.get("drift") or install.get("compatible") == False
            else "OK"
        ),
        agent=detect(root),
        python=sys.version.split()[0],
        sqlite=sqlite3.sqlite_version,
        feature_groups=36,
        feature_mechanisms=24,
        feature_bindings=len(BIND),
        integrations=30,
        integration_contracts=10,
        configuration=config(root),
        external_hooks="host verification required",
    )


def agents():
    return [agent(k)["name"] for k in HOSTS]


def dispatch(root, cmd, *args):
    root = Path(root).resolve()
    require(root.is_dir(), "missing root")
    if cmd == "guide":
        from .guide import cli
        return cli(root, *args)
    if cmd == "memory":
        from .memory import cli
        return cli(root,*args)
    if cmd == "advice":
        from .advice import cli
        return cli(root,*args)
    if cmd in ("conversation", "chat"):
        from .conversation import cli
        return cli(root,*args)
    if cmd == "ai":
        from .supervisor import main
        return main(root,*args)
    if cmd in ("version", "--version"):
        return V
    if cmd in ("install", "uninstall", "rollback", "update", "migrate"):
        return lifecycle(root, cmd, args)
    if cmd in ("audit", "simulation", "benchmark"):
        import subprocess

        run = subprocess.run(
            [sys.executable, "-B", str(BASE / "audit/run.py"), str(root), cmd, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        require(run.returncode == 0, run.stderr.strip() or "audit execution failed")
        return json.loads(run.stdout)
    if cmd == "physical":
        from .physical import verify_database
        from .engineering import route as engineering_route, check_decision
        from .features import readfile

        fid, decision, dbfile, field = args
        plan = engineering_route(root, fid)[0]
        proposal = readfile(inside(root, decision))
        check_decision(plan, proposal)
        return verify_database(
            inside(root, dbfile),
            field,
            plan["database"]["cross"]["rules"][field],
            plan["basis"],
        )
    if cmd == "doctor":
        r = diagnostics(root)
        if args and args[0] == "--project":
            r.update(workspace=inventory(root), project=project(root))
        if args and args[0] == "--agent":
            r.update(capabilities=agent(detect(root)))
        return r
    if cmd == "backend":
        from .backend import cli

        return cli(root, *args)
    if cmd in ("security", "privacy"):
        from .security import cli

        return cli(root, *args)
    if cmd == "packs":
        from .packs import cli

        return cli(root, *args)
    if cmd == "database":
        from .database import cli

        return cli(root, *args)
    if cmd == "frontend":
        from .frontend import cli

        return cli(root, *args)
    if cmd == "engineering":
        from .engineering import cli_knowledge

        return cli_knowledge(root, *args)
    if cmd == "feature":
        from .features import cli

        return cli(root, *args)
    if cmd == "commands":
        return COMMANDS
    if cmd == "skill":
        return skill(*args)
    if cmd == "integration-check":
        require(
            args[0] in [p.name.split(".")[0] for p in (I / "contracts").glob("*.json")],
            "unknown contract",
        )
        return contract(args[0], load(args[1]))
    if cmd == "agent":
        sub = args[0] if args else "detect"
        if sub == "list":
            return [agent(n) for n in HOSTS]
        if sub == "detect":
            return detect(root)
        if sub == "verify":
            return contract("adapter", load(args[1]))
        if sub == "capabilities":
            return agent(args[1] if len(args) > 1 else detect(root))
        if sub == "configure":
            return load(I / "adapters" / (agent(args[1])["name"] + ".json"))
        raise ValueError("agent list|detect|verify|capabilities|configure")
    if cmd == "config":
        return config(root)
    if cmd == "init":
        return init(root, args[0] if args else "LOCAL")
    if cmd == "onboard" and len(args) < 2:
        return init(root, args[0] if args else "LOCAL", True)
    if cmd == "workspace":
        return workspace_map(root, args[0]) if args else inventory(root)
    if cmd == "progress":
        return progress(root, *args)
    if cmd == "host-hook":
        return native_hook(root, json.load(sys.stdin))
    if cmd == "git":
        if args and args[0] == "trailers":
            return "\n".join(
                "SDLC-" + k + ": " + ident(v)
                for k, v in zip(
                    ("Feature", "Task", "Requirement", "Rule", "Spec", "Run"),
                    args[1:],
                    strict=True,
                )
            )
        return git(root, *args)
    if cmd == "extension":
        return extension(root, *args)
    if cmd in ("handoff", "verify-handoff"):
        require(
            len(args) == (4 if cmd == "handoff" else 5),
            "GOV PROJECT RUN RECEIVER [PACKET]",
        )
        return handoff(root, *args)
    if cmd == "preflight":
        return enforce(root, load(args[0]))
    if cmd == "hook":
        h = load(I / "hooks.json")[args[0]]
        if len(args) == 1:
            return h
        return dict(hook=h, result=enforce(root, load(args[1])))
    if cmd in ("event", "run", "pause", "resume", "checkpoint", "cancel"):
        require(len(args) == 5, "GOV PROJECT REQUEST ADAPTER EVENT")
        if cmd not in ("event", "run"):
            require(
                load(args[4])["op"] == ("pause" if cmd == "checkpoint" else cmd),
                "event mismatch",
            )
        return governed(root, args)
    if cmd == "ask":
        return route(root, " ".join(args))
    if cmd in reg("intents") and cmd not in [
        "status",
        "history",
        "trace",
        "plan",
        "onboard",
        "optimize",
        "init",
        "resume",
        "doctor",
    ]:
        return route(root, " ".join(args) or cmd, cmd)
    if cmd in ("plan", "optimize") and len(args) < 2:
        return route(root, " ".join(args) or cmd, cmd)
    if cmd == "mcp":
        from .mcp import serve

        return serve(root, args)
    if cmd in ["help", "--help"]:
        return """SDLC 44.47.0 • --root DIR before any command
  database catalog|contracts|contract NAME|guide DB-ID|compare ENTITIES MAPS|plan ID|template ID|check ID FILE|report ID FILE REVISION
  security|privacy catalog|guide SEC-ID|controls|contracts|contract NAME|agent-check FILE|profile ID|plan ID|risk ID|applicability ID|inventory ID|assessment ID|cross-check ID|context ID N|template ID|check ID FILE|gate ID PHASE LEDGER ACTOR REVISION|verify ID FILE REVISION|report ID FILE REVISION|history ID|exceptions ID|impact ID
  guide help | memory help | advice help
  conversation help | conversation bindings | conversation report
  ai help | ai status | ai history | ai dashboard
  audit all NEW_DIR | inventory | rules | regression | report [DIR [AR-ID]] | findings [DIR] | acceptance [DIR]
  simulation catalog | run SIM-ID | run-all | failure FI-ID | checkpoint FILE COUNT | resume FILE | recovery-test
  benchmark routing | tokens | context | reuse | compare FIRST_DIR SECOND_DIR
  packs schedule ID|page ID [NEXT BASIS]|catalog|guide PACK|graph FILE|plan ID|template ID|check ID FILE|report ID FILE REVISION
  backend catalog|topics|topic N|guide BE-ID|plan ID|template ID|check ID FILE|report ID FILE REVISION
  frontend vitals FILE | frontend catalog|modern-web-guidance|topics [PREFIX]|topic CODE|guide FE-ID|plan ID|template ID|check ID FILE|report ID FILE REVISION
  engineering map-skill SKILL.md REVIEWED_PACK SOURCE_SHA256 | compare OLD_PACK NEW_PACK
  audit recheck ARCHIVE | audit cost USAGE.json | physical FEATURE DECISION.json SQLITE TABLE.COLUMN
  engineering domains|index|init|inspect PACK|install PACK PIN
  engineering route ID | context ID SKILL [0..4] | read ID RESOURCE | template ID | check ID DECISION
  engineering record ID GOV ACTOR DECISION | bind ID GOV ACTOR PIN APPROVAL | gate ID GOV ACTOR | report ID [GOV ACTOR]
  feature archive|history|init|list|catalog|mechanisms|template|add ID MODULE KIND RISK [SIGNALS...]
  feature plan|show|check|trace|rules ID | feature context ID SKILL | feature impact OLD_REGISTRY
  feature snapshot ID 2|3 | feature gate ID GOV ACTOR [2|3] | feature report ID OBSERVATIONS
  install|update|migrate|rollback|uninstall [--agent HOST] [--mode minimal|standard|full] [--project|--workspace|--global] [--instructions] [--dry-run]
  init|onboard [SCOPE] | config | workspace | git [revision|status|diff|history|tags|branch|worktrees]
  agent list|detect|capabilities HOST|configure HOST|verify MANIFEST
  skill NAME [RELATIVE_DOC] | ask TEXT | commands | doctor | version
  extension list|validate FILE|install FILE|enable ID|disable ID|remove ID
  progress GOV ACTOR SCOPE RUN | host-hook
  hook NAME [PREFLIGHT] | preflight FILE | integration-check NAME FILE
  mcp [GOV ACTOR [--bridge REQUEST ADAPTER]] | handoff GOV PROJECT RUN RECEIVER | verify-handoff GOV PROJECT RUN RECEIVER PACKET
  run|pause|checkpoint|resume|cancel GOV PROJECT REQUEST ADAPTER EVENT
Intent commands only preview. "event" requires adapter 1.1 for dispatch. Existing reporting and core commands:
""" + legacy.HELP
    return legacy.main(cmd, *args, workspace_root=root)


def entry():
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    root = Path.cwd()
    try:
        if args[:1] == ["--root"]:
            root = Path(args[1])
            args = args[2:]
        if "--json" in args:
            args.remove("--json")
            asjson = True
        else:
            asjson = False
        result = dispatch(root, *(args or ["--help"]))
        if result is not None:
            if (
                isinstance(result, dict)
                and "run" in result
                and isinstance(result["run"], dict)
                and "history" in result["run"]
            ):
                mode = config(root)["notifications"]
                r = result["run"]
                if mode != "silent" and (mode != "minimal" or r["status"] != "RUNNING"):
                    print(
                        r["id"],
                        r["status"],
                        (
                            (
                                "node "
                                + str(r["cursor"])
                                + " · tokens left "
                                + str(r["tokens"])
                            )
                            if mode in ("detailed", "debug")
                            else ""
                        ),
                        file=sys.stderr,
                    )
            print(
                result
                if isinstance(result, str) and not asjson
                else json.dumps(result, ensure_ascii=False, indent=2)
            )
            if isinstance(result, dict) and (
                result.get("health") == "ATTENTION"
                or (
                    args
                    and args[0]
                    in (
                        "feature",
                        "engineering",
                        "backend",
                        "frontend",
                        "database",
                        "security",
                        "privacy",
                        "ai",
                        "advice",
                        "guide",
                        "audit",
                        "packs",
                    )
                    and result.get("status") == "BLOCKED"
                )
            ):
                return 2
    except Exception as e:
        print("BLOCKED " + str(e), file=sys.stderr)
        return 2
    return 0
