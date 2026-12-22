"""Local JSON-RPC stdio. Only the launching host selects scope and identity."""

from .project import *
from core.reporting import latest, TYPES

tools = load(I / "tools.json")
params = {
    "get_skill": ["skill"],
    "get_workflow": ["text"],
    "get_status": ["run"],
    "get_budget": ["run"],
    "get_report": ["report"],
    "get_rules": ["report"],
    "get_compliance": ["report"],
    "get_history": ["report"],
    "get_trace": ["id"],
}
bound = {
    "register_artifact": "artifact",
    "record_evidence": "evidence",
    "record_change": "change",
    "create_checkpoint": "pause",
    "submit_feedback": "audit",
    "request_approval": "audit",
    "check_permission": "preflight",
}
params.update({k: ["payload"] for k in bound})


def bound_call(root, l, k, data):
    require(hasattr(l, "channel"), "governed MCP tools disabled")
    ctx = l.channel
    require(load(l.root / "policy.json") == l.p, "reconnect after policy change")
    require(
        load(ctx["adapter"]) == ctx["manifest"]
        and load(ctx["request"]) == ctx["req"]
        and project(root) == ctx["project"],
        "bridge drift",
    )
    r = status(l, ctx["req"]["id"])
    require(r["status"] == "RUNNING", "active dispatch required")
    node = plan(ctx["req"], ctx["project"])["nodes"][r["cursor"]]
    hook = dict(
        adapter=ctx["manifest"],
        skill=node["skill"],
        actor=l.a,
        action=node["action"],
        files=data.get("files", []),
        granted_files=l.role.get("files", []),
        requires=data.get("requires", []),
    )
    from .features import protect

    protect(root, l, ctx["project"], ctx["req"], node)
    checked = enforce(root, hook)
    l.rights(node["skill"], node["action"])
    if k == "check_permission":
        return checked
    if k == "create_checkpoint":
        return run(
            l,
            ctx["project"],
            ctx["req"],
            ctx["manifest"],
            dict(op="pause", seq=len(r["history"]), external=data["external"]),
        )
    if k in ["submit_feedback", "request_approval"]:
        data = dict(
            id=data["id"],
            action=k,
            outcome="PENDING_HUMAN_REVIEW",
            source=data["source"],
        )
    elif k == "register_artifact":
        require(data["skill"] == node["skill"], "wrong producer")
    elif k == "record_change":
        require(node["action"] != "read", "read-only dispatch")
    require("op" not in data, "fixed operation only")
    event = dict(data, op=bound[k])
    with l.db:
        l.db.execute("BEGIN IMMEDIATE")
        require(status(l, r["id"]) == r, "dispatch changed")
        return l.append_in_transaction(event)


def call(root, ledger, name, args):
    require(name.startswith("sdlc_") and name[5:] in tools, "unknown tool")
    k = name[5:]
    require(
        set(args) == set(params.get(k, []))
        and all(type(v) == str and 0 < len(v) <= 512 for v in args.values()),
        "invalid arguments",
    )
    if k in bound:
        require(
            ledger and len(args["payload"]) <= 512,
            "bound ledger and compact JSON payload required",
        )
        return bound_call(root, ledger, k, json.loads(args["payload"]))
    if k == "get_commands":
        return COMMANDS
    if k == "get_skill":
        return skill(args["skill"])
    if k == "get_workflow":
        return route(root, args["text"])
    if k == "get_project":
        return project(root)
    if k == "get_baseline":
        return project(root)["baselines"]
    if k == "get_context":
        return dict(
            profile=project(root)["profile"],
            scope=project(root)["scope"],
            revision=project(root)["revision"],
        )
    require(ledger, "no authorized ledger")
    l = ledger
    require(l.p == load(l.root / "policy.json"), "changed policy, reconnect")
    l.rights("sdlc", "read")
    l.read()
    if k == "get_decisions":
        return l.find("decision")[-20:]
    if k == "get_knowledge":
        return memory(l, 10)
    if k == "get_trace":
        return l.query("trace", args["id"])
    if k == "get_status":
        return status(l, args["run"])
    if k == "get_budget":
        return {f: status(l, args["run"])[f] for f in ["calls", "tokens", "cost"]}
    r = latest(l, args["report"])
    require(r, "report missing")
    if k == "get_history":
        return [
            latest(l, args["report"], i)["digest"] for i in range(1, r["revision"] + 1)
        ]
    if k in ["get_rules", "get_compliance"]:
        return r["matrix"]
    return r


