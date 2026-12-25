"""Local audit for a trusted, extracted SDLC release. All fixtures use temporary roots."""

from pathlib import Path
import sys, os, json, hashlib, time, subprocess, platform, re, tempfile, collections, zipfile
from copy import deepcopy

A = Path(__file__).resolve().parent
PKG = A.parent
SIM = PKG / "simulation"


def read(p):
    return json.loads(p.read_bytes())


def h(b):
    return hashlib.sha256(b).hexdigest()


def stamp(v):
    return h(json.dumps(v, sort_keys=True, ensure_ascii=False).encode())


def verify(ok, msg):
    if not ok:
        raise ValueError(msg)


def activate(target):
    global BASE, F, E, P, U, cli
    BASE = Path(target).resolve()
    sys.path.insert(0, str(BASE / "skills/sdlc"))
    from bridge import features as F, engineering as E, packs as P
    from core import engine as U
    from bridge.cli import dispatch as cli

    verify(F.BASE.resolve() == BASE, "target conflict")


def project_list():
    return {p.stem: read(p) for p in sorted((SIM / "projects").glob("SIM-*.json"))}


def blocked(call):
    try:
        call()
    except (ValueError, KeyError, FileNotFoundError):
        return True
    return False


def simulate(case, token_inputs=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sid = case["id"]
        out = []

        def test(kind, expected, actual):
            out.append(
                dict(
                    id=sid + "-" + str(len(out) + 1).zfill(2),
                    check=kind,
                    expected=expected,
                    actual=actual,
                    status="PASS" if stamp(expected) == stamp(actual) else "FAIL",
                )
            )

        data = read(BASE / "examples/feature/registry.json")
        f = F.new("DEMO", "APP", "generic", case["risk"], case["signals"])
        data.update(project="P" + sid, scope=sid, features={"DEMO": f})
        F.save(root / F.REG, data)
        plan, profile, _ = E.route(root, "DEMO")
        pack = plan["packs"]
        selected = set(pack["active"])
        resources = set(plan["resources"])
        for label, expected, values in [
            ("required", True, selected),
            ("excluded", False, selected),
            ("controls", True, resources),
            ("avoid", False, resources),
        ]:
            for k in case[label]:
                test(label + "/" + k, expected, k in values)
        test("repeat basis", plan["basis"], E.route(root, "DEMO")[0]["basis"])
        test(
            "incomplete feature cannot seal",
            True,
            bool(F.checkset(F.compute(data), "DEMO", 3)[0]),
        )
        test(
            "unknown signal refused",
            True,
            blocked(lambda: F.new("DEMO", "APP", "generic", "low", ["absent-signal"])),
        )
        test(
            "cyclic dependency refused",
            True,
            blocked(
                lambda: F.compute(
                    dict(data, features={"DEMO": dict(f, depends=["DEMO"])})
                )
            ),
        )
        test(
            "out of range context",
            True,
            blocked(lambda: E.disclose(root, "DEMO", "sdlc", 5)),
        )
        waves = pack["waves"]
        seen = set()
        valid = True
        for wave in waves:
            for k in wave:
                valid &= set(P.CAT[k]["depends"]) <= seen
            seen.update(wave)
        test("prerequisites", True, valid and selected == seen)
        test(
            "default advisory",
            False,
            any(
                plan[k]["required"]
                for k in ("security", "frontend", "backend", "database", "packs")
            ),
        )
        pages = []
        ids = []
        cursor = 0
        while True:
            page = P.page(plan, profile["budget"], cursor)
            pages.append(page["estimatedTokens"])
            ids.extend(page["items"])
            if token_inputs is not None:
                token_inputs.append(
                    dict(
                        project=sid,
                        page=len(pages),
                        estimated=pages[-1],
                        text=F.encoded(page["items"]).decode(),
                    )
                )
            cursor = page["next"]
            if cursor is None:
                break
            verify(cursor == len(ids) and len(pages) < 200, "pagination loop")
        test("page coverage", sorted(pack["selected"]), sorted(ids))
        test("estimate within cap", True, max(pages) <= profile["budget"])
        test("invalid cursor", True, blocked(lambda: P.page(plan, 4000, -1)))
        test("tiny page rejected", True, blocked(lambda: P.page(plan, 1, 0)))
        test(
            "old basis cursor rejected",
            True,
            blocked(lambda: cli(root, "packs", "page", "DEMO", 1, "stale")),
        )
        test(
            "unknown pack refused",
            True,
            blocked(lambda: P.select(set(), {}, dict(specialties=["invalid"]))),
        )
        F.save(root / E.PROFILE, dict(profile, packs_review=True))
        records = {"REQ-" + sid: dict(kind="requirement", body=case["brief"])}
        for k in pack["selected"]:
            for kind in ("task", "test"):
                records[kind.upper() + "-" + k] = dict(
                    kind=kind, body=kind + " " + P.CARDS[k]["title"]
                )
        F.save(
            root / ".spec/trace/DEMO.json",
            dict(
                project=data["project"],
                scope=sid,
                feature="DEMO",
                version=f["version"],
                records=records,
            ),
        )
        pinned = E.route(root, "DEMO")[0]
        test("review active", True, pinned["packs"]["required"])
        test("profile changes basis", True, pinned["basis"] != plan["basis"])
        rows = P.rows(pinned)
        test(
            "incomplete proposal refused", True, blocked(lambda: P.check(pinned, rows))
        )
        for k, r in rows.items():
            r.update(
                reason=case["brief"],
                owner="lab",
                task="TASK-" + k,
                test="TEST-" + k,
                requirement="REQ-" + sid,
                limit=int(P.CARDS[k]["mode"] == "min"),
            )
        test(
            "complete proposal still needs approval",
            "REVIEW_REQUIRED",
            P.check(pinned, rows)["status"],
        )
        x = deepcopy(rows)
        x["architecture-09"]["limit"] = 1
        test("fixed gate cannot relax", True, blocked(lambda: P.check(pinned, x)))
        x.pop("architecture-09")
        test("missing topic rejected", True, blocked(lambda: P.check(pinned, x)))
        F.save(
            root / E.PROFILE,
            dict(profile, packs_review=True, disabled=["architecture-09"]),
        )
        test("disabled mandatory topic", "BLOCKED", E.route(root, "DEMO")[0]["status"])
        F.save(root / E.PROFILE, profile)
        f["groups"]["identity"]["name"] = case["change"]
        F.save(root / F.REG, data)
        test(
            "change invalidates basis",
            True,
            E.route(root, "DEMO")[0]["basis"] != plan["basis"],
        )
        F.save(root / E.PROFILE, dict(profile, security_review=True))
        test(
            "missing mandatory security profile",
            "BLOCKED",
            E.route(root, "DEMO")[0]["status"],
        )
        test(
            "execution with no approval", True, blocked(lambda: E.assess(root, "DEMO"))
        )
        test(
            "same order",
            "MATCHED",
            P.graph(
                dict(
                    allowed={"core": [], "ui": ["core"]},
                    actual={"core": [], "ui": ["core"]},
                )
            )["status"],
        )
        test(
            "architecture cycle",
            "BLOCKED",
            P.graph(
                dict(
                    allowed={"core": [], "ui": ["core"]},
                    actual={"core": ["ui"], "ui": ["core"]},
                )
            )["status"],
        )
        return dict(
            id=sid,
            name=case["name"],
            checks=out,
            counts={
                k: len(plan[k]["selected"])
                for k in ["frontend", "backend", "database", "security", "packs"]
            },
            resources=len(resources),
            active=sorted(selected),
            pages=pages,
            unscored=sorted(selected - set(case["required"] + case["excluded"])),
            basis=plan["basis"],
        )


def inventory():
    import yaml
    from jsonschema import Draft202012Validator

    registry = yaml.safe_load((BASE / "registry.yaml").read_bytes())
    modules = read(BASE / "shared/governance-contract/catalog.json")
    bindings = read(BASE / "shared/governance-contract/bindings.json")
    files = [
        p
        for p in BASE.rglob("*")
        if p.is_file()
        and not {".git", "__pycache__", ".venv", ".pytest_cache"}.intersection(
            p.relative_to(BASE).parts
        )
    ]
    tree = {p.relative_to(BASE).as_posix(): h(p.read_bytes()) for p in sorted(files)}
    bad = []
    links = 0
    schemas = 0
    wheel = 0
    for path in files:
        if path.suffix == ".md":
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                links += 1
                if not (path.parent / link).is_file():
                    bad.append(str(path.relative_to(BASE)) + " " + link)
        if path.suffix == ".json":
            parsed = read(path)
            if path.name.endswith(".schema.json"):
                schemas += 1
                try:
                    Draft202012Validator.check_schema(parsed)
                except Exception:
                    bad.append("schema " + path.name)
        if path.suffix == ".whl":
            with zipfile.ZipFile(path) as z:
                if z.testzip():
                    bad.append("wheel CRC")
                for key in z.namelist():
                    if (
                        key.startswith("sdlc_framework/")
                        and key != "sdlc_framework/__init__.py"
                    ):
                        wheel += 1
                        if tree.get(key.split("/", 1)[1]) != h(z.read(key)):
                            bad.append(key)
    info = {}
    phases = collections.Counter()
    edges = 0
    for k, item in registry.items():
        d = (BASE / item["path"]).parent
        doc = yaml.safe_load((d / "contract.yaml").read_bytes())
        route = (
            U.plan(dict(U.example("request"), intent=k), U.example("project"))["nodes"][
                0
            ]["skill"]
            if k != "sdlc"
            else "sdlc"
        )
        checks = dict(
            identity=k == doc["id"] == d.name,
            version=doc["version"] == F.V,
            contract=doc["contract_version"] == "2.0",
            route=route == k,
            outputs=item["outputs"] == doc["outputs"] == F.S[k]["outputs"],
            modes=doc["calls"].keys() == doc["reference_modes"].keys(),
            references=set(doc["calls"]) <= registry.keys() and k not in doc["calls"],
            governance=bindings[k] == doc["governance"]
            and set(bindings[k]["required"] + bindings[k]["conditional"])
            == modules.keys(),
            engineering=doc["engineering"] == E.LINK[k],
            features=doc["feature"] == F.BIND[k],
            phase=item["phase"] == F.S[k]["phase"],
            recovery=bool(doc["recovery"]),
            approval=bool(doc["approval"]),
        )
        phases[item["phase"]] += 1
        edges += len(doc["calls"])
        info[k] = dict(
            phase=item["phase"],
            dispatch="orchestrator" if k == "sdlc" else route,
            checks=checks,
        )
        bad.extend(k + " " + n for n, v in checks.items() if not v)
    resources = {}
    groups = collections.defaultdict(list)
    for k, v in E.INDEX.items():
        r = E.get_record(k, {})
        file = BASE / "engineering/resources" / (k + ".json")
        if v["file_sha256"] != h(file.read_bytes()):
            bad.append(k)
        resources[k] = dict(
            domain=r["domain"],
            origin=r["source"],
            expires=r["expires"],
            depends=r["depends"],
            references=len(r["references"]),
            bodyBytes=len(F.encoded(r["practice"])),
        )
        groups[stamp(r["practice"])].append(k)
        if set(r["depends"]) - E.INDEX.keys():
            bad.append("dependency " + k)
    return dict(
        version=F.V,
        digest=stamp(tree),
        files=len(tree),
        tree=tree,
        skills=len(info),
        skillDetails=info,
        phaseCounts={str(i): v for i, v in phases.items()},
        modules=len(modules),
        edges=edges,
        links=links,
        schemas=schemas,
        wheelFiles=wheel,
        resources=len(resources),
        knowledge=resources,
        identicalPractice=[v for v in groups.values() if len(v) > 1],
        issues=bad,
    )


def probes():
    import runpy

    rows = []

    def check(k, title, expect, actual, location):
        rows.append(
            dict(
                id=k,
                title=title,
                expected=expect,
                actual=actual,
                status="PASS" if actual == expect else "FAIL",
                location=location,
            )
        )

    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        _, d = runpy.run_path(str(BASE / "examples/security/demo.py"))["prepare"](root)
        plan = E.route(root, "LOGIN")[0]
        x = deepcopy(d)
        for r in x["security"]["groups"].values():
            r.update(test="MISSING-TEST", task="MISSING-TASK")
        check(
            "T1",
            "Kiểm tra tồn tại ID task/test khi duyệt hồ sơ kỹ thuật",
            True,
            blocked(lambda: E.check_decision(plan, x)),
            "bridge/security.py check",
        )
        f = root / ".spec/security-maps/LOGIN/frontend.json"
        doc = read(f)
        doc["CP-16"] = "UNKNOWN-REFERENCE-000"
        F.save(f, doc)
        check(
            "T2",
            "Kiểm tra tham chiếu CP-16 không tồn tại ngay khi đối chiếu",
            "BLOCKED",
            cli(root, "security", "cross-check", "LOGIN")["status"],
            "bridge/security.py compare",
        )
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        _, d = runpy.run_path(str(BASE / "examples/database/demo.py"))["prepare"](root)
        F.save(
            root / E.PROFILE,
            dict(read(root / E.PROFILE), backend_review=True, frontend_review=True),
        )
        for name in ("frontend", "backend"):
            d[name] = read(BASE / f"examples/{name}/login-review.json")
        p = E.route(root, "LOGIN")[0]
        d["basis"] = p["basis"]
        E.check_decision(p, d)
        for k, pack, key, field, value in [
            ("T3", "frontend", "fe-06", "endpoint", "/other"),
            ("T4", "backend", "be-01", "method", "GET"),
            ("T5", "backend", "be-08", "limit", "1000"),
        ]:
            x = deepcopy(d)
            x[pack][key]["parameters"][field] = value
            check(
                k,
                "Sai " + pack + " " + field,
                True,
                blocked(lambda: E.check_decision(p, x)),
                "bridge/" + pack + ".py check",
            )
        x = deepcopy(d)
        x["database"]["contracts"]["field"][0][
            "mapping"
        ] = "CHECK length(email) <= 50, NOT NULL"
        check(
            "T6",
            "Mapping vật lý ghi 50, bản đồ logic vẫn là 100",
            True,
            blocked(lambda: E.check_decision(p, x)),
            "bridge/database.py check",
        )
        x = deepcopy(d)
        x["database"]["contracts"]["field"][0]["requirement"] = "NO-SUCH-REQ"
        check(
            "T7",
            "Tham chiếu requirement không tồn tại",
            True,
            blocked(lambda: E.check_decision(p, x)),
            "bridge/database.py check",
        )
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        db = read(BASE / "examples/feature/registry.json")
        db["features"] = {
            "SITE": F.new("SITE", "WEB", "generic", "low", ["web", "public"])
        }
        F.save(root / F.REG, db)
        F.save(root / E.PROFILE, dict(E.profile(root, db), backend_review=True))
        plan = E.route(root, "SITE")[0]
        check(
            "T8",
            "Website tĩnh chỉ có public, web và bật backend_review",
            False,
            plan["backend"]["required"],
            "bridge/backend.py selection",
        )
        check(
            "T9",
            "Kế hoạch đã route có tách biệt quyền phát hành",
            True,
            blocked(lambda: E.assess(root, "SITE")),
            "bridge/engineering.py assess",
        )
    for k, text, expected in [
        ("I1", "Chỉ nghiên cứu dự án", "research"),
        ("I2", "Sửa lỗi hiển thị", "fix"),
        ("I3", "Đổi màu nút đăng nhập", "change"),
        ("I4", "Tiếp tục công việc hôm qua", "resume"),
        ("I5", "Tạm dừng và lưu trạng thái", "pause"),
        ("I6", "Hãy giải thích kiến trúc hiện tại", "read"),
        ("I7", "Xem lịch sử thay đổi", "history"),
        ("I8", "Thêm đăng nhập Google", "feature"),
    ]:
        try:
            actual = U.analyze(dict(U.example("request"), text=text))["primary"]
        except ValueError:
            actual = "NEEDS_INPUT"
        check(k, text, expected, actual, "core/engine.py analyze")
    return rows


def lifecycle(case):
    import runpy

    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        sid = case["id"]
        db = read(BASE / "examples/feature/registry.json")
        f = F.new("LOGIN", "APP", "generic", case["risk"], case["signals"])
        db.update(scope=sid, project="PRJ-" + sid, features={"LOGIN": f})
        g = f["groups"]
        for group, items in g.items():
            for k in items:
                items[k] = {
                    "contentType": "application/json",
                    "endpoint": "/demo",
                    "method": "POST",
                    "path": "/demo",
                    "timeoutMs": 5000,
                    "limit": 5,
                    "windowSeconds": 60,
                }.get(k, case["name"] + " lab " + k)
        g["identity"]["name"] = "Lab " + case["name"]
        g["rules"]["rules"] = {"R": case["brief"]}
        g["acceptance"]["criteria"] = {"A": case["impact"]}
        g["verification"]["tests"] = {"TEST": dict(rules="R", criteria="A")}
        before = F.compute(db)
        verify(not F.checkset(before, "LOGIN")[0], str(before["LOGIN"]["issues"][:2]))
        runpy.run_path(str(BASE / "examples/feature/demo.py"))["setup"](root, db)
        l = F.Ledger(root, "agent", sid)
        with F.closing(l.db):
            F.gate(l, F.compute(db), "LOGIN")
            g["rules"]["rules"]["R"] = case["change"]
            after = F.compute(db)
            stale = blocked(lambda: F.gate(l, after, "LOGIN"))
            g["verification"]["tests"]["TEST"]["rules"] = "MISSING"
            unknown = bool(F.checkset(F.compute(db), "LOGIN")[0])
        return dict(
            old=before["LOGIN"]["digests"],
            new=after["LOGIN"]["digests"],
            staleRejected=stale,
            invalidLinkRejected=unknown,
        )


def measurement_cases(case):
    cases = read(SIM / "boundary.json")[case["id"]]
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for c in cases:
            key = c["key"]
            limit = c["limit"]
            metric = c["metric"]
            test = "TEST-" + key
            info = dict(
                feature=case["id"],
                decision_digest=stamp(c),
                packs_review={key: dict(action="APPLY", test=test, limit=limit)},
            )
            for mutation, expect in [
                ("at-limit", "PASS"),
                ("outside", "THRESHOLD_FAILED"),
                ("wrong-test", "WRONG_TEST"),
                ("missing", "MISSING"),
                ("file-changed", "STALE"),
                ("unknown", "UNKNOWN"),
                ("explicit-fail", "FAIL"),
                ("old-build", "REJECTED"),
                ("old-decision", "REJECTED"),
                ("other-metric", "REJECTED"),
            ]:
                obs = dict(
                    feature=case["id"],
                    revision="r1",
                    test=test,
                    source="fixture",
                    metric="other" if mutation == "other-metric" else metric,
                    value=c["outside"] if mutation == "outside" else limit,
                )
                path = root / "sample.json"
                F.save(path, obs)
                result = dict(
                    test="WRONG" if mutation == "wrong-test" else test,
                    result={"unknown": "UNKNOWN", "explicit-fail": "FAIL"}.get(
                        mutation, "PASS"
                    ),
                    file=path.name,
                    sha256=h(path.read_bytes()),
                )
                doc = dict(
                    feature=case["id"],
                    revision="r0" if mutation == "old-build" else "r1",
                    decision_digest=(
                        stamp("old")
                        if mutation == "old-decision"
                        else info["decision_digest"]
                    ),
                    results={} if mutation == "missing" else {key: result},
                )
                if mutation == "file-changed":
                    F.save(path, dict(obs, source="changed"))
                try:
                    response = P.results(root, info, doc, "r1")
                    actual = response["checks"][key]
                    if (response["status"] == "MATCHED") != (expect == "PASS"):
                        actual = "INCONSISTENT_GATE"
                except ValueError as e:
                    actual = (
                        "REJECTED"
                        if str(e)
                        in ("stale packs evidence", "unbound observation " + key)
                        else "ERROR " + str(e)
                    )
                rows.append(
                    dict(
                        id=case["id"] + "-" + key + "-" + mutation,
                        check=mutation,
                        metric=metric,
                        limit=limit,
                        value=obs["value"],
                        expected=expect,
                        actual=actual,
                        status="PASS" if expect == actual else "FAIL",
                    )
                )
    return rows


def run_cases(cases):
    arr = []
    tokens = []
    for case in cases:
        row = simulate(case, tokens)
        lc = lifecycle(case)
        row["lifecycle"] = lc
        row["checks"].extend(measurement_cases(case))
        for name in ("staleRejected", "invalidLinkRejected"):
            row["checks"].append(
                dict(
                    id=case["id"] + "-" + name,
                    check=name,
                    expected=True,
                    actual=lc[name],
                    status="PASS" if lc[name] else "FAIL",
                )
            )
        arr.append(row)
    return arr, tokens


def suite():
    verify(
        (BASE / "tests/test_core.py").is_file(),
        "Use the full ZIP with tests for a full audit",
    )
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=BASE,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
    )
    return parse_suite(proc.stdout, proc.returncode)


