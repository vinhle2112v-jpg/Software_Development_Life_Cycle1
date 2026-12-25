"""Declarative, offline security and privacy checks. No privileged operations."""

from .features import (
    BASE,
    load,
    readfile,
    inside,
    ident,
    require,
    nonempty,
    digest,
    validate,
    S,
    Ledger,
    closing,
    workspace,
    gate as feature_gate,
)
from . import backend
from datetime import datetime, timezone, date

B = BASE / "engineering/security"


def get(name):
    return load(B / (name + ".json"))


CARDS = get("catalog")
CONTRACTS = get("contracts")
CTRL = get("controls")
CP = get("cross")
REGS = {k: get(k) for k in ("mechanisms", "agent", "reports", "gates")}
REVIEW = get("review.schema")
PIN = digest([CARDS, CONTRACTS, CTRL, CP, REGS, REVIEW])


def assess_pack(index):
    require(
        [len(x) for x in [CARDS, CONTRACTS, CTRL, CP, *REGS.values()]]
        == [48, 24, 48, 16, 20, 12, 12, 7],
        "security registry size",
    )
    for k, c in CARDS.items():
        require(
            c["owner"] in S
            and index[k]["title"] == c["title"]
            and CTRL[c["control"]]["group"] == k
            and c["contract"] in CONTRACTS,
            "security registry " + k,
        )
    for k, c in CONTRACTS.items():
        require(
            c["schema"]
            == get("contracts/" + c["name"] + ".schema")
            == REVIEW["properties"]["contracts"]["properties"][k],
            "schema drift " + k,
        )
    return dict(
        security_groups=48,
        security_controls=48,
        security_contracts=24,
        security_cross_checks=16,
    )


def signals(raw, values):
    s = set(raw) | set(values) | {"all"}
    for triggers, targets in [
        ("frontend form seo pwa ui", "web"),
        ("database data", "storage"),
        ("credentials sso token mfa privileged session", "auth"),
        ("analytics external ai-processing", "third-party"),
        (
            "pii personal-data sensitive-data health minor location privacy consent",
            "personal",
        ),
        ("api web auth", "input"),
    ]:
        if s.intersection(triggers.split()):
            s.update(targets.split())
    return s


def selection(raw, values):
    s = signals(raw, values)
    return {
        k: sorted(s.intersection(c["signals"]))
        for k, c in CARDS.items()
        if s.intersection(c["signals"])
    }


def rank(s, risk):
    level = {"low": 1, "standard": 2, "high": 4}[risk]
    for i, flags in enumerate(
        [
            "public web",
            "auth personal storage api",
            "privileged multi-tenant sensitive-data minor health regulated cross-border",
            "critical finance",
        ],
        2,
    ):
        if s.intersection(flags.split()):
            level = max(level, i)
    return level


def template(s, risk, env):
    layers = (
        {"backend"} if s & {"auth", "api", "backend", "storage", "external"} else set()
    )
    if s & {"web", "ui", "mobile"}:
        layers.add("frontend")
    if "storage" in s:
        layers.add("database")
    if not layers:
        layers.add("backend")
    policies = {}
    for k, c in CP.items():
        if c["signal"] not in s:
            continue
        active = sorted(layers.intersection(c["layers"]))
        if not active:
            active = sorted(layers)
        policies[k] = dict(
            target=(
                env
                if k == "CP-15"
                else {
                    "PROHIBITED": False,
                    "REQUIRED": True,
                    "EVIDENCE_REQUIRED": True,
                }.get(c["mode"])
            ),
            layers=active,
        )
    return dict(
        owner="",
        assets=[],
        risk=rank(s, risk),
        treatment="",
        reviewBy="",
        sources=[],
        unresolved=[],
        exceptions=[],
        policy=policies,
    )


