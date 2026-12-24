"""Managed files and a local undo journal. No automatic code downloads."""

import base64, contextlib
from .common import *


def wrapper(name):
    title = S[name]["trigger"].splitlines()[0][:250]
    if name == "sdlc":
        title = "Dùng cho ý tưởng sản phẩm phần mềm, thay đổi, sửa lỗi, kiểm thử, triển khai và tiếp tục dự án. Điều phối theo đặc tả."
    return (
        "---\nname: "
        + name
        + "\ndescription: "
        + json.dumps(title, ensure_ascii=False)
        + "\n---\n\n# SDLC "
        + V
        + "\n\nDùng CLI đã cài, chạy `sdlc version` và `sdlc skill "
        + name
        + "` để đọc chỉ dẫn, `sdlc skill "
        + name
        + " contract.yaml` cho hợp đồng. Chỉ mở tài liệu cần thiết bằng sdlc skill ID PATH. Kiểm tra phạm vi, phiên bản, quyền và ngân sách trước khi thực hiện. Chưa có CLI hoặc sai phiên bản thì chỉ tư vấn và nêu giới hạn. Không tự phê duyệt. Tra cứu sdlc conversation context FEATURE và chỉ ghi lại nội dung được phép.\n"
    ).encode()


def describe(root):
    old = state(root)
    if not old:
        return dict(installed=False)
    issues = []
    for name, h in old["files"].items():
        p = inside(root, name)
        if not p.is_file() or sha(p.read_bytes()) != h:
            issues.append(name)
    return dict(
        installed=True,
        manifest={k: v for k, v in old.items() if k != "files"},
        file_count=len(old["files"]),
        drift=issues,
        compatible=old["framework"] == V,
    )


def prepare(root, op, options):
    old = state(root)
    if op == "update":
        require(old, "no installation")
    if old and op in ("update", "install"):
        require(
            tuple(map(int, old["framework"].split(".")))
            <= tuple(map(int, V.split("."))),
            "use explicit rollback for downgrade",
        )
    if op == "uninstall" and not old:
        return {}, None
    host = options.agent or (old or {}).get("agent", "auto")
    if host == "auto":
        host = detect(root)
    require(host in HOSTS, "unsupported host")
    location = options.location or (old or {}).get("location", "project")
    settings = config(root)
    mode = options.mode or (old or {}).get("mode", settings["mode"])
    instructions = (
        options.instructions
        if options.instructions is not None
        else (old or {}).get("instructions", False)
    )
    require(
        not (location == "global" and instructions),
        "global install only manages skill files",
    )
    changes = {}
    owned = {}
    paths = (old or {}).get("files", {})
    for n, h in paths.items():
        f = inside(root, n)
        where, doc, _ = HOSTS[old["agent"]]
        require(
            n == doc
            or n == ".spec/framework.lock"
            or n in {where + "/" + skill + "/SKILL.md" for skill in S},
            "unmanaged path in registry",
        )
        require(
            f.is_file() and sha(f.read_bytes()) == h, "local edit or missing file: " + n
        )
        data = None
        if n == doc:
            raw = f.read_bytes()
            require(
                raw.endswith(block(old["framework"])), "unrecognized instruction block"
            )
            data = raw[: -len(block(old["framework"]))] or None
        changes[n] = data
    if op == "uninstall":
        return changes, None
    directory, doc, _ = HOSTS[host]
    names = (
        list(S) if mode == "full" else ["sdlc"] + (ROOT if mode == "standard" else [])
    )
    if op == "migrate":
        require(not old, "migration expects unmanaged 10.3 layout")
        legacy = load(I / "legacy.json")
        for name, h in legacy.items():
            n = str(Path(directory).parent / Path(name)).replace(os.sep, "/")
            f = inside(root, n)
            if f.exists():
                require(
                    f.is_file() and sha(f.read_bytes()) == h,
                    "legacy customization: " + n,
                )
                changes[n] = None
        require(any("/skills/" in n for n in changes), "no recognized v10.3 files")
    for n in names:
        path = directory + "/" + n + "/SKILL.md"
        require(
            path in changes or not inside(root, path).exists(),
            "unmanaged skill: " + path,
        )
        changes[path] = wrapper(n)
        owned[path] = sha(changes[path])
    if instructions:
        require(doc, "host has no instruction target")
        path = inside(root, doc)
        base = changes.get(doc, path.read_bytes() if path.exists() else None) or b""
        require(b"<!-- SDLC:" not in base, "existing unmanaged markers")
        changes[doc] = base + block(V)
        owned[doc] = sha(changes[doc])
    if location != "global":
        name = ".spec/framework.lock"
        require(name in paths or not inside(root, name).exists(), "unmanaged lockfile")
        changes[name] = encoded(
            dict(
                framework=V,
                agent=host,
                skill="2.0",
                adapter="1.1",
                schema="1.0",
                mode=mode,
                manifest=digest(load(BASE / "manifest.json")),
            )
        )
        owned[name] = sha(changes[name])
    return changes, contract(
        "installation",
        dict(
            version="1.0",
            framework=V,
            agent=host,
            mode=mode,
            location=location,
            files=owned,
            instructions=instructions,
        ),
    )


