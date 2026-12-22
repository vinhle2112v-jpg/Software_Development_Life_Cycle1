"""Feature contracts. Human approval always goes through the Governance ledger."""

from .common import *
from core.engine import baseline, Ledger
from contextlib import closing

F = BASE / "shared/feature"
C = load(F / "catalog.json")
BIND = load(F / "bindings.json")
SIGNALS = {s for g in C.values() for s in g["signals"]} - {"*"} | {"credentials"}
SIGNALS.update(
    {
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
)
SIGNALS.update(
    {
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
)
SIGNALS.update({"database", "orm", "pipeline", "cdc", "migration", "pii"})
SIGNALS.update(
    "mfa privileged multi-tenant third-party cross-border consent sensitive-data personal-data file-upload minor health mobile session token sso keys production location ai-processing".split()
)
SIGNALS.update({"legacy", "cloud"})
REG = ".spec/features.json"


def readfile(p):
    def unique(pairs):
        require(len(pairs) == len(dict(pairs)), "duplicate JSON key")
        return dict(pairs)

    return json.loads(
        Path(p).read_text(encoding="utf-8"),
        object_pairs_hook=unique,
        parse_constant=lambda x: require(False, "invalid number"),
    )


def nonempty(x):
    if isinstance(x, str):
        return x.strip().lower() not in ("", "unknown", "tbd", "todo", "?", "...")
    if isinstance(x, dict):
        return bool(x) and all(nonempty(v) for v in x.values())
    if isinstance(x, list):
        return bool(x) and all(nonempty(v) for v in x)
    return type(x) in (int, bool, float)


def routes(signals, risk, add):
    s = set(signals)
    require(
        s <= SIGNALS and set(add) <= C.keys() and risk in ["low", "standard", "high"],
        "unknown group, signal or risk",
    )
    for a, more in {
        **{t: ["storage"] for t in ("database", "orm", "pipeline", "cdc", "migration")},
        "mutation": ["state", "concurrent"],
        "saga": ["external", "state", "critical"],
        "jobs": ["async"],
        "outbox": ["async", "transaction"],
        "pubsub": ["async"],
        "realtime": ["external"],
        "credentials": ["auth"],
        "frontend": ["web"],
        "form": ["web", "input"],
        "pwa": ["web"],
        "seo": ["web"],
        "web": ["ui"],
        "ui": ["user"],
        "finance": ["critical", "regulated"],
        "auth": ["input", "state", "config", "critical"],
        "api": ["input", "output"],
    }.items():
        if a in s:
            s.update(more)
    deep = risk == "high" or bool(s & {"auth", "finance", "regulated", "critical"})
    result = {}
    for k, g in C.items():
        hit = sorted(set(g["signals"]) & (s | {"*"}))
        if k in add:
            hit.append("explicit")
        result[k] = dict(
            reason=hit or ["no_matching_signal"],
            depth=("deep" if deep else "standard") if hit else "NOT_APPLICABLE",
            fields=(g["required"] + (g["deep"] if deep else [])) if hit else [],
        )
    return result


def new(name, module, kind, risk, signals):
    ident(name)
    ident(module)
    ident(kind)
    f = dict(
        module=module,
        kind=kind,
        version="1.0.0",
        risk=risk,
        signals=signals,
        include=[],
        depends=[],
        parent="",
        groups={},
        issues=[],
        overrides={},
        seals={},
    )
    for k, d in routes(signals, risk, []).items():
        if d["fields"]:
            f["groups"][k] = dict.fromkeys(d["fields"])
    return f


def graph(db):
    validate(load(F / "registry.schema.json"), db)
    fs = db["features"]
    order = []
    visiting = set()
    for key in db["standards"]:
        require(key in C, "unknown standard")
        std = db["standards"][key]
        require(
            set(std["locked"])
            <= std["values"].keys()
            <= set(C[key]["required"] + C[key]["deep"]),
            "invalid standard fields",
        )

    def visit(k):
        require(k in fs and k not in visiting, "missing dependency or cycle " + k)
        if k in order:
            return
        visiting.add(ident(k))
        f = fs[k]
        ident(f["module"])
        ident(f["kind"])
        require(re.fullmatch(r"\d+\.\d+\.\d+", f["version"]), "feature version")
        for n in f["depends"] + ([f["parent"]] if f["parent"] else []):
            visit(n)
        visiting.remove(k)
        order.append(k)

    for k in fs:
        visit(k)
    return order


def compute(db):
    result = {}
    for fid in graph(db):
        f = db["features"][fid]
        plan = routes(f["signals"], f["risk"], f["include"])
        groups = f["groups"]
        require(set(groups) <= C.keys(), "unknown group")
        effective = {}
        origins = {}
        issues = []
        standards = {}
        used = set()

        def problem(path, status, detail, phase=None):
            k = path.split(".")[0]
            issues.append(
                dict(
                    path=path,
                    status=status,
                    detail=detail,
                    phase=phase or C[k]["phase"],
                    owner=C[k]["owner"],
                    next={
                        "NEEDS_RESEARCH": "sdlc-research",
                        "NEEDS_CLARIFICATION": "sdlc-clarification",
                    }.get(status, C[k]["owner"]),
                )
            )

        for k, d in plan.items():
            if not d["fields"]:
                if k in groups:
                    problem(k, "CONFLICTING", "enable signal or include group")
                continue
            g = C[k]
            standard = db["standards"].get(k)
            defaults = standard["values"] if standard else {}
            if standard:
                standards[k] = standard
            local = groups.get(k, {})
            require(type(local) == dict, "group object")
            fields = set(d["fields"]) | local.keys() | defaults.keys()
            require(fields <= set(g["required"] + g["deep"]), "unknown field in " + k)
            vals = effective[k] = {}
            for field in sorted(fields):
                path = k + "." + field
                value = local.get(field)
                origin = "explicit"
                if field in defaults:
                    if value is None or encoded(value) == encoded(defaults[field]):
                        value = defaults[field]
                        origin = "inherited"
                    else:
                        used.add(path)
                        ex = f["overrides"].get(path, {})
                        if (
                            field in standard["locked"]
                            or ex.get("base") != digest(standard)
                            or not nonempty(ex.get("reason"))
                        ):
                            problem(
                                path, "CONFLICTING", "locked or unreviewed override"
                            )
                        origin = "override"
                vals[field] = value
                origins[path] = origin
                if not nonempty(value) or (
                    type(value) == bool
                    and path
                    in [
                        "api.method",
                        "api.endpoint",
                        "routing.path",
                        "identity.name",
                        "identity.owner",
                    ]
                ):
                    problem(
                        path, "MISSING", "provide concrete value or approved standard"
                    )
            for field, v in vals.items():
                path = k + "." + field
                if v is None:
                    continue
                if path in ("api.method",) and v not in [
                    "GET",
                    "POST",
                    "PUT",
                    "PATCH",
                    "DELETE",
                    "HEAD",
                    "OPTIONS",
                ]:
                    problem(path, "CONFLICTING", "HTTP method")
                if path in ("api.endpoint", "routing.path") and not (
                    type(v) == str and re.fullmatch(r"/[^\s?#]*", v)
                ):
                    problem(path, "CONFLICTING", "absolute URL path")
                if path in (
                    "quota.limit",
                    "quota.windowSeconds",
                    "api.timeoutMs",
                ) and not (type(v) == int and v > 0):
                    problem(path, "CONFLICTING", "positive integer")
        for key, values in effective.items():
            for field, v in values.items():
                if (
                    v is not None
                    and type(v) not in (str, list, dict)
                    and key + "." + field
                    not in ("quota.limit", "quota.windowSeconds", "api.timeoutMs")
                ):
                    problem(
                        key + "." + field, "CONFLICTING", "use text, list or object"
                    )
                if (
                    key + "." + field
                    in (
                        "identity.name",
                        "identity.owner",
                        "api.contentType",
                        "routing.redirect",
                    )
                    and v is not None
                    and not isinstance(v, str)
                ):
                    problem(key + "." + field, "CONFLICTING", "expected string")
            file = F / (key + ".schema.json")
            if file.exists() and not any(
                x["path"].split(".")[0] == key for x in issues
            ):
                validate(load(file), values)
        require(f["overrides"].keys() <= used, "orphan override")
        for x in f["issues"]:
            require(x["path"] in origins, "issue must identify active field")
            problem(x["path"], x["status"], x["detail"])
        a = effective.get("api", {})
        for field in ("rules.rules", "acceptance.criteria", "verification.tests"):
            section, item = field.split(".")
            v = effective[section][item]
            if isinstance(v, dict) and not v:
                problem(field, "MISSING", "at least one item")
        if a.get("method") == "GET" and "credentials" in f["signals"]:
            problem(
                "api.method", "CONFLICTING", "credential submission must not use GET"
            )
        for k in ("rules.rules", "acceptance.criteria", "verification.tests"):
            group, field = k.split(".")
            v = effective[group][field]
            if v and (
                type(v) != dict or not all(re.fullmatch("[A-Za-z0-9_-]+", i) for i in v)
            ):
                problem(k, "PARTIAL", "ID to text map required")
        if (
            nonempty(effective["verification"]["tests"])
            and type(effective["verification"]["tests"]) == dict
        ):
            for t, row in effective["verification"]["tests"].items():
                if not isinstance(row, dict) or not all(
                    type(row.get(j)) == str
                    and row[j]
                    in (effective[g][j] if type(effective[g][j]) == dict else {})
                    for g, j in [("rules", "rules"), ("acceptance", "criteria")]
                ):
                    problem("verification.tests", "CONFLICTING", "invalid links " + t)
            for g, j in [("rules", "rules"), ("acceptance", "criteria")]:
                for rid in effective[g][j] if type(effective[g][j]) == dict else []:
                    if not any(
                        type(z) == dict and z.get(j) == rid
                        for z in effective["verification"]["tests"].values()
                    ):
                        problem(
                            "verification.tests", "PARTIAL", "missing test for " + rid
                        )

        def fields_of(phase, obj):
            return {
                k: v for k, v in obj.items() if C[k.split(".")[0]]["phase"] == phase
            }

        if (
            nonempty(effective["rules"]["rules"])
            and type(effective["rules"]["rules"]) == dict
            and type(effective["acceptance"]["criteria"]) == dict
        ):
            for field, j in [("rules", "rules"), ("acceptance", "criteria")]:
                if not all(
                    isinstance(v, str) and nonempty(v)
                    for v in effective[field][j].values()
                ):
                    problem(field + "." + j, "PARTIAL", "use statements")
        refs = f["depends"] + ([f["parent"]] if f["parent"] else [])
        snapshots = {}
        for phase in [2, 3]:
            snap = dict(
                contract="1.0",
                project=db["project"],
                scope=db["scope"],
                environment=db["environment"],
                feature=fid,
                phase=phase,
                metadata={
                    k: f[k]
                    for k in (
                        "module",
                        "kind",
                        "version",
                        "risk",
                        "signals",
                        "parent",
                        "depends",
                    )
                },
                groups=fields_of(phase, effective),
                standards=fields_of(phase, standards),
                origins=fields_of(phase, origins),
                overrides=fields_of(phase, f["overrides"]),
                dependencies={d: result[d]["digests"][str(phase)] for d in refs},
            )
            if phase == 3:
                snap["functional"] = digest(snapshots["2"])
            snapshots[str(phase)] = snap
        result[fid] = dict(
            plan=plan,
            groups=effective,
            origins=origins,
            issues=issues,
            snapshots=snapshots,
            digests={k: digest(v) for k, v in snapshots.items()},
            seals=f["seals"],
            dependencies=refs,
        )
    for fid, r in result.items():
        for other, o in result.items():
            if fid == other:
                continue
            for k, fields in [("api", ["endpoint", "method"]), ("routing", ["path"])]:
                if k in r["groups"] and all(
                    r["groups"][k].get(x)
                    and r["groups"][k][x] == o["groups"].get(k, {}).get(x)
                    for x in fields
                ):
                    r["issues"].append(
                        dict(
                            path=k,
                            status="CONFLICTING",
                            detail="duplicate with " + other,
                            phase=3,
                            owner=C[k]["owner"],
                            next=C[k]["owner"],
                        )
                    )
    return result


def checkset(allrows, fid, phase=3):
    seen = set()
    errors = []

    def visit(k):
        if k in seen:
            return
        seen.add(k)
        r = allrows[k]
        errors.extend(dict(feature=k, **e) for e in r["issues"] if e["phase"] <= phase)
        for n in r["dependencies"]:
            visit(n)

    visit(fid)
    return errors, sorted(seen)


def gate(l, rows, fid, phase=3):
    l.read()
    errors, names = checkset(rows, fid, phase)
    require(not errors, "feature incomplete " + str(errors[:3]))
    for name in names:
        r = rows[name]
        for key in ["2", "3"][: phase - 1]:
            seal = r["seals"].get(key)
            require(seal, "missing Governance baseline " + name + "/" + key)
            target = baseline(l, seal, int(key))
            require(
                not l.find("revision", target=target)
                and l.ref(target, "artifact", "revision")["digest"]
                == r["digests"][key],
                "STALE " + name + "/" + key,
            )
    return dict(
        status="READY",
        feature=fid,
        verified=names,
        through=phase,
        digest=rows[fid]["digests"][str(phase)],
    )


def flat(r):
    return {
        k + "." + field: value
        for k, g in r["groups"].items()
        for field, value in g.items()
    }


def trace(r):
    return [
        dict(test=t, **{"rule": v["rules"], "criterion": v["criteria"]})
        for t, v in r["groups"]["verification"]["tests"].items()
    ]


def report(root, fid, r, obs):
    validate(load(F / "observation.schema.json"), obs)
    require(
        obs["feature"] == fid and obs["digest"] == r["digests"]["3"],
        "STALE observation",
    )
    expected = flat(r)
    actual = obs["observations"]
    rows = []
    for path in sorted(expected.keys() | actual.keys()):
        a = actual.get(path, {})
        if path not in expected:
            state = "OUT_OF_SCOPE"
        elif path not in actual:
            state = "MISSING"
        elif "value" not in a:
            state = "UNVERIFIED"
        elif encoded(expected[path]) != encoded(a["value"]):
            state = "VIOLATED"
        elif not all(nonempty(a.get(k)) for k in ["file", "sha256", "task", "test"]):
            state = "UNVERIFIED"
        else:
            test = a["test"]
            file = inside(root, a["file"])
            if not file.is_file():
                state = "UNVERIFIED"
            elif sha(file.read_bytes()) != a["sha256"]:
                state = "STALE"
            elif test not in r["groups"]["verification"]["tests"]:
                state = "UNVERIFIED"
            else:
                state = "MATCHED"
        rows.append(
            dict(path=path, expected=expected.get(path), actual=a, status=state)
        )
    seen = {a.get("test") for a in actual.values()}
    missing = sorted(set(r["groups"]["verification"]["tests"]) - seen)
    return dict(
        feature=fid,
        digest=obs["digest"],
        revision=obs["revision"],
        rows=rows,
        unobserved_tests=missing,
        status=(
            "MATCHED"
            if not missing and all(x["status"] == "MATCHED" for x in rows)
            else "BLOCKED"
        ),
        acceptance="REQUIRES_HUMAN_REVIEW",
    )


def workspace(root, p=None):
    db = readfile(inside(root, REG))
    if p is None and inside(root, ".spec/project.json").exists():
        p = load(inside(root, ".spec/project.json"))
    if p:
        require(
            [db["project"], db["scope"], db["environment"]]
            == [p["id"], p["scope"], p["environment"]],
            "feature project mismatch",
        )
    return db, compute(db)


def protect(root, l, p, q, node):
    phase = BIND[node["skill"]]["phase"]
    if phase not in (4, 5, 6) or (node["action"] == "read" and q["mode"] == "read"):
        return
    if not (
        q.get("feature")
        or q.get("feature_digest")
        or inside(root, REG).exists()
        or l.p.get("feature_required")
        or l.p.get("engineering_required")
        or q.get("engineering_digest")
        or inside(root, ".spec/engineering.json").exists()
    ):
        return
    fid = ident(q.get("feature", ""))
    db, rows = workspace(root, p)
    require(
        q.get("feature_digest") == rows[fid]["digests"]["3"],
        "feature digest missing or changed",
    )
    gate(l, rows, fid)
    from .engineering import protect_engineering

    protect_engineering(root, l, p, q)
    if phase == 6 and node["action"] in ("write", "release"):
        if hasattr(l, "engineering") and l.engineering.get("backend_review"):
            from .backend import results

            document = readfile(inside(root, ".spec/backend-results/" + fid + ".json"))
            verdict = results(root, l.engineering, document, p["revision"])
            require(verdict["status"] == "MATCHED", "backend checks blocked")
            l.engineering["backend_results"] = verdict
        if hasattr(l, "engineering") and l.engineering.get("packs_review"):
            from .packs import results

            document = readfile(inside(root, ".spec/packs-results/" + fid + ".json"))
            verdict = results(root, l.engineering, document, p["revision"])
            require(verdict["status"] == "MATCHED", "packs checks blocked")
            l.engineering["packs_results"] = verdict
        if hasattr(l, "engineering") and l.engineering.get("security_review"):
            from .security import results

            document = readfile(inside(root, ".spec/security-results/" + fid + ".json"))
            verdict = results(root, l.engineering, document, p["revision"])
            require(verdict["status"] == "MATCHED", "security checks blocked")
            l.engineering["security_results"] = verdict
        if hasattr(l, "engineering") and l.engineering.get("database_review"):
            from .database import results

            document = readfile(inside(root, ".spec/database-results/" + fid + ".json"))
            verdict = results(root, l.engineering, document, p["revision"])
            require(verdict["status"] == "MATCHED", "database checks blocked")
            l.engineering["database_results"] = verdict
        if hasattr(l, "engineering") and l.engineering.get("frontend_review"):
            from .frontend import results

            document = readfile(inside(root, ".spec/frontend-results/" + fid + ".json"))
            verdict = results(root, l.engineering, document, p["revision"])
            require(verdict["status"] == "MATCHED", "frontend checks blocked")
            l.engineering["frontend_results"] = verdict
        obs = readfile(inside(root, ".spec/observations/" + fid + ".json"))
        require(
            obs["revision"] == p["revision"]
            and report(root, fid, rows[fid], obs)["status"] == "MATCHED",
            "feature evidence not current",
        )


def cli(root, op, *args):
    if op == "catalog":
        return C
    if op == "mechanisms":
        return load(F / "mechanisms.json")
    if op == "template":
        fid, module, kind, risk, *signals = args
        return new(fid, module, kind, risk, signals)
    if op == "init":
        p = readfile(inside(root, ".spec/project.json"))
        file = inside(root, REG)
        require(not file.exists(), "registry exists")
        db = dict(
            version="1.0",
            scope=p["scope"],
            project=p["id"],
            environment=p["environment"],
            features={},
            standards={},
        )
        save(file, db)
        return db
    if op == "add":
        fid, module, kind, risk, *signals = args
        db = readfile(inside(root, REG))
        graph(db)
        require(fid not in db["features"], "feature already exists")
        db["features"][fid] = new(fid, module, kind, risk, signals)
        graph(db)
        save(inside(root, REG), db)
        return db["features"][fid]
    db, rows = workspace(root)
    if op == "archive":
        dest = inside(root, ".spec/feature-history/" + digest(db) + ".json")
        if dest.exists():
            require(readfile(dest) == db, "archive changed")
        else:
            save(dest, db)
        return dict(archive=str(dest), digest=digest(db))
    if op == "history":
        directory = inside(root, ".spec/feature-history")
        entries = []
        for path in sorted(directory.glob("*.json")):
            old = readfile(inside(root, path.relative_to(root)))
            require(digest(old) == path.stem, "archive digest mismatch")
            entries.append(
                dict(
                    archive=path.name,
                    versions={k: v["version"] for k, v in old["features"].items()},
                )
            )
        return entries
    if op == "list":
        return {
            k: {
                j: v[j]
                for j in ("module", "parent", "kind", "version", "depends", "risk")
            }
            for k, v in db["features"].items()
        }
    if op == "impact":
        old = readfile(args[0])
        require(
            all(old[k] == db[k] for k in ("project", "scope", "environment")),
            "different workspaces",
        )
        prev = compute(old)
        changes = {}
        for k in sorted(prev.keys() | rows.keys()):
            a = prev.get(k)
            b = rows.get(k)
            if not a or not b:
                changes[k] = dict(status="ADDED" if b else "REMOVED")
                continue
            x, y = flat(a), flat(b)
            if (
                a["digests"] != b["digests"]
                or a["issues"] != b["issues"]
                or a["seals"] != b["seals"]
            ):
                changes[k] = dict(
                    before=a["digests"],
                    after=b["digests"],
                    changed=[
                        n
                        for n in sorted(x.keys() | y.keys())
                        if n not in x or n not in y or encoded(x[n]) != encoded(y[n])
                    ],
                    recheck=[
                        phase
                        for phase in ["2", "3"]
                        if a["digests"][phase] != b["digests"][phase]
                    ],
                    issues=b["issues"],
                )
        return changes
    fid = ident(args[0])
    r = rows[fid]
    problems, names = checkset(rows, fid)
    if op == "plan":
        return r["plan"]
    if op == "show":
        return {k: v for k, v in r.items() if k != "snapshots"}
    if op == "context":
        b = BIND[args[1]]
        guidance = {}
        if inside(root, ".spec/engineering.json").exists():
            from .engineering import disclose

            guidance["engineering"] = disclose(root, fid, args[1])
        return dict(
            feature=fid,
            binding=b,
            **guidance,
            digests=r["digests"],
            groups={k: r["groups"][k] for k in b["focus"] if k in r["groups"]},
            blockers=problems,
        )
    if op == "check":
        states = {
            k: ("NOT_APPLICABLE" if not v["fields"] else "DRAFT_COMPLETE")
            for k, v in r["plan"].items()
        }
        for issue in r["issues"]:
            states[issue["path"].split(".")[0]] = issue["status"]
        return dict(
            states=states,
            status="BLOCKED" if problems else "DRAFT_COMPLETE",
            issues=problems,
            digests=r["digests"],
            dependencies=names,
        )
    if op == "snapshot":
        key = args[1]
        require(key in ("2", "3"), "phase 2 or 3")
        require(not checkset(rows, fid, int(key))[0], "incomplete draft")
        return dict(digest=r["digests"][key], snapshot=r["snapshots"][key])
    if op == "gate":
        phase = int(args[3]) if len(args) > 3 else 3
        require(phase in (2, 3), "phase")
        l = Ledger(args[1], args[2], db["scope"])
        with closing(l.db):
            return gate(l, rows, fid, phase)
    require(not problems, "incomplete draft")
    if op == "rules":
        out = []
        for kind, k, j in [
            ("rule", "rules", "rules"),
            ("acceptance", "acceptance", "criteria"),
        ]:
            for key, statement in r["groups"][k][j].items():
                entry = dict(
                    id=fid + "." + kind + "." + key,
                    kind=kind,
                    text=statement,
                    skill="sdlc-implementation",
                    check=fid + "." + kind + "." + key,
                )
                validate(load(BASE / "shared/reporting/rule-format.json"), entry)
                out.append(entry)
        return out
    if op == "trace":
        return trace(r)
    if op == "report":
        result = report(root, fid, r, readfile(args[1]))
        if inside(root, ".spec/engineering.json").exists():
            from .engineering import assess

            try:
                result["engineering"] = assess(root, fid)
            except Exception as e:
                result["engineering"] = dict(status="BLOCKED", reason=str(e))
                result["status"] = "BLOCKED"
        return result
    raise ValueError("unknown feature command")