def compare(mode, target, value):
    if not nonempty(value) or not nonempty(target):
        return False
    if mode == "EXACT":
        return digest(target) == digest(value)
    if mode in ("AT_MOST", "AT_LEAST"):
        return (
            type(value) == type(target) == int
            and value >= 0
            and target >= 0
            and (value <= target if mode == "AT_MOST" else value >= target)
        )
    if mode in ("SUBSET", "COMPATIBLE"):
        return type(target) == list and (
            type(value) == list and all(v in target for v in value)
            if mode == "SUBSET"
            else value in target
        )
    if mode == "REQUIRED":
        return value is True
    if mode == "PROHIBITED":
        return value is False
    if mode in ("EVIDENCE_REQUIRED", "MANUAL_REVIEW"):
        return (
            type(value) == str
            and bool(value.strip())
            and (mode != "MANUAL_REVIEW" or value == target)
        )
    if mode == "CONDITIONAL":
        return (
            type(target) == dict
            and type(value) == dict
            and type(value.get("active")) == bool
            and value["active"] == target.get("active")
            and (
                not value["active"]
                or nonempty(target.get("expected"))
                and target["expected"] == value.get("actual")
            )
        )
    return False


def evaluate(root, fid, base, env):
    p = readfile(inside(root, ".spec/security/" + fid + ".json"))
    require(type(p) == dict and p.keys() == base.keys(), "profile shape")
    require(
        all(
            type(p[k]) == str and nonempty(p[k])
            for k in ("owner", "treatment", "reviewBy")
        ),
        "profile owner, treatment, reviewBy",
    )
    require(
        all(
            type(p[k]) == list and nonempty(p[k]) and all(type(v) == str for v in p[k])
            for k in ("sources", "assets")
        ),
        "record assets and sources",
    )
    require(
        type(p["risk"]) == int and base["risk"] <= p["risk"] <= 5, "risk below minimum"
    )
    require(p["unresolved"] == [] and type(p["exceptions"]) == list, "open questions")
    now = datetime.now(timezone.utc).date()
    require(date.fromisoformat(p["reviewBy"]) > now, "expired security profile")
    for e in p["exceptions"]:
        require(
            type(e) == dict
            and set(e)
            == {
                "owner",
                "control",
                "reason",
                "expires",
                "compensation",
                "approval",
                "task",
            }
            and nonempty(e)
            and e["control"] in CTRL
            and date.fromisoformat(e["expires"]) > now,
            "invalid exception",
        )
    policy = p["policy"]
    require(
        type(policy) == dict and policy.keys() == base["policy"].keys(),
        "cross scope changed",
    )
    issues = []
    observed = {}
    expected = {}
    for k, item in policy.items():
        spec = base["policy"][k]
        require(
            type(item) == dict
            and item.keys() == spec.keys()
            and item["layers"] == spec["layers"]
            and nonempty(item["target"]),
            "policy " + k,
        )
        target = item["target"]
        if spec["target"] is not None:
            require(digest(target) == digest(spec["target"]), "locked policy " + k)
        if k == "CP-03":
            require(type(target) == int and target > 0, "idle seconds")
        for layer in item["layers"]:
            expected.setdefault(layer, set()).add(k)
    from .artifacts import index

    artifacts = index(root, workspace(root)[0], fid)
    for layer, keys in expected.items():
        path = inside(root, ".spec/security-maps/" + fid + "/" + layer + ".json")
        data = readfile(path) if path.is_file() else {}
        require(type(data) == dict, "invalid map")
        observed[layer] = data
        for k in sorted(keys | data.keys()):
            if (
                k not in keys
                or (
                    k == "CP-16"
                    and (
                        type(data.get(k)) != str
                        or artifacts.get(data[k], {}).get("kind") != "evidence"
                    )
                )
                or not compare(CP[k]["mode"], policy[k]["target"], data.get(k))
            ):
                issues.append(
                    dict(
                        rule=k,
                        layer=layer,
                        field=CP.get(k, {}).get("field", "unexpected"),
                        severity="BLOCKER",
                    )
                )
    return dict(
        status="BLOCKED" if issues else "MATCHED",
        issues=issues,
        digest=digest([p, observed, artifacts]),
        profile=p,
        checks={k: CP[k]["field"] for k in policy},
    )


def options(selected, values, enabled, root, fid, f, env):
    s = signals(f["signals"], values)
    base = template(s, f["risk"], env)
    out = dict(
        selected=selected,
        required=enabled,
        minimumRisk=base["risk"],
        contracts=sorted({CARDS[k]["contract"] for k in selected}),
        inherited={},
        registry=PIN,
    )
    for key in ("purpose", "basis", "retention", "deletion"):
        v = values.get("privacy", {}).get(key)
        if type(v) == str:
            out["inherited"][key] = v
    if enabled:
        try:
            out["cross"] = evaluate(root, fid, base, env)
        except (TypeError, ValueError, OSError, KeyError) as e:
            out["cross"] = dict(status="BLOCKED", issues=[str(e)])
    return out