def block(v):
    return (
        "\n<!-- SDLC:BEGIN -->\nSDLC "
        + v
        + " · Dùng sdlc skill sdlc cho yêu cầu phát triển phần mềm. Kiểm tra thẩm quyền trước thao tác.\n<!-- SDLC:END -->\n"
    ).encode()


def readfile(root, name):
    f = inside(root, name)
    return f.read_bytes() if f.exists() else None


def restore(root, files):
    for n, data in files.items():
        path = inside(root, n)
        if data is None:
            path.unlink(missing_ok=True)
        else:
            write(path, data)


def encode(files):
    return {
        n: base64.b64encode(v).decode() if v != None else None for n, v in files.items()
    }


def decode(files):
    return {
        n: base64.b64decode(v, validate=True) if v != None else None
        for n, v in files.items()
    }


def manage(root, op, options):
    journal = inside(root, ".sdlc/undo.json")
    registry = ".sdlc/installation.json"
    if op == "rollback":
        item = load(journal)
        require(set(item["before"]) == set(item["after"]), "invalid journal")
        allowed = {registry, ".spec/framework.lock"}
        for directory, doc, _ in HOSTS.values():
            if doc:
                allowed.add(doc)
            allowed.update(directory + "/" + n + "/SKILL.md" for n in S)
            allowed.update(
                (Path(directory).parent / k).as_posix() for k in load(I / "legacy.json")
            )
        require(set(item["after"]) <= allowed, "unsafe journal")
        changes = decode(item["before"])
        for n, v in decode(item["after"]).items():
            cur = readfile(root, n)
            require(cur in (v, changes[n]), "modified after installation: " + n)
    else:
        changes, manifest = prepare(root, op, options)
        changes[registry] = encoded(manifest) if manifest else None
    changes = {n: v for n, v in changes.items() if v != readfile(root, n)}
    old = {n: readfile(root, n) for n in changes}
    summary = dict(
        operation=op,
        version=V,
        root=str(root),
        dry_run=options.dry_run,
        write=[n for n, v in changes.items() if v != None],
        remove=[n for n, v in changes.items() if v == None],
    )
    if options.dry_run or not changes:
        return summary
    lock = inside(root, ".sdlc/install.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open("x") as f:
        f.write(str(os.getpid()))
    try:
        require(all(readfile(root, n) == v for n, v in old.items()), "concurrent edits")
        save(journal, dict(before=encode(old), after=encode(changes)))
        try:
            restore(root, changes)
        except Exception:
            restore(root, old)
            raise
    finally:
        lock.unlink(missing_ok=True)
    summary["verification"] = describe(root)
    return summary
