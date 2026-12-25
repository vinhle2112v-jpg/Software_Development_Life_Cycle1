from .common import *
from core.engine import (
    onboard,
    plan,
    analyze,
    adapter,
    baseline,
    verified,
    Ledger,
    status,
    memory,
    run,
)
import subprocess
from contextlib import closing


def git(root, kind="status"):
    args = {
        "status": ["status", "--porcelain=v1", "--branch", "--untracked-files=normal"],
        "revision": ["rev-parse", "HEAD"],
        "diff": ["diff", "--no-ext-diff", "--name-status", "HEAD", "--"],
        "history": ["log", "-20", "--format=%h %s"],
        "tags": ["tag", "--list"],
        "worktrees": ["worktree", "list", "--porcelain"],
        "branch": ["branch", "--show-current"],
    }
    require(kind in args, "unknown Git query")
    cmd = [
        "git",
        "--no-optional-locks",
        "-C",
        str(root),
        "-c",
        "core.fsmonitor=false",
        *args[kind],
    ]
    out = subprocess.run(cmd, timeout=15, capture_output=True, text=True, encoding="utf-8")
    require(not out.returncode, "Git unavailable or no matching revision")
    return out.stdout.splitlines()[:200]


def inventory(root):
    found = []
    for path in [root] + sorted(
        x
        for x in root.iterdir()
        if not x.is_symlink()
        and x.is_dir()
        and not x.name.startswith(".")
        and x.name
        not in ["node_modules", "target", "vendor", "dist", "build", "__pycache__"]
    ):
        marks = [
            k
            for k in [
                ".git",
                "src",
                "tests",
                "package.json",
                "pyproject.toml",
                "Cargo.toml",
                "pom.xml",
                "go.mod",
                "README.md",
                ".spec",
                "AGENTS.md",
            ]
            if (path / k).exists()
        ]
        if marks:
            item = dict(path=path.relative_to(root).as_posix(), observed=marks)
            if ".git" in marks:
                try:
                    item.update(
                        revision=git(path, "revision")[0],
                        branch=git(path, "branch"),
                        dirty=bool(git(path)[1:]),
                    )
                except (ValueError, OSError):
                    item["revision"] = "UNVERIFIED"
            found.append(item)
    return dict(
        repositories=found,
        authority="OBSERVED",
        traversal="root and immediate children",
    )


def project(root):
    f = inside(root, ".spec/project.json")
    return check("project", load(f)) if f.is_file() else onboard(root, "LOCAL")


def init(root, scope, existing=False):
    path = inside(root, ".spec/project.json")
    if path.exists():
        p = project(root)
        require(p["scope"] == scope, "scope mismatch")
        return p
    p = onboard(root, ident(scope))
    if not existing:
        markers = {".agents", ".claude", ".sdlc", ".spec", ".git"}
        if not any(x.name not in markers for x in root.iterdir()):
            p["kind"] = "new"
    if existing:
        p["observations"] = [
            "OBSERVED " + i["path"][:200] + " " + ",".join(i["observed"])
            for i in inventory(root)["repositories"]
        ]
        p["kind"] = "existing" if (root / ".spec/definition").is_dir() else "legacy"
    p["profile"] = config(root)["profile"]
    save(path, p)
    return p


def route(root, text, intent="auto"):
    p = project(root)
    cfg = config(root)
    q = dict(
        id="PREVIEW",
        text=text,
        intent=intent,
        scope=p["scope"],
        mode="read",
        version="1.0",
        change={},
        tokens=8000,
        cost=0,
        calls=20,
        process=dict(limits=cfg["limits"]),
    )
    w = plan(q, p)
    return dict(
        action="PREVIEW",
        analysis=analyze(q),
        workflow=w,
        budget=opt.split(q, w),
        denied=cfg["denied"],
        hints=cfg["hints"],
    )


READABLE = (".md", ".yaml", ".json", ".ts", ".sql", ".css", ".html")


