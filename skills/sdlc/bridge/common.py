import json, sys, os, re, tempfile, shutil, hashlib, sqlite3, time
from pathlib import Path
from core.engine import (
    load,
    require,
    validate,
    encoded,
    digest,
    sha,
    check,
    reg,
    D,
    S,
    ROOT,
    opt,
)

BASE = D.parents[1]
I = BASE / "integration"
V = "44.47.0"
HOSTS = load(I / "hosts.json")
COMMANDS = load(I / "commands.json")


def contract(name, x):
    validate(load(I / "contracts" / (name + ".schema.json")), x)
    return x


def inside(root, name):
    root = Path(root).resolve()
    rel = Path(name)
    require(
        not rel.is_absolute() and not rel.drive and ".." not in rel.parts and rel.parts,
        "invalid relative path",
    )
    path = root
    for part in rel.parts:
        path /= part
        require(
            not path.is_symlink() and path.resolve().is_relative_to(root),
            "linked path refused",
        )
    return path


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if path.is_file():
            os.chmod(f.name, path.stat().st_mode & 0o777)
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def save(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2).encode() + b"\n")


def ident(s):
    require(re.fullmatch("[a-zA-Z][a-zA-Z0-9_.-]{0,60}", s), "bad identifier")
    return s


def agent(name):
    require(name in HOSTS, "unknown host")
    cmd = HOSTS[name][2]
    return contract(
        "capability",
        dict(
            version="1.0",
            name=name,
            command=bool(cmd and shutil.which(cmd)),
            available=["file_read"] + (["git"] if shutil.which("git") else []),
            unknown=[
                "host_write",
                "shell",
                "web_search",
                "native_hooks",
                "live_token_usage",
                "deployment",
                "identity",
            ],
        ),
    )


def detect(root):
    local = [
        name
        for name, (where, _, _) in HOSTS.items()
        if name != "generic" and (root / where).is_dir()
    ]
    names = local or [k for k in HOSTS if agent(k)["command"]]
    return names[0] if len(names) == 1 else "generic"


def state(root):
    path = inside(root, ".sdlc/installation.json")
    if not path.exists():
        return None
    return contract("installation", load(path))


def examples(n):
    return load(I / "examples" / (n + ".json"))


def config(root):
    settings = examples("configuration")
    protected = {}
    for name in (
        "organization",
        "user",
        "workspace",
        "project",
        "feature",
        "execution",
    ):
        path = inside(root, ".sdlc/config/" + name + ".json")
        if path.is_file():
            layer = load(path)
            require(set(layer) <= settings.keys(), "unknown configuration")
            denied = set(settings["denied"]) | set(layer.get("denied", []))
            lim = dict(settings["limits"])
            for k, v in layer.get("limits", {}).items():
                require(
                    k in opt.CONFIG["limits"] and type(v) == int and v >= 0,
                    "unknown limit",
                )
                lim[k] = min(v, lim.get(k, opt.CONFIG["limits"][k]))
            from core.engine import T

            if "profile" in layer and name != "organization" and "profile" in protected:
                require(
                    T.index(layer["profile"]) >= T.index(protected["profile"]),
                    "organization profile",
                )
            if name == "organization":
                protected.update(layer)
            settings.update(layer, denied=sorted(denied), limits=lim)
            contract("configuration", settings)
    settings["hints"] = []
    for item in extensions(root).values():
        if item["enabled"]:
            settings["denied"] = sorted(
                set(settings["denied"]) | set(item["pack"]["denied"])
            )
            settings["hints"] += item["pack"]["hints"]
    return settings


def extcheck(x):
    contract("extension", x)
    ident(x["id"])
    require(x["framework_major"] == 11, "incompatible pack")
    return x


def extensions(root):
    path = inside(root, ".sdlc/extensions.json")
    packs = load(path) if path.is_file() else {}
    for k, v in packs.items():
        require(
            extcheck(v["pack"])["id"] == k and type(v["enabled"]) == bool,
            "extension drift",
        )
    return packs


def extension(root, op, name=None):
    data = extensions(root)
    if op == "list":
        return data
    if op in ("validate", "install"):
        x = extcheck(load(name))
        if op == "validate":
            return x
        require(x["id"] not in data, "duplicate pack")
        data[x["id"]] = dict(enabled=False, pack=x)
    elif op == "remove":
        require(not data[name]["enabled"], "disable first")
        del data[name]
    else:
        require(op in ["enable", "disable"], "unknown extension command")
        if op == "enable":
            require(
                set(data[name]["pack"]["requires"])
                <= set(agent("generic")["available"]),
                "missing capability",
            )
        data[name]["enabled"] = op == "enable"
    save(inside(root, ".sdlc/extensions.json"), data)
    return data