def rows(plan):
    p = plan["security"]
    contracts = {}
    for k in p["contracts"]:
        contracts[k] = {
            field: v.get("const", p["inherited"].get(field, ""))
            for field, v in CONTRACTS[k]["schema"]["properties"].items()
        }
    return dict(
        groups={
            k: dict(
                action="APPLY", control=CARDS[k]["control"], test="", reason="", task=""
            )
            for k in p["selected"]
        },
        contracts=contracts,
        securityDigest=p.get("cross", {}).get("digest", ""),
    )


def check(plan, d):
    p = plan["security"]
    validate(REVIEW, d)
    require(
        p["required"]
        and not plan["blockers"]
        and nonempty(d)
        and p["cross"]["status"] == "MATCHED"
        and d["securityDigest"] == p["cross"]["digest"],
        "security review stale or blocked",
    )
    require(
        d["groups"].keys() == p["selected"].keys()
        and d["contracts"].keys() == set(p["contracts"]),
        "security coverage",
    )
    for k, g in d["groups"].items():
        require(g["control"] == CARDS[k]["control"], "wrong control")
        from .artifacts import resolve

        resolve(plan, "test", g["test"])
        resolve(plan, "task", g["task"])
    ids = set()
    for k, c in d["contracts"].items():
        require(ident(c["id"]) not in ids, "duplicate security contract")
        ids.add(c["id"])
        resolve(plan, "requirement", c["requirement"])
        for field in c.keys() & p["inherited"].keys():
            require(c[field] == p["inherited"][field], "privacy mismatch " + field)
    if "SC-07" in d["contracts"] and "CP-03" in p["cross"]["profile"]["policy"]:
        require(
            d["contracts"]["SC-07"]["idleTimeout"]
            == str(p["cross"]["profile"]["policy"]["CP-03"]["target"]),
            "idle timeout mismatch",
        )
    return dict(status="REVIEW_REQUIRED", digest=digest(d), basis=plan["basis"])


def results(root, info, doc, revision):
    require(nonempty(doc), "empty security evidence")
    return backend.verify_evidence(root, info, doc, revision, "security", B)


def agent_check(doc):
    checks = doc.get("checks", {})
    require(
        set(doc) == {"actor", "revision", "checks"}
        and type(checks) == dict
        and checks.keys() == REGS["agent"].keys(),
        "agent scope",
    )
    ident(doc["actor"])
    ident(doc["revision"])
    failed = [
        k
        for k, r in checks.items()
        if type(r) != dict
        or r.get("allowed") is not True
        or type(r.get("evidence")) != str
        or not nonempty(r["evidence"])
    ]
    return dict(
        status="BLOCKED" if failed else "REVIEW_REQUIRED",
        failed=failed,
        digest=digest(doc),
    )


def reports(info, verdict):
    p = info["security"]
    c = p["cross"]
    v = c["profile"]
    d = info["security_contracts"]
    return {
        k: dict(title=REGS["reports"][k], data=value)
        for k, value in zip(
            REGS["reports"],
            [
                dict(owner=v["owner"], assets=v["assets"], reviewBy=v["reviewBy"]),
                dict(
                    risk=v["risk"], treatment=v["treatment"], exceptions=v["exceptions"]
                ),
                d["SC-04"],
                info["security_review"],
                {
                    k: d[k]
                    for k in d
                    if k in ("SC-05", "SC-06", "SC-07", "SC-08", "SC-09", "SC-10")
                },
                {k: d[k] for k in d if k in ("SC-13", "SC-14", "SC-15")},
                {
                    k: d[k]
                    for k in d
                    if k in ("SC-16", "SC-17", "SC-18", "SC-19", "SC-20")
                },
                dict(sources=v["sources"], assessment=d.get("SC-21", "NOT_APPLICABLE")),
                verdict["checks"],
                dict(status=c["status"], checks=c["checks"], digest=c["digest"]),
                dict(
                    technicalStatus=verdict["status"],
                    approval="UNVERIFIED",
                    revision=verdict["revision"],
                ),
                d["SC-24"],
            ],
        )
    }