def skill(name, doc="SKILL.md"):
    require(name in S, "unknown skill")
    p = inside(D.parent / name, doc)
    require(
        p.suffix in READABLE and p.is_file(),
        "document unavailable",
    )
    return p.read_text(encoding="utf-8")


def enforce(root, request):
    cfg = config(root)
    action = request["action"]
    require(
        action in ["read", "draft", "write", "release"] and action not in cfg["denied"],
        "action denied",
    )
    a = request["adapter"]
    adapter(a, request["actor"], action)
    require(a["version"] == "1.1", "adapter 1.1 required")
    name = request["skill"]
    from .guide import guard
    guard(name)
    binding = load(I / "bindings.json")[name]
    caps = set(binding["required"]) | set(request.get("requires", []))
    if action in ["draft", "write"]:
        caps.add("file_write")
    if action == "release":
        caps.add("deployment")
    require(
        caps <= set(a["capabilities"]) and not caps.intersection(cfg["denied"]),
        "missing or denied capabilities",
    )
    for path in request.get("files", []):
        f = inside(root, path)
        require(
            f.relative_to(root).parts[0]
            not in (".git", ".sdlc", ".spec", ".agents", ".claude")
            and path in request["granted_files"],
            "outside assigned scope",
        )
    return dict(
        result="LOCAL_CHECKS_PASSED",
        allowed_files=request.get("files", []),
        remaining_authority="host and phase gates",
    )


def governed(root, args):
    folder, proj, req, host, ev = args
    p, q, a, e = map(load, [proj, req, host, ev])
    cfg = config(root)
    require(
        e["op"] in ["pause", "cancel", "abandon"] or q["mode"] not in cfg["denied"],
        "operation denied",
    )
    if e["op"] in ["create", "dispatch", "resume", "reconcile"]:
        from core.engine import T

        require(
            T.index(p["profile"]) >= T.index(cfg["profile"]),
            "profile below configuration",
        )
        for k, v in cfg["limits"].items():
            require(opt.limits(q)[k] <= v, "apply configuration to request: " + k)
        lock = inside(root, ".spec/framework.lock")
        if lock.exists():
            require(load(lock)["framework"] == V, "version mismatch")
        if inside(root, ".spec/project.json").exists():
            require(
                all(project(root)[k] == p[k] for k in ["id", "scope", "environment"]),
                "workspace identity mismatch",
            )
    l = Ledger(folder, a["identity"], p["scope"])
    with closing(l.db):
        if e["op"] in ["dispatch", "resume", "reconcile"]:
            r = status(l, q["id"])
            n = plan(q, p)["nodes"][r["cursor"]]
            enforce(
                root,
                dict(
                    skill=n["skill"],
                    adapter=a,
                    actor=l.a,
                    action=n["action"],
                    files=e.get("files", []),
                    granted_files=l.role.get("files", []),
                    requires=e.get("requires", []),
                ),
            )
        l.feature_root = root
        return run(l, p, q, a, e)