def rpc(root, ledger, x):
    if "id" not in x:
        return
    res = dict(jsonrpc="2.0", id=x["id"])
    method = x.get("method")
    if method == "initialize":
        version = x.get("params", {}).get("protocolVersion")
        data = dict(
            protocolVersion=(
                version
                if version in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
                else "2025-06-18"
            ),
            capabilities={"tools": {"listChanged": False}},
            serverInfo=dict(name="sdlc-local", version=V),
        )
    elif method == "ping":
        data = {}
    elif method == "tools/list":
        data = dict(
            tools=[
                dict(
                    name=v["name"],
                    description=v["description"],
                    inputSchema=dict(
                        type="object",
                        properties={
                            arg: dict(type="string") for arg in params.get(k, [])
                        },
                        required=params.get(k, []),
                        additionalProperties=False,
                    ),
                    annotations={"readOnlyHint": k not in bound},
                )
                for k, v in tools.items()
                if (k in bound and hasattr(ledger, "channel"))
                or (ledger and k not in bound)
                or k
                in [
                    "get_commands",
                    "get_skill",
                    "get_context",
                    "get_project",
                    "get_workflow",
                    "get_baseline",
                ]
            ]
        )
    elif method == "tools/call":
        try:
            p = x["params"]
            v = call(root, ledger, p["name"], p.get("arguments", {}))
            text = v if type(v) == str else json.dumps(v, ensure_ascii=False)
            require(len(text.encode()) <= 65536, "use local CLI for large output")
            data = dict(content=[dict(type="text", text=text)], isError=False)
        except Exception as exc:
            data = dict(
                content=[dict(type="text", text="BLOCKED: " + str(exc)[:200])],
                isError=True,
            )
    else:
        return dict(res, error=dict(code=-32601, message="Method not found"))
    return dict(res, result=data)


def serve(root, args):
    l = None
    if args:
        require(
            len(args) == 2 or len(args) == 5 and args[2] == "--bridge",
            "MCP expects GOV ACTOR [--bridge REQUEST ADAPTER]",
        )
        p = project(root)
        require((Path(args[0]) / "ledger.sqlite").is_file(), "missing ledger")
        l = Ledger(args[0], args[1], p["scope"])
        l.rights("sdlc", "read")
        require(
            l.db.execute(
                "SELECT project,environment FROM core_scopes WHERE scope=?", (l.s,)
            ).fetchone()
            == (p["id"], p["environment"]),
            "workspace mismatch",
        )
        if len(args) == 2:
            l.db.execute("PRAGMA query_only=ON")
        else:
            manifest = contract("adapter", load(args[4]))
            adapter(manifest, l.a, "read")
            require(
                not l.role.get("human")
                and "mcp_bridge" in l.role.get("capabilities", [])
                and "mcp_bridge" in manifest["capabilities"],
                "bridge not authorized",
            )
            q = check("request", load(args[3]))
            require(
                q["scope"] == l.s and status(l, q["id"])["actor"] == l.a,
                "actor mismatch",
            )
            from core.engine import opt

            require(
                status(l, q["id"])["stamp"]
                == digest([p, q, manifest, l.p, plan(q, p), opt.CONFIG, V]),
                "unbound run",
            )
            l.channel = dict(
                project=p, request=args[3], adapter=args[4], manifest=manifest, req=q
            )
    try:
        for line in sys.stdin:
            try:
                x = json.loads(line)
                require(
                    type(x) == dict and x.get("jsonrpc") == "2.0", "invalid message"
                )
                response = rpc(root, l, x)
            except Exception:
                response = dict(
                    jsonrpc="2.0",
                    id=None,
                    error=dict(code=-32700, message="Invalid request"),
                )
            if response:
                print(json.dumps(response, ensure_ascii=False), flush=True)
    finally:
        if l:
            l.db.close()
