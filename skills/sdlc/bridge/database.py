"""Data review and cross-pack projections. No database credentials or remote access."""

from .features import (
    BASE,
    C,
    S,
    load,
    inside,
    readfile,
    require,
    validate,
    nonempty,
    digest,
    sha,
    ident,
)
from . import backend

B = BASE / "engineering/database"
CARDS = load(B / "catalog.json")
REVIEW = load(B / "review.schema.json")
CONTRACTS = REVIEW["properties"]["contracts"]["properties"]
MAP = load(B / "map.schema.json")
ENTITIES = load(B / "entities.schema.json")
LAYERS = {"database", "backend", "frontend"}


def assess_pack(index):
    require(
        set(CARDS) == {"db-%02d" % n for n in range(1, 31)}
        and len(CONTRACTS) == 16
        and set(CONTRACTS) == {c["contract"] for c in CARDS.values()},
        "incomplete database registry",
    )
    for k, c in CARDS.items():
        require(
            c["owner"] in S
            and set(c["groups"]) <= C.keys()
            and index[k]["title"] == c["title"]
            and c["fields"]
            and (B / (k + ".md")).is_file(),
            "bad group " + k,
        )
    for name, s in CONTRACTS.items():
        require(
            load(B / "contracts" / (name + ".schema.json")) == s["items"],
            "contract drift " + name,
        )
    return dict(database_groups=30, data_contracts=16)


def selection(raw, values):
    s = set(raw) | set(values)
    if not s & {
        "data",
        "storage",
        "database",
        "migration",
        "pipeline",
        "cdc",
        "orm",
        "shard",
        "replica",
    }:
        return {}
    s.update(["all", "storage"])
    if "personal" in s:
        s.add("pii")
    return {
        k: sorted(s.intersection(c["signals"]))
        for k, c in CARDS.items()
        if s.intersection(c["signals"])
    }


def cross(entities, maps):
    require(
        type(entities) == dict and nonempty(entities),
        "define data.entities as a field map",
    )
    validate(ENTITIES, entities)
    need = {}
    for field, e in entities.items():
        ident(field)
        layers = e["layers"]
        r = e["rules"]
        require(
            "database" in layers and len(set(layers)) == len(layers),
            "database layer required, no duplicates",
        )
        if "scale" in r:
            require(
                r["type"] == "decimal" and r["scale"] <= r.get("precision", -1),
                "invalid decimal scale",
            )
        if "maxLength" in r:
            require(
                "unit" in r and r["type"] in ("string", "binary", "array"),
                "length needs unit and sized type",
            )
        require(
            r.get("minimum", -(10**12)) <= r.get("maximum", 10**12), "invalid range"
        )
        if "enum" in r:
            require(len(set(r["enum"])) == len(r["enum"]), "duplicate enum")
        for l in layers:
            need.setdefault(l, {})[field] = r
    require(type(maps) == dict and maps.keys() <= LAYERS, "unknown layer")
    issues = []
    for l in sorted(need.keys() | maps.keys()):
        spec = need.get(l, {})
        actual = maps.get(l, {})
        if l in maps:
            validate(MAP, actual)
            require(nonempty(actual), "empty projection " + l)
        for key in sorted(spec.keys() | actual.keys()):
            a = spec.get(key, {})
            b = actual.get(key, {})
            for prop in sorted(a.keys() | b.keys()):
                if a.get(prop) != b.get(prop):
                    issues.append(
                        dict(
                            layer=l,
                            field=key,
                            property=prop,
                            expected=a.get(prop),
                            actual=b.get(prop),
                            severity="BLOCKER",
                        )
                    )
    return dict(
        status="BLOCKED" if issues else "MATCHED",
        issues=issues,
        digest=digest([entities, maps]),
        layers=sorted(need),
        fields=sorted(entities),
        rules={k: v["rules"] for k, v in entities.items()},
    )


def project_cross(root, fid, values):
    maps = {}
    for layer in sorted(LAYERS):
        path = inside(root, ".spec/data-maps/" + ident(fid) + "/" + layer + ".json")
        if path.is_file():
            maps[layer] = readfile(path)
    return cross(values.get("data", {}).get("entities"), maps)


def options(selected, values, enabled, root, fid):
    out = dict(
        selected=selected,
        required=bool(enabled and selected),
        contracts=sorted({CARDS[k]["contract"] for k in selected}),
    )
    if out["required"]:
        retention = values.get("data", {}).get("retention")
        if type(retention) == str:
            out["retention"] = retention
        try:
            out["cross"] = project_cross(root, fid, values)
        except (ValueError, TypeError, OSError, KeyError) as e:
            out["cross"] = dict(status="BLOCKED", issues=[str(e)])
    return out