def cli(root, op, *args):
    from .engineering import route, assess, disclose, decision_path

    if op in (
        "catalog",
        "controls",
        "contracts",
        "cross",
        "gates",
        "agent",
        "reports",
        "mechanisms",
    ):
        return get(op)
    if op == "agent-check":
        return agent_check(readfile(args[0]))
    if op == "guide":
        key = args[0].lower()
        require(key in CARDS, "unknown group")
        return (B / (key + ".md")).read_text(encoding="utf-8")
    if op == "contract":
        return next(
            v["schema"] for k, v in CONTRACTS.items() if args[0] in (k, v["name"])
        )
    fid = ident(args[0])
    db, features = workspace(root)
    f = db["features"][fid]
    if op == "profile":
        return template(
            signals(f["signals"], features[fid]["groups"]), f["risk"], db["environment"]
        )
    if op == "context":
        return disclose(root, fid, "sdlc-security-design", int(args[1]))
    plan = route(root, fid)[0]
    p = plan["security"]
    if op in (
        "plan",
        "risk",
        "applicability",
        "assessment",
        "inventory",
        "cross-check",
        "exceptions",
    ):
        if op == "applicability":
            return {k: p["selected"].get(k, "NOT_APPLICABLE") for k in CARDS}
        if op == "risk":
            return dict(
                minimum=p["minimumRisk"],
                actual=p.get("cross", {}).get("profile", {}).get("risk", "UNKNOWN"),
            )
        if op == "inventory":
            return p.get("cross", {}).get("profile", {}).get("assets", [])
        if op == "exceptions":
            return p.get("cross", {}).get("profile", {}).get("exceptions", [])
        if op == "cross-check":
            return p.get(
                "cross", dict(status="BLOCKED", issues=["enable security_review"])
            )
        return dict(
            **p, blockers=plan["blockers"], status=plan["status"], basis=plan["basis"]
        )
    if op == "template":
        return rows(plan)
    if op == "check":
        return check(plan, readfile(args[1]))
    if op in ("impact", "history"):
        history = []
        for file in sorted(inside(root, ".spec/engineering/decisions").glob("*.json")):
            d = readfile(inside(root, ".spec/engineering/decisions/" + file.name))
            require(digest(d) == file.stem, "changed archived decision")
            if d["feature"] == fid and "security" in d:
                history.append(
                    dict(
                        id=d["id"],
                        digest=file.stem,
                        basis=d["basis"],
                        reassess=d["basis"] != plan["basis"],
                        controls=list(d["security"]["groups"]),
                    )
                )
        return history
    if op == "gate":
        n = int(args[1])
        require(
            1 <= n <= 7 and p["required"] and not plan["blockers"],
            "security gate prerequisites",
        )
        if n >= 2:
            l = Ledger(args[2], args[3], db["scope"])
            with closing(l.db):
                feature_gate(l, features, fid, min(3, n))
                if n >= 3:
                    info = assess(root, fid, l)
                    if n >= 4:
                        require(
                            all(
                                r["task"] and r["test"]
                                for r in info["security_review"].values()
                            ),
                            "missing tasks",
                        )
                    if n >= 5:
                        doc = readfile(
                            inside(root, ".spec/security-results/" + fid + ".json")
                        )
                        require(
                            results(root, info, doc, args[4])["status"] == "MATCHED",
                            "evidence blocked",
                        )
                        if n >= 6:
                            require(
                                not p["cross"]["profile"]["unresolved"], "open issues"
                            )
                        if n == 7:
                            require(
                                nonempty(info["security_contracts"]["SC-24"]),
                                "missing follow-up",
                            )
        return dict(
            status="MATCHED", phase=n, scope="security only", releaseAuthorized=False
        )
    if op in ("verify", "report"):
        info = assess(root, fid)
        verdict = results(root, info, readfile(args[1]), args[2])
        if op == "report":
            verdict["reports"] = reports(info, verdict)
        return dict(verdict, approval="UNVERIFIED")
    raise ValueError("unknown security operation")