def parse_suite(log, code):
    rows = {}
    for name, module, status in re.findall(
        r"^test_(\w+) \(test_(\w+)\.[^)]+\) \.\.\. (\w+)", log, re.M
    ):
        key = module + "." + name
        if key in rows:
            rows[key] = "duplicate"
        else:
            rows[key] = status
    count = re.search(r"Ran (\d+) tests? in ([\d.]+)s", log)
    return dict(
        status=(
            "PASS"
            if not code
            and count
            and int(count[1]) == len(rows)
            and set(rows.values()) == {"ok"}
            else "FAIL"
        ),
        count=len(rows),
        seconds=float(count[2]) if count else None,
        rows=rows,
        log=log,
    )


def mappings(tests):
    res = {}
    for key, row in {**read(A / "rules.json"), **read(SIM / "failures.json")}.items():
        state = tests["rows"].get(row["probe"])
        res[key] = dict(
            **row,
            status=(
                "PASS" if state == "ok" else "NOT_VERIFIED" if state is None else "FAIL"
            ),
        )
    return res


def mixed():
    x = subprocess.run(
        [sys.executable, "-B", str(A / "mixed.py"), str(BASE)],
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    return dict(
        status=(
            "PASS"
            if x.returncode == 0 and "Release evidence restored" in x.stdout
            else "FAIL"
        ),
        trace=x.stdout.splitlines(),
        error=x.stderr[-1000:],
    )


def measure(t):
    try:
        p = subprocess.run(
            ["node", str(A / "measure.cjs")],
            input=json.dumps(t),
            text=True,
            capture_output=True,
            timeout=90,
            check=True,
            encoding="utf-8",
        )
        rows = json.loads(p.stdout)
        verify(len(rows) == len(t), "token adapter length")
        return dict(
            status="COUNTED_OFFLINE",
            encoding="o200k_base",
            pages=rows,
            estimated=sum(r["estimated"] for r in rows),
            tokens=sum(r["tokens"] for r in rows),
            providerUsage="NOT_VERIFIED",
        )
    except (OSError, subprocess.SubprocessError):
        return dict(
            status="ESTIMATED",
            pages=[
                dict(project=r["project"], page=r["page"], estimated=r["estimated"])
                for r in t
            ],
            estimated=sum(r["estimated"] for r in t),
            tokens=None,
            providerUsage="NOT_VERIFIED",
        )


def tally(cases):
    checks = [r for c in cases for r in c["checks"]]
    tp = tn = fp = fn = 0
    for x in checks:
        if x["check"].split("/")[0] in ("required", "excluded", "controls", "avoid"):
            if x["expected"]:
                if x["actual"]:
                    tp += 1
                else:
                    fn += 1
            elif x["actual"]:
                fp += 1
            else:
                tn += 1
    return dict(
        checks=len(checks),
        passed=sum(x["status"] == "PASS" for x in checks),
        tp=tp,
        tn=tn,
        fp=fp,
        fn=fn,
        precision=round(tp / (tp + fp), 4) if tp + fp else None,
        recall=round(tp / (tp + fn), 4) if tp + fn else None,
    )


def assess(inv, scenarios, extra, tests, joined, measurement):
    rows = mappings(tests)
    stats = tally(scenarios)
    issues = []

    def finding(k, p, title, refs, reason, action, owner):
        issues.append(
            dict(
                id=k,
                severity=p,
                title=title,
                evidence=refs,
                hypothesis=reason,
                action=action,
                owner=owner,
                state="OPEN",
            )
        )

    failed = {r["id"]: r for r in extra if r["status"] == "FAIL"}
    if (
        inv["issues"]
        or inv["skills"] != 121
        or inv["resources"] != 273
        or inv["modules"] != 30
    ):
        finding(
            "F00",
            "P1",
            "Kiểm kê lệch baseline",
            ["AR-01"],
            "Tham chiếu hoặc số lượng khác v30",
            "Xác minh manifest và ánh xạ lại",
            "Core",
        )
    if "T1" in failed or "T7" in failed:
        finding(
            "F01",
            "P1",
            "Hồ sơ chấp nhận ID chưa được đối chiếu với artifact",
            [k for k in ("T1", "T7") if k in failed],
            "Hàm check chỉ kiểm tra hình thức hoặc giá trị tham chiếu. Probe dừng trước khi phát hành.",
            "Khi ghi quyết định, đối chiếu requirement, task và test theo project, feature, revision. Chặn nếu thiếu hoặc khác phạm vi.",
            "Governance & Traceability",
        )
    if "T2" in failed:
        finding(
            "F02",
            "P2",
            "CP-16 kiểm tra chuỗi tham chiếu, chưa xác minh nguồn",
            ["T2"],
            "Chế độ EVIDENCE_REQUIRED nhận chuỗi không rỗng. Kiểm tra tệp ở gate phát hành là lớp riêng.",
            "Phân biệt DECLARED với VERIFIED và liên kết ID tới registry của bản dựng.",
            "Security",
        )
    if "T6" in failed:
        finding(
            "F03",
            "P1",
            "Mapping vật lý có thể khác bản đồ đã chốt",
            ["T6"],
            "Mapping là văn bản tự do. Công cụ chỉ so các projection khai báo.",
            "Xuất metadata từ migration đã chạy trong lab. Đối chiếu biên 100 và 101 cùng schema mong đợi.",
            "Database",
        )
    if "T8" in failed or stats["fp"]:
        finding(
            "F04",
            "P2",
            "Phạm vi Backend mở rộng với web tĩnh",
            ["SIM-01", "T8"],
            "public kích hoạt quota, các nhóm kế thừa làm phát sinh lựa chọn Backend. Đầu vào web/public chưa diễn đạt được việc không có máy chủ ứng dụng.",
            "Bổ sung tín hiệu static_only có thẩm quyền. Giữ kiểm tra trình duyệt và xác minh site động không mất kiểm soát.",
            "Orchestrator",
        )
    intents = [k for k in failed if k.startswith("I")]
    if intents:
        finding(
            "F05",
            "P2",
            "Chưa phân biệt đủ câu lệnh tiếng Việt",
            intents,
            "Bảng PAT phân loại theo từ khóa. NEEDS_INPUT là dừng an toàn, không chứng minh thao tác sai đã diễn ra.",
            "Tách ý định tạm dừng, giải thích chỉ đọc và thay đổi nhỏ. Giữ hỏi lại khi còn mơ hồ.",
            "Agent Integration",
        )
    if (
        tests["status"] != "PASS"
        or joined["status"] != "PASS"
        or any(v["status"] != "PASS" for v in rows.values())
    ):
        finding(
            "F06",
            "P1",
            "Hồi quy hoặc bằng chứng kiểm thử chưa đạt",
            ["AR-14"],
            "Kiểm tra log và tên test",
            "Tái hiện trong môi trường sạch trước khi duyệt",
            "QA",
        )
    if (
        stats["fn"]
        or any(
            x["status"] == "FAIL" and not x["check"].startswith("avoid/")
            for c in scenarios
            for x in c["checks"]
        )
        or any(
            k not in ["T1", "T2", "T6", "T7", "T8"] and not k.startswith("I")
            for k in failed
        )
    ):
        finding(
            "F07",
            "P1",
            "Ca bắt buộc lệch kỳ vọng",
            ["AR-13", "AR-10"],
            "Xem từng expected và actual",
            "Phân loại lỗi test, lỗi đặc tả hoặc lỗi framework",
            "QA",
        )
    if measurement["status"] == "ESTIMATED":
        finding(
            "F08",
            "P3",
            "Chưa cài bộ đếm offline",
            ["AR-11"],
            "Thiếu Node hoặc js-tiktoken",
            "Cài adapter và chạy lại benchmark",
            "Runtime",
        )
    finding(
        "F09",
        "P2",
        "Thiếu xác nhận L4 và L5",
        ["AR-16"],
        "Lab chạy CLI với dữ liệu mô phỏng. Chưa có biên nhận từ host và môi trường vận hành.",
        "Pilot agent thật trên repo tách biệt, thu usage, quyền và log khi có môi trường được phép.",
        "Product Owner",
    )
    acceptance = dict(
        status=(
            "BLOCKED"
            if any(i["severity"] in ("P0", "P1") for i in issues)
            else "PENDING"
        ),
        reason="Cần xử lý P0/P1 nếu có, xác nhận độc lập và quyết định của người có thẩm quyền. Không tự cấp quyền phát hành.",
    )
    return dict(mapping=rows, stats=stats, findings=issues, acceptance=acceptance)


def run_all(saved=None):
    start = time.monotonic()
    inv = inventory()
    tests = suite() if saved is None else parse_suite(saved, 0)
    cases, token_inputs = run_cases(project_list().values())
    extra = probes()
    joined = mixed()
    tokens = measure(token_inputs)
    result = assess(inv, cases, extra, tests, joined, tokens)
    return dict(
        **result,
        baseline=inv,
        scenarios=cases,
        probes=extra,
        regression=tests,
        integration=joined,
        benchmark=tokens,
        environment=dict(python=platform.python_version(), platform=platform.system()),
        elapsed=round(time.monotonic() - start, 2),
    )


def write(path, v):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


TITLES = [
    "Kiểm kê",
    "Cấu trúc",
    "Skill",
    "Quy trình",
    "Quản trị",
    "Hợp đồng",
    "Phụ thuộc",
    "Điều phối",
    "Kiến thức",
    "Liên pack",
    "Token và chi phí",
    "Bảo mật",
    "Mô phỏng",
    "Sự cố và phục hồi",
    "Phát hiện và khắc phục",
    "Nghiệm thu",
]


def reports(x):
    b = x["baseline"]
    m = x["mapping"]
    parts = [
        {
            k: b[k]
            for k in (
                "version",
                "digest",
                "files",
                "modules",
                "skills",
                "resources",
                "phaseCounts",
            )
        },
        {k: b[k] for k in ("edges", "links", "schemas", "wheelFiles", "issues")},
        b["skillDetails"],
        b["phaseCounts"],
        dict(modules=b["modules"]),
        dict(schemas=b["schemas"]),
        dict(edges=b["edges"]),
        dict(
            metrics=x["stats"],
            intents=[i for i in x["probes"] if i["id"].startswith("I")],
        ),
        dict(knowledge=b["knowledge"], identicalPractice=b["identicalPractice"]),
        dict(mixed=x["integration"], probes=x["probes"][:9]),
        x["benchmark"],
        x["probes"][:2],
        x["scenarios"],
        {k: v for k, v in m.items() if k.startswith("FI")},
        x["findings"],
        x["acceptance"],
    ]
    out = {}
    for i, (title, part) in enumerate(zip(TITLES, parts), 1):
        rid = f"AR-{i:02}"
        out[rid] = dict(
            id=rid,
            title=title,
            data=part,
            rules={
                k: v
                for k, v in m.items()
                if k.startswith("AUD")
                and (int(k[-2:]) - 1) // 4 + 1
                == (
                    {
                        1: 1,
                        2: 1,
                        3: 2,
                        4: 3,
                        5: 4,
                        6: 5,
                        7: 6,
                        8: 7,
                        9: 8,
                        10: 10,
                        11: 11,
                        12: 13,
                        13: 12,
                        14: 14,
                        15: 15,
                        16: 16,
                    }[i]
                )
            },
        )
    out["AR-10"]["rules"].update(
        {k: v for k, v in m.items() if k.startswith("AUD") and 33 <= int(k[-2:]) <= 36}
    )
    return out


def regression_diff(a, b):
    def index(x):
        return {
            q["id"]: q
            for q in x["probes"] + [z for c in x["scenarios"] for z in c["checks"]]
        }

    x, y = index(a), index(b)
    return dict(
        lost=sorted(x.keys() - y.keys()),
        added=sorted(y.keys() - x.keys()),
        changedExpectations=[
            k for k in x if k in y and x[k]["expected"] != y[k]["expected"]
        ],
        regressions=[
            k
            for k in x
            if k in y and x[k]["status"] == "PASS" and y[k]["status"] == "FAIL"
        ],
        resolved=[
            k
            for k in x
            if k in y and x[k]["status"] == "FAIL" and y[k]["status"] == "PASS"
        ],
        tokenEstimates=[a["benchmark"]["estimated"], b["benchmark"]["estimated"]],
    )


def verify_archive(path):
    manifest = read(path / "integrity.json")
    verify(
        set(manifest) == {p.name for p in path.iterdir() if p.name != "integrity.json"},
        "archive scope",
    )
    for name, value in manifest.items():
        f = path / name
        verify(
            f.is_file() and not f.is_symlink() and h(f.read_bytes()) == value,
            "stale " + name,
        )
    return read(path / "results.json")


def metrics(x):
    b = x["baseline"]
    stats = x["stats"]
    tests = x["regression"]
    cases = x["scenarios"]
    return dict(
        M01=dict(issues=len(b["issues"]), files=b["files"]),
        M02=dict(
            inventoried=b["skills"],
            direct=len([r for r in b["skillDetails"].values() if r["phase"] != 0]),
            agent="NOT_VERIFIED",
        ),
        M03=dict(
            labeledDecisions=sum(stats[k] for k in ["tp", "tn", "fp", "fn"]),
            production="NOT_VERIFIED",
        ),
        M04=dict(schemas=b["schemas"], suite=tests["status"]),
        M05=stats["precision"],
        M06=stats["recall"],
        M07=dict(
            rejectedBrokenLinks=sum(
                c["lifecycle"]["invalidLinkRejected"] for c in cases
            ),
            total=len(cases),
        ),
        M08=dict(
            mixed=x["integration"]["status"],
            changedBlocked=sum(
                "blocked after" in line for line in x["integration"]["trace"]
            ),
        ),
        M09=dict(
            estimate=x["benchmark"]["estimated"],
            offline=x["benchmark"]["tokens"],
            modelCost="NOT_VERIFIED",
        ),
        M10={k: x["mapping"][k]["status"] for k in ["FI-16", "FI-19", "FI-20"]},
        M11=dict(count=tests["count"], status=tests["status"]),
        M12="NOT_VERIFIED",
    )


def validate_records(x):
    from jsonschema import Draft202012Validator

    b = x["baseline"]
    t = x["stats"]
    cases = list(project_list().values())
    traces = [v for p in x["scenarios"] for v in p["checks"]] + x["probes"]
    records = [
        [dict(target="SDLC", version=b["version"], digest=b["digest"])],
        [b],
        list(read(A / "rules.json").values()),
        cases,
        traces,
        cases,
        [x["environment"]],
        traces,
        [
            dict(metric=k, value=v, unit="see metrics.json")
            for k, v in metrics(x).items()
        ],
        [dict(covered=t["passed"], total=t["checks"])],
        x["findings"],
        x["findings"],
        x["findings"],
        traces,
        list(reports(x).values()),
        [x["acceptance"]],
    ]
    counts = {}
    files = sorted((A / "contracts").glob("VC-*.schema.json"))
    verify(len(files) == len(records) == 16, "missing audit contracts")
    for path, rows in zip(files, records):
        schema = read(path)
        Draft202012Validator.check_schema(schema)
        check = Draft202012Validator(schema)
        for rec in rows:
            check.validate({k: rec[k] for k in schema["required"]})
        counts[path.stem] = len(rows)
    return counts


def archive(folder, x):
    vc = validate_records(x)
    verify(not folder.exists(), "choose a new audit directory")
    folder.mkdir(parents=True)
    write(folder / "metrics.json", metrics(x))
    write(folder / "contracts.json", vc)
    write(folder / "results.json", x)
    for k, v in reports(x).items():
        write(folder / (k + ".json"), v)
    write(
        folder / "integrity.json", {p.name: h(p.read_bytes()) for p in folder.iterdir()}
    )
    verify_archive(folder)


def mark(idx):
    ids = list(project_list())
    return dict(
        target=F.V,
        index=idx,
        fixtures=stamp([project_list(), read(SIM / "boundary.json")]),
        engine=h((A / "run.py").read_bytes()),
        registry=stamp(E.INDEX),
        tree=stamp(
            {
                str(p.relative_to(BASE)): h(p.read_bytes())
                for p in (BASE / "skills/sdlc").rglob("*.py")
            }
        ),
        next=ids[idx] if idx < len(ids) else "DONE",
    )


def checkpoint(path, idx):
    verify(
        not path.exists() and 0 <= idx <= len(project_list()),
        "use new checkpoint and valid count",
    )
    rows, _ = run_cases(list(project_list().values())[:idx])
    data = dict(marker=mark(idx), completed=rows)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("x") as f:
        json.dump(dict(data=data, digest=stamp(data)), f)
    return data["marker"]


def resume(path):
    x = read(path)
    data = x["data"]
    i = len(data["completed"])
    verify(
        stamp(data) == x["digest"]
        and data["marker"] == mark(i)
        and [p["id"] for p in data["completed"]] == list(project_list())[:i],
        "STALE checkpoint",
    )
    rest, _ = run_cases(list(project_list().values())[i:])
    return dict(resumed=len(rest), stats=tally(data["completed"] + rest))


def run_probe(probe):
    module, method = probe.split(".")
    proc = subprocess.run(
        [
            sys.executable,
            "-X",
            "utf8",
            "-B",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-p",
            "test_" + module + ".py",
            "-k",
            ".test_" + method,
            "-v",
        ],
        cwd=BASE,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
    )
    x = parse_suite(proc.stdout, proc.returncode)
    verify(
        x["rows"].get(probe) == "ok" and x["status"] == "PASS",
        "probe did not pass " + probe,
    )
    return dict(probe=probe, status="PASS", log=x["log"])


def cost(receipt):
    """USD for text usage only, according to caller-supplied provider rates."""
    from decimal import Decimal

    unit = Decimal(1000000)
    verify(
        isinstance(receipt, dict)
        and all(
            isinstance(receipt.get(k), str) and receipt[k].strip()
            for k in ["provider", "model", "receiptId", "rateDate"]
        ),
        "missing provenance",
    )
    counts = [receipt[k] for k in ("input", "cached", "output")]
    verify(
        all(type(n) == int and n >= 0 for n in counts) and counts[1] <= counts[0],
        "bad token counts",
    )
    rates = [receipt[k] for k in ("inputUSDPerM", "cachedUSDPerM", "outputUSDPerM")]
    verify(all(type(r) in (int, float) and 0 <= r <= 1e9 for r in rates), "bad rates")
    counts[0] -= counts[1]
    return dict(
        source="DECLARED",
        receipt=receipt["receiptId"],
        tokens=sum(counts),
        textUSD=str(sum(Decimal(str(r)) * n / unit for n, r in zip(counts, rates))),
    )


def acceptance_evidence(root, folder, receipt):
    """Validate bindings, never impersonate an operator or attest a signature."""
    new = verify_archive(folder)
    summary = recheck(new)
    verify(summary["status"] == "PENDING", "recheck blocked")
    verify(
        receipt["version"] == F.V
        and receipt["auditSHA256"] == h((folder / "results.json").read_bytes()),
        "wrong audit",
    )
    verify(
        re.fullmatch("[a-f0-9]{40,64}", receipt["revision"])
        and receipt["project"].strip(),
        "project or revision",
    )
    seen = set()
    for name in ("agentRun", "deployment", "rollback", "monitoring", "approval"):
        record = receipt[name]
        f = F.inside(root, record["file"])
        verify(
            record["project"] == receipt["project"]
            and record["revision"] == receipt["revision"]
            and f.is_file()
            and 0 < f.stat().st_size <= 16777216
            and record["sha256"] == h(f.read_bytes())
            and record["sha256"] not in seen,
            "invalid " + name,
        )
        seen.add(record["sha256"])
    verify(
        receipt["agentRun"]["actor"].strip()
        and receipt["approval"]["actor"].strip()
        and receipt["agentRun"]["actor"] != receipt["approval"]["actor"],
        "independent review required",
    )
    return dict(
        status="PENDING",
        evidence="BOUND_FOR_REVIEW",
        revision=receipt["revision"],
        project=receipt["project"],
        releaseAuthorized=False,
    )


def recheck(new):
    old = verify_archive(A / "baseline-v30")
    verify(new["baseline"]["version"] == F.V, "wrong version")
    diff = regression_diff(old, new)
    checks = {r["id"]: r["status"] for r in new["probes"]}
    unresolved = {i["id"] for i in new["findings"]}
    ok = (
        not diff["lost"]
        and not diff["regressions"]
        and not new["baseline"]["issues"]
        and new["regression"]["status"] == "PASS"
        and new["integration"]["status"] == "PASS"
        and new["stats"]["checks"] == new["stats"]["passed"]
        and set(checks) == {r["id"] for r in old["probes"]}
        and all(v == "PASS" for v in checks.values())
        and new["acceptance"]["status"] != "BLOCKED"
    )
    return dict(
        version=F.V,
        status="PENDING" if ok else "BLOCKED",
        findings=[
            dict(
                id=r["id"],
                severity=r["severity"],
                state=(
                    "OPEN"
                    if r["id"] in unresolved or r["id"] == "F09"
                    else ("RETESTED" if ok else "UNVERIFIED")
                ),
            )
            for r in old["findings"]
        ],
        current=sorted(unresolved),
        regressions=diff["regressions"],
        lost=diff["lost"],
        releaseAuthorized=False,
    )


def main(root, cmd, op, *args):
    cases = project_list()
    if cmd == "simulation":
        if op == "catalog":
            return cases
        if op == "run":
            return run_cases([cases[args[0]]])[0][0]
        if op == "run-all":
            rows, _ = run_cases(cases.values())
            return dict(stats=tally(rows), scenarios=rows)
        if op == "failure":
            return run_probe(read(SIM / "failures.json")[args[0]]["probe"])
        if op == "checkpoint":
            return checkpoint(F.inside(root, args[0]), int(args[1]))
        if op == "resume":
            return resume(F.inside(root, args[0]))
        if op == "recovery-test":
            with tempfile.TemporaryDirectory() as t:
                f = Path(t) / "cp.json"
                checkpoint(f, 2)
                result = resume(f)
                d = read(f)
                d["data"]["marker"]["target"] = "stale"
                write(f, d)
                verify(blocked(lambda: resume(f)), "checkpoint accepted")
                return dict(**result, staleRejected=True)
    if cmd == "benchmark":
        if op == "compare":
            return regression_diff(*[verify_archive(F.inside(root, p)) for p in args])
        if op in ("routing", "tokens", "context", "reuse"):
            rows, t = run_cases(cases.values())
            if op == "routing":
                return tally(rows)
            if op == "reuse":
                return dict(
                    exactDuplicatePages=len(t) - len({q["text"] for q in t}),
                    pages=len(t),
                    cacheUsage="NOT_VERIFIED",
                )
            return measure(t)
    if cmd == "audit":
        if op == "evidence":
            return acceptance_evidence(
                root, F.inside(root, args[0]), read(F.inside(root, args[1]))
            )
        if op == "recheck":
            return recheck(verify_archive(F.inside(root, args[0])))
        if op == "cost":
            return cost(read(F.inside(root, args[0])))
        if op == "remediation" and len(args) == 1 or op == "impact" and len(args) == 1:
            return next(
                t
                for t in verify_archive(A / "baseline-v30")["findings"]
                if t["id"] == args[0]
            )
        if op == "all":
            folder = F.inside(root, args[0])
            verify(not folder.exists(), "choose a new audit directory")
            x = run_all()
            archive(folder, x)
            return dict(**x["acceptance"], stats=x["stats"], archive=args[0])
        if op == "regression":
            return suite()
        if op == "inventory":
            return inventory()
        if op in (
            "structure",
            "skills",
            "governance",
            "contracts",
            "dependencies",
            "engineering",
        ):
            inv = inventory()
            return dict(
                status="BLOCKED" if inv["issues"] else "PASS",
                issues=inv["issues"],
                data={
                    k: inv[k]
                    for k in {
                        "structure": ["files", "links", "wheelFiles"],
                        "skills": ["skillDetails"],
                        "governance": ["modules", "phaseCounts"],
                        "contracts": ["schemas"],
                        "dependencies": ["edges", "knowledge"],
                        "engineering": ["knowledge", "identicalPractice"],
                    }[op]
                },
            )
        if op == "orchestrator":
            return probes()
        if op == "rules":
            return read(A / "rules.json")
        folder = F.inside(root, args[0]) if args else A / "baseline-v30"
        x = verify_archive(folder)
        if op == "report":
            return (
                reports(x)[args[1]]
                if len(args) > 1
                else dict(
                    stats=x["stats"], findings=x["findings"], acceptance=x["acceptance"]
                )
            )
        if op == "acceptance":
            return x["acceptance"]
        if op == "findings":
            return x["findings"]
        if op in ("impact", "remediation"):
            return next(y for y in x["findings"] if y["id"] == args[1])
    raise ValueError("unknown operation")


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        activate(PKG)
        value = main(Path(sys.argv[1]), *sys.argv[2:])
        print(json.dumps(value, ensure_ascii=False))
    except Exception as ex:
        sys.exit(str(ex))
