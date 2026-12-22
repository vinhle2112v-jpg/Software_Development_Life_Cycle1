"""Read-only knowledge, content pins and traceable engineering decisions."""

from .features import *
from . import backend, frontend, database, security, packs
from datetime import date, datetime, timezone
from urllib.parse import urlparse

K = BASE / "engineering"
PROFILE = ".spec/engineering.json"
INDEX = load(K / "registry/index.json")
DOM = load(K / "registry/domains.json")
LINK = load(K / "registry/bindings.json")
TYPES = load(K / "registry/types.json")


def verify(name, value):
    validate(load(K / "contracts" / (name + ".schema.json")), value)
    return value


def today():
    return datetime.now(timezone.utc).date()


def semver(v):
    require(
        re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", v),
        "exact major.minor.patch required",
    )


def inspect_resource(r, external):
    verify("knowledge", r)
    ident(r["id"])
    semver(r["version"])
    require(
        r["domain"] in DOM and set(r["groups"]) <= C.keys(), "invalid domain or groups"
    )
    require(
        len(set(r["decision"]["options"])) >= 2
        and all(r["practice"].values())
        and r["references"],
        "incomplete guidance",
    )
    require(r["permissions"] == ["read"], "read-only data required")
    for v in r["stack"].values():
        semver(v)
    if external:
        src = urlparse(r["source"])
        require(
            src.scheme == "https"
            and src.hostname
            and not src.username
            and not src.password
            and r["license"].strip().lower() not in ("unknown", "none", "internal"),
            "check origin and license",
        )
        require(
            date.fromisoformat(r["reviewed"]) <= today() and r["reviewer"].strip(),
            "review required",
        )
        require(
            date.fromisoformat(r["expires"]) > date.fromisoformat(r["reviewed"]),
            "invalid validity dates",
        )
    return r


def get_record(key, ext):
    if key in ext:
        return ext[key]
    r = readfile(K / "resources" / (ident(key) + ".json"))
    require(
        digest(r) == INDEX[key]["digest"]
        and all(
            r[k] == v
            for k, v in INDEX[key].items()
            if k not in ("digest", "file_sha256")
        ),
        "registry drift " + key,
    )
    return inspect_resource(r, False)


def audit():
    require(
        len(DOM) == 20
        and len(TYPES["resources"]) == 8
        and LINK.keys() == S.keys()
        and all(
            S[k]["engineering"] == v and set(v["domains"]) <= DOM.keys()
            for k, v in LINK.items()
        ),
        "invalid engineering bindings",
    )
    for k, row in INDEX.items():
        get_record(k, {})
        require(set(row["depends"]) <= INDEX.keys(), "broken dependency")
    return dict(
        engineering_domains=len(DOM),
        engineering_resources=len(INDEX),
        engineering_bindings=len(LINK),
        resource_types=len(TYPES["resources"]),
    )


def pack(file):
    require(Path(file).stat().st_size <= 2_000_000, "pack size limit")
    x = verify("technology-pack", readfile(file))
    ident(x["id"])
    semver(x["version"])
    keys = set(INDEX)
    require(0 < len(x["resources"]) <= 100, "invalid pack size")
    for r in x["resources"]:
        inspect_resource(r, True)
        require(r["id"] not in keys, "duplicate resource")
        keys.add(r["id"])
    return x


def profile(root, db):
    f = inside(root, PROFILE)
    p = (
        readfile(f)
        if f.exists()
        else dict(
            contract="1.0",
            project=db["project"],
            scope=db["scope"],
            environment=db["environment"],
            stack={},
            domains=[],
            packs={},
            required=[],
            disabled=[],
            budget=4000,
            max_depth=6,
        )
    )
    verify("profile", p)
    require(
        all(p[k] == db[k] for k in ("project", "scope", "environment")),
        "profile mismatch",
    )
    require(set(p["domains"]) <= DOM.keys(), "unknown domain")
    for v in p["stack"].values():
        semver(v)
    return p


def store_pack(root, file, pin):
    x = pack(file)
    require(pin == digest(x), "pack digest mismatch")
    path = inside(root, ".spec/engineering/packs/" + pin + ".json")
    if path.exists():
        require(readfile(path) == x, "pack changed")
    else:
        save(path, x)
    return {"stored": pin, "activate_in_profile": {x["id"]: pin}}