def handoff(root, folder, proj, rid, receiver, packet=None):
    p = check("project", load(proj))
    a = contract("adapter", load(receiver))
    adapter(a, a["identity"], "read")
    l = Ledger(folder, a["identity"], p["scope"])
    with closing(l.db):
        l.read()
        l.rights("sdlc", "read")
        r = status(l, rid)
        require(
            r["status"] in ["PAUSED", "PLANNED", "WAITING_INPUT", "BLOCKED"],
            "not a safe handoff point",
        )
        from core.reporting import source

        info = source(l, rid)
        require(
            info["source"] == p["revision"]
            and p["revision"] != "UNVERIFIED"
            and info["policy"] == digest(l.p)
            and info["baselines"] == p["baselines"]
            and info["project"] == p["id"]
            and info["environment"] == p["environment"],
            "project drift",
        )
        for k, v in p["baselines"].items():
            baseline(l, v, int(k))
        for k, v in r["refs"].items():
            if k.startswith("input."):
                require(l.live(v), "input drift")
            if k.startswith("phase"):
                baseline(l, v, int(k[5:]))
            if re.fullmatch("N[0-9]+", k):
                verified(l, v)
        node = info["nodes"][r["cursor"]]
        l.rights(node["skill"], node["action"])
        enforce(
            root, dict(action=node["action"], adapter=a, actor=l.a, skill=node["skill"])
        )
        if (root / ".git").exists():
            require(
                git(root, "revision") == [p["revision"]]
                and not git(root, "diff")
                and not git(root)[1:],
                "workspace drift",
            )
        body = dict(
            version="1.0",
            framework=V,
            project=p["id"],
            scope=p["scope"],
            environment=p["environment"],
            revision=p["revision"],
            source=r["actor"],
            target=a["identity"],
            run=rid,
            status=r["status"],
            cursor=r["cursor"],
            remaining={k: r[k] for k in ["tokens", "calls", "cost"]},
            refs={
                k: v
                for k, v in r["refs"].items()
                if re.match("^(phase|input[.]|N[0-9]|checkpoint)", k)
            },
            baseline_digest=digest(p["baselines"]),
            policy_digest=digest(l.p),
            run_digest=digest([r, a]),
            next_action=node["skill"],
        )
        body["digest"] = digest(body)
        contract("handoff", body)
        if packet:
            require(load(packet) == body, "stale or altered handoff")
            return dict(
                result="VERIFIED_FOR_REPLANNING",
                next=body["next_action"],
                remaining=body["remaining"],
                authority_transferred=False,
            )
        return body


def native_hook(root, payload):
    """Optional Claude Code PreToolUse callback for file tools only."""
    require(payload.get("hook_event_name") == "PreToolUse", "unexpected event")
    name = payload.get("tool_name")
    if name not in ["Write", "Edit", "MultiEdit", "NotebookEdit"]:
        return {}
    info = payload.get("tool_input", {})
    filename = info.get("file_path") or info.get("notebook_path")
    try:
        require(filename, "missing path")
        path = Path(filename)
        if path.is_absolute():
            path = path.relative_to(root)
        full = inside(root, path)
        require(
            full.relative_to(root).parts[0]
            not in [".sdlc", ".spec", ".git", ".agents", ".claude"],
            "protected control data",
        )
        require(
            not {"write", "file_write"}.intersection(config(root)["denied"]),
            "write denied",
        )
    except (ValueError, TypeError, OSError) as exc:
        return dict(
            hookSpecificOutput=dict(
                hookEventName="PreToolUse",
                permissionDecision="deny",
                permissionDecisionReason=str(exc)[:160],
            )
        )
    return {}


def workspace_map(root, file):
    data = load(file)
    require(isinstance(data, dict) and data, "repository map required")
    out = {}
    for k, v in data.items():
        ident(k)
        repo = inside(root, v)
        require(repo.is_dir(), "missing repository")
        out[k] = dict(
            path=repo.relative_to(root).as_posix(),
            inventory=inventory(repo),
            revision=(
                git(repo, "revision")[0] if (repo / ".git").exists() else "UNVERIFIED"
            ),
        )
    return out


def progress(root, folder, actor, scope, rid):
    l = Ledger(folder, actor, scope)
    with closing(l.db):
        l.rights("sdlc", "read")
        r = status(l, rid)
        from core.reporting import source

        src = source(l, rid)
        return dict(
            run=rid,
            scope=scope,
            state=r["status"],
            completed=r["cursor"],
            total=len(src["nodes"]),
            remaining={k: r[k] for k in ["tokens", "cost", "calls"]},
            steps=[
                dict(
                    node=n["id"],
                    skill=n["skill"],
                    state=(
                        "COMPLETED"
                        if i < r["cursor"]
                        else r["status"] if i == r["cursor"] else "WAITING"
                    ),
                )
                for i, n in enumerate(src["nodes"])
            ],
        )
