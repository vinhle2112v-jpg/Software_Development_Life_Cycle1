"""Versioned inline source records. No automatic creation from proposed reviews."""

from .features import inside, readfile, ident, require, digest, sha


def index(root, db, fid):
    path = inside(root, ".spec/trace/" + ident(fid) + ".json")
    if not path.is_file():
        return {}
    source = readfile(path)
    feature = db["features"][fid]
    require(
        isinstance(source, dict)
        and all(
            source.get(k) == v
            for k, v in {
                "project": db["project"],
                "scope": db["scope"],
                "feature": fid,
                "version": feature["version"],
            }.items()
        ),
        "stale artifact scope or version",
    )
    records = source.get("records")
    require(isinstance(records, dict), "invalid trace records")
    result = {}
    for key, row in records.items():
        ident(key)
        require(
            isinstance(row, dict)
            and row.get("kind") in ("task", "test", "requirement", "evidence")
            and isinstance(row.get("body"), str)
            and row["body"].strip(),
            "invalid artifact " + key,
        )
        if row["kind"] == "evidence":
            require(isinstance(row.get("file"), str), "missing evidence path")
            file = inside(root, row["file"])
            require(
                file.is_file()
                and 0 < file.stat().st_size <= 16777216
                and sha(file.read_bytes()) == row.get("sha256"),
                "missing or stale evidence " + key,
            )
        result[key] = {"kind": row["kind"], "digest": digest(row)}
    return result


def resolve(plan, kind, key):
    require(
        plan["artifacts"].get(ident(key), {}).get("kind") == kind,
        "missing or incorrect " + kind + " artifact " + key,
    )