def registry(root, p):
    ext = {}
    for pid, h in p["packs"].items():
        require(re.fullmatch("[a-f0-9]{64}", h), "bad pin")
        x = pack(inside(root, ".spec/engineering/packs/" + h + ".json"))
        require(pid == x["id"] and digest(x) == h, "pack changed")
        for r in x["resources"]:
            key = r["id"]
            require(key not in ext, "pack collision")
            ext[key] = r
    return ext


def route(root, fid, project=None):
    db, rows = workspace(root, project)
    f = db["features"][fid]
    row = rows[fid]
    p = profile(root, db)
    ext = registry(root, p)
    idx = {**INDEX, **ext}
    signals = set(f["signals"])
    groups = set(row["groups"])
    frontend_hits = frontend.selection(signals, row["groups"])
    database_hits = database.selection(signals, row["groups"])
    packs_config = packs.select(signals, row["groups"], p)
    security_hits = security.selection(signals, row["groups"])
    backend_hits = backend.selection(signals, row["groups"])
    errors = []
    skip = {}
    chosen = {}
    mandatory = set(p["required"])
    require(set(p["disabled"]) <= idx.keys(), "unknown disabled id")

    def visit(k, chain):
        if k in chain or len(chain) > p["max_depth"]:
            errors.append("dependency cycle/depth " + " > ".join(chain + [k]))
            return
        if k in chosen or k in skip:
            if k in skip and (chain or k in mandatory):
                errors.append("blocked dependency " + k)
            return
        if k not in idx:
            errors.append("missing " + k)
            return
        v = idx[k]
        reason = ""
        if k in p["disabled"]:
            reason = "DISABLED"
        elif v["signals"] and not signals.intersection(v["signals"]):
            reason = "INCOMPATIBLE"
        elif signals.intersection(v["exclude"]):
            reason = "EXCLUDED"
        elif any(p["stack"].get(t) != ver for t, ver in v["stack"].items()):
            reason = "INCOMPATIBLE"
        elif k in ext:
            if v["status"] != "APPROVED":
                reason = v["status"]
            elif date.fromisoformat(v["expires"]) <= today():
                reason = "STALE"
        if reason:
            skip[k] = reason
            if (
                k in mandatory
                or chain
                or (k in ext and reason not in ["EXCLUDED", "DISABLED", "INCOMPATIBLE"])
            ):
                errors.append(k + " " + reason)
            return
        if k not in ext:
            require(
                sha((K / "resources" / (ident(k) + ".json")).read_bytes())
                == v["file_sha256"],
                "resource file drift " + k,
            )
        for dep in v["depends"]:
            visit(dep, chain + [k])
        chosen[k] = dict(
            domain=v["domain"],
            version=v["version"],
            kind=v["kind"],
            digest=digest(v) if k in ext else v["digest"],
            origin="external" if k in ext else "bundle",
            depends=v["depends"],
            expires=v["expires"] if k in ext else "release-bound",
        )

    for k, v in sorted(idx.items()):
        if k in mandatory:
            continue
        if k in backend.CARDS:
            if k in backend_hits:
                visit(k, [])
            continue
        if k in packs.CARDS:
            if k in packs_config["selected"]:
                visit(k, [])
            continue
        if k in security.CARDS:
            if k in security_hits:
                visit(k, [])
            continue
        if k in database.CARDS:
            if k in database_hits:
                visit(k, [])
            continue
        if k in frontend.CARDS:
            if k in frontend_hits:
                visit(k, [])
            continue
        if (
            k == "backend-guide"
            and not groups.intersection(
                {"api", "data", "transaction", "quota", "events", "dependencies"}
            )
            and "backend" not in p["domains"]
        ):
            continue
        if DOM[v["domain"]]["explicit"] and v["domain"] not in p["domains"]:
            continue
        if v["signals"] and not signals.intersection(v["signals"]):
            continue
        if groups.intersection(v["groups"]) or (
            not v["groups"] and (v["signals"] or v["domain"] in p["domains"])
        ):
            visit(k, [])
    for k in sorted(mandatory):
        visit(k, [])
    for k in chosen:
        for clash in set(idx[k]["conflicts"]) & chosen.keys():
            errors.append("conflict " + k + " " + clash)
    errors += ["inactive " + k for k in chosen if k in skip]
    heights = {}
    for k in chosen:
        heights[k] = max([0] + [1 + heights.get(t, 0) for t in chosen[k]["depends"]])
        if heights[k] > p["max_depth"]:
            errors.append("depth limit " + k)
    for k in list(chosen):
        if any(dep not in chosen for dep in idx[k]["depends"]):
            errors.append("unresolved " + k)
    from .artifacts import index

    artifacts = index(root, db, fid)
    backend_config = backend.options(
        {
            k: backend_hits.get(k, ["dependency or policy"])
            for k in chosen
            if k in backend.CARDS
        },
        row["groups"],
        p.get("backend_review", False),
    )
    if p.get("backend_review", False):
        errors.extend(
            "disabled backend review " + k for k in backend_hits if k not in chosen
        )
    if packs_config["required"] and packs_config["selected"].keys() - chosen.keys():
        errors.append("missing specialty topic")
    security_config = security.options(
        {k: security_hits.get(k, ["policy"]) for k in chosen if k in security.CARDS},
        row["groups"],
        p.get("security_review", False),
        root,
        fid,
        f,
        db["environment"],
    )
    if security_config["required"] and (
        security_hits.keys() - chosen.keys()
        or security_config["cross"]["status"] != "MATCHED"
    ):
        errors.append("security policy or cross-pack blocked")
    database_config = database.options(
        {
            k: database_hits.get(k, ["dependency or policy"])
            for k in chosen
            if k in database.CARDS
        },
        row["groups"],
        p.get("database_review", False),
        root,
        fid,
    )
    if p.get("database_review", False):
        errors.extend(
            "disabled database review " + k for k in database_hits if k not in chosen
        )
    if database_config.get("cross", {}).get("status") == "BLOCKED":
        errors.append("cross-pack validation blocked")
    frontend_config = frontend.options(
        {
            k: frontend_hits.get(k, ["dependency or policy"])
            for k in chosen
            if k in frontend.CARDS
        },
        row["groups"],
        p.get("frontend_review", False),
    )
    if p.get("frontend_review", False):
        errors.extend(
            "disabled frontend review " + k for k in frontend_hits if k not in chosen
        )
    feature = row["digests"]["3"]
    basis = digest(
        [
            V,
            fid,
            feature,
            artifacts,
            p,
            chosen,
            backend_config,
            digest(backend.CARDS),
            packs_config,
            security_config,
            database_config,
            digest([database.CARDS, database.REVIEW, database.MAP, database.ENTITIES]),
            frontend_config,
            digest(frontend.CARDS),
        ]
    )
    return (
        dict(
            feature=fid,
            feature_digest=feature,
            artifacts=artifacts,
            backend=backend_config,
            packs=packs_config,
            security=security_config,
            database=database_config,
            frontend=frontend_config,
            basis=basis,
            resources=chosen,
            skipped=skip,
            blockers=sorted(set(errors)),
            status="BLOCKED" if errors else "ROUTED",
        ),
        p,
        ext,
    )