def rows(plan):
    p = plan["database"]
    contracts = {}
    for name in p["contracts"]:
        items = []
        for key in (p.get("cross", {}).get("fields", []) if name == "field" else [""]):
            row = {
                k: s.get("const", None if s.get("type") == "integer" else "")
                for k, s in CONTRACTS[name]["items"]["properties"].items()
            }
            if key:
                row["name"] = key
            if name == "lifecycle":
                row["retention"] = p.get("retention", "")
            items.append(row)
        contracts[name] = items
    return dict(
        groups={
            k: dict(
                action="APPLY",
                reason="",
                parameters=dict.fromkeys(CARDS[k]["fields"], ""),
                test="",
            )
            for k in p["selected"]
        },
        contracts=contracts,
        crossDigest=p.get("cross", {}).get("digest", ""),
    )


def check(plan, review):
    p = plan["database"]
    require(
        p["required"] and not plan["blockers"] and p["cross"]["status"] == "MATCHED",
        "enable database_review and resolve cross-pack blockers",
    )
    validate(REVIEW, review)
    require(
        nonempty(review) and review["crossDigest"] == p["cross"]["digest"],
        "stale or empty data review",
    )
    groups = review["groups"]
    contracts = review["contracts"]
    require(groups.keys() == p["selected"].keys(), "database review coverage")
    used = set()
    for k, row in groups.items():
        c = CARDS[k]
        params = row["parameters"]
        if row["action"] == "EXCLUDE":
            require(
                k not in ("db-01", "db-02", "db-04", "db-06", "db-10", "db-22")
                and params == {"exception": row["reason"]}
                and row["test"] == "EXCLUDED",
                "unjustified or prohibited exclusion " + k,
            )
            continue
        require(
            row["test"] != "EXCLUDED" and params.keys() == set(c["fields"]),
            "invalid parameters " + k,
        )
        used.add(c["contract"])
    require(contracts.keys() == used, "missing or unused contract")
    ids = set()
    for name, items in contracts.items():
        for item in items:
            key = ident(item["id"])
            require(key not in ids, "duplicate contract id")
            ids.add(key)
            from .artifacts import resolve

            resolve(plan, "requirement", item["requirement"])
            if name == "field":
                rules = p["cross"]["rules"].get(item["name"], {})
                if "maxLength" in rules:
                    from .physical import check_mapping

                    check_mapping(item, rules)
        if name == "lifecycle" and "retention" in p:
            require(
                any(item["retention"] == p["retention"] for item in items),
                "retention mismatch",
            )
        if name == "field":
            require(
                sorted(i["name"] for i in items) == p["cross"]["fields"],
                "field coverage",
            )
        for k, r in groups.items():
            if CARDS[k]["contract"] == name and r["action"] == "APPLY":
                params = r["parameters"]
                if k == "db-01":
                    params = dict(
                        engine=params["engine"], engineVersion=params["version"]
                    )
                require(
                    any(
                        all(
                            str(item[key]) == params[key]
                            for key in item.keys() & params.keys()
                        )
                        for item in items
                    ),
                    "contract parameter mismatch " + k,
                )
    return dict(
        status="REVIEW_REQUIRED",
        basis=plan["basis"],
        digest=digest(review),
        contracts=len(ids),
        cross=p["cross"]["status"],
    )


def results(root, info, doc, revision):
    return backend.verify_evidence(root, info, doc, revision, "database", B)


def cli(root, op, *args):
    from .engineering import route, assess

    if op == "catalog":
        return CARDS
    if op == "contracts":
        return CONTRACTS
    if op == "contract":
        return CONTRACTS[args[0]]["items"]
    if op == "guide":
        k = args[0].lower()
        require(k in CARDS, "unknown database group")
        return (B / (k + ".md")).read_text(encoding="utf-8")
    if op == "compare":
        return cross(readfile(args[0]), readfile(args[1]))
    fid = ident(args[0])
    plan, _, _ = route(root, fid)
    if op == "plan":
        return dict(
            **plan["database"],
            status=plan["status"],
            blockers=plan["blockers"],
            basis=plan["basis"],
        )
    if op == "template":
        return rows(plan)
    if op == "check":
        return check(plan, readfile(args[1]))
    if op == "report":
        return dict(
            results(root, assess(root, fid), readfile(args[1]), args[2]),
            approval="UNVERIFIED",
        )
    raise ValueError("unknown database command")