def disclose(root, fid, skill, level=None):
    plan, p, ext = route(root, fid)
    b = LINK[skill]
    level = b["level"] if level is None else int(level)
    require(0 <= level <= 4, "L0 to L4")
    chosen = plan["resources"]
    selected = set()

    def include(key):
        if key in selected or key not in chosen:
            return
        selected.add(key)
        for dep in chosen[key]["depends"]:
            include(dep)

    for k, row in chosen.items():
        if (
            skill == "sdlc"
            or k in b["backend"]
            or k in b["security"]
            or k in b["specialties"]
            or k in b["database"]
            or k in b["frontend"]
            or row["domain"] in b["domains"]
            or k in p["required"]
            or set(BIND[skill]["focus"]) & set(ext.get(k, INDEX.get(k))["groups"])
        ):
            include(k)
    out = {}
    deferred = []
    if not plan["blockers"]:
        for k in sorted(
            chosen,
            key=lambda x: (
                2
                if x in packs.CARDS
                else x in security.CARDS
                or x in database.CARDS
                or x in backend.CARDS
                or x in frontend.CARDS
            ),
        ):
            if k not in selected:
                continue
            record = chosen[k].copy()
            if level:
                r = get_record(k, ext)
                for field in ["summary", "decision", "practice", "references"][:level]:
                    record[field] = r[field]
            if len(encoded({**out, k: record})) > p["budget"] * 3 or any(
                dep not in out for dep in record["depends"]
            ):
                deferred.append(k)
            else:
                out[k] = record
    return dict(
        feature=fid,
        skill=skill,
        basis=plan["basis"],
        level=level,
        items=out,
        estimated_tokens=(len(encoded(out)) + 2) // 3,
        deferred=deferred,
        blockers=plan["blockers"],
        status="BLOCKED" if plan["blockers"] else "PARTIAL" if deferred else "READY",
    )


def check_decision(plan, d):
    verify("decision", d)
    if plan["backend"]["required"] or "backend" in d:
        require("backend" in d, "missing backend review")
        backend.check(plan, d["backend"])
    if plan["packs"]["required"] or "packs" in d:
        require("packs" in d, "missing packs review")
        packs.check(plan, d["packs"])
    if plan["security"]["required"] or "security" in d:
        require("security" in d, "missing security review")
        security.check(plan, d["security"])
    if plan["database"]["required"] or "database" in d:
        require("database" in d, "missing database review")
        database.check(plan, d["database"])
    if plan["frontend"]["required"] or "frontend" in d:
        require("frontend" in d, "missing frontend review")
        frontend.check(plan, d["frontend"])
    ident(d["id"])
    require(
        d["feature"] == plan["feature"]
        and d["basis"] == plan["basis"]
        and not plan["blockers"],
        "stale or blocked route",
    )
    require(date.fromisoformat(d["review_by"]) > today(), "STALE decision")
    require(
        d["evidence"]
        and nonempty(d)
        and set(d["resources"]) == plan["resources"].keys(),
        "decision requires evidence and full resource inventory",
    )
    choices = [row["option"] for row in d["alternatives"]]
    require(
        2 <= len(choices) == len(set(choices))
        and all("|" not in x for x in choices)
        and len("|".join(choices)) <= 512,
        "compare distinct options",
    )
    require(d["simplest"] in choices and d["selected"] in choices, "unlisted choice")
    if d["selected"] != d["simplest"]:
        require(
            d["why_not_simplest"].strip().lower() not in ("n/a", "na", "none", "-"),
            "justify complexity",
        )
    return dict(
        op="decision",
        id=d["id"],
        alternatives="|".join(choices),
        selected=d["selected"],
        rationale=d["why"],
        source=digest(d),
    )


def decision_path(root, h):
    require(re.fullmatch("[a-f0-9]{64}", h), "bad decision pin")
    return inside(root, ".spec/engineering/decisions/" + h + ".json")


def binding_path(root, fid):
    return inside(root, ".spec/engineering/receipts/" + ident(fid) + ".json")


def verify_approval(l, event, ref):
    l.read()
    require(
        all(l.ref(event["id"], "decision")[k] == v for k, v in event.items())
        and l.live(event["id"]),
        "decision not current",
    )
    require(
        l.ref(ref, "approve")["target"] == event["id"] and l.live(ref),
        "approval invalid",
    )


def assess(root, fid, l=None, p=None):
    require(inside(root, PROFILE).is_file(), "engineering profile required")
    plan, _, ext = route(root, fid, p)
    ref = verify("receipt", readfile(binding_path(root, fid)))
    d = readfile(decision_path(root, ref["digest"]))
    e = check_decision(plan, d)
    require(
        ref["decision"] == e["id"] and ref["digest"] == e["source"], "decision drift"
    )
    if l:
        verify_approval(l, e, ref["approval"])
    return dict(
        **plan,
        backend_review=d.get("backend", {}),
        packs_review=d.get("packs", {}),
        security_review=d.get("security", {}).get("groups", {}),
        security_contracts=d.get("security", {}).get("contracts", {}),
        database_review=d.get("database", {}).get("groups", {}),
        data_contracts=d.get("database", {}).get("contracts", {}),
        frontend_review=d.get("frontend", {}),
        decision=e["id"],
        decision_digest=e["source"],
        approval=ref["approval"],
        choice=d["selected"],
        evidence=d["evidence"],
        review_by=d["review_by"],
        owner=d["owner"],
        review="LIVE" if l else "UNVERIFIED",
        sections={
            "RPT-08": d["why"],
            "RPT-10": d["evidence"],
            "RPT-12": d["revisit"],
            "RPT-13": list(plan["resources"]),
        },
    )


def protect_engineering(root, l, p, q):
    if not (
        l.p.get("engineering_required")
        or q.get("engineering_digest")
        or inside(root, PROFILE).exists()
    ):
        return
    info = assess(root, ident(q.get("feature", "")), l, p)
    require(
        q.get("engineering_digest") == info["decision_digest"],
        "engineering decision pin missing or changed",
    )
    l.engineering = info


def cli_knowledge(root, op, *a):
    if op == "domains":
        return DOM
    if op == "map-skill":
        source, doc, pin = a
        source = Path(source)
        require(
            source.name == "SKILL.md"
            and source.is_file()
            and source.stat().st_size <= 2000000,
            "expected local SKILL.md",
        )
        h = sha(source.read_bytes())
        require(pin == h, "source digest mismatch")
        x = pack(doc)
        require(
            len(x["resources"]) == 1 and x["resources"][0]["kind"] == "technical-skill",
            "review one technical skill at a time",
        )
        r = x["resources"][0]
        r["references"].append("source-sha256:" + h)
        r["status"] = "DRAFT"
        return x
    if op == "compare":
        first, second = map(pack, a)
        require(first["id"] == second["id"], "pack id mismatch")
        left, right = [
            {r["id"]: digest(r) for r in x["resources"]} for x in (first, second)
        ]
        return dict(
            before=digest(first),
            after=digest(second),
            added=sorted(right.keys() - left.keys()),
            removed=sorted(left.keys() - right.keys()),
            changed=sorted(
                k for k in left.keys() & right.keys() if left[k] != right[k]
            ),
        )

    if op == "index":
        return INDEX
    if op == "inspect":
        x = pack(a[0])
        return dict(
            id=x["id"],
            version=x["version"],
            digest=digest(x),
            resources=[
                {
                    k: r[k]
                    for k in (
                        "id",
                        "version",
                        "source",
                        "reviewer",
                        "license",
                        "status",
                        "expires",
                        "permissions",
                        "stack",
                        "depends",
                    )
                }
                for r in x["resources"]
            ],
        )
    if op == "install":
        return store_pack(root, *a)
    db, _ = workspace(root)
    if op == "init":
        path = inside(root, PROFILE)
        require(not path.exists(), "profile exists")
        p = profile(root, db)
        save(path, p)
        return p
    fid = ident(a[0])
    if op == "context":
        return disclose(root, *a)
    plan, p, ext = route(root, fid)
    if op == "route":
        return plan
    if op == "read":
        require(
            a[1] in plan["resources"] and not plan["blockers"], "not in active route"
        )
        return get_record(a[1], ext)
    if op == "template":
        return dict(
            contract="1.0",
            id="ADR-" + fid[:49],
            feature=fid,
            basis=plan["basis"],
            problem="",
            evidence=[],
            alternatives=[
                dict(option="", benefit="", cost="", risk="", operations="")
                for _ in range(2)
            ],
            selected="",
            simplest="",
            why="",
            why_not_simplest="",
            revisit="",
            owner="",
            review_by="",
            resources=list(plan["resources"]),
            **(
                {"frontend": frontend.rows(plan)}
                if plan["frontend"]["required"]
                else {}
            ),
            **(
                {"database": database.rows(plan)}
                if plan["database"]["required"]
                else {}
            ),
            **(
                {"security": security.rows(plan)}
                if plan["security"]["required"]
                else {}
            ),
            **({"packs": packs.rows(plan)} if plan["packs"]["required"] else {}),
            **({"backend": backend.rows(plan)} if plan["backend"]["required"] else {}),
        )
    if op == "check":
        return check_decision(plan, readfile(a[1]))
    if op == "report" and len(a) == 1:
        return assess(root, fid)
    require(op in ["record", "bind", "gate", "report"], "unknown engineering operation")
    l = Ledger(a[1], a[2], db["scope"])
    with closing(l.db):
        if op == "record":
            d = readfile(a[3])
            event = check_decision(plan, d)
            path = decision_path(root, event["source"])
            if path.exists():
                require(readfile(path) == d, "archive mismatch")
            else:
                save(path, d)
            l.apply(event)
            return event
        if op == "bind":
            pin, approval = a[3:]
            d = readfile(decision_path(root, pin))
            event = check_decision(plan, d)
            require(event["source"] == pin, "decision changed")
            verify_approval(l, event, approval)
            save(
                binding_path(root, fid),
                dict(contract="1.0", decision=d["id"], approval=approval, digest=pin),
            )
        info = assess(root, fid, l)
        if op == "gate":
            gate(l, workspace(root)[1], fid)
        return info
