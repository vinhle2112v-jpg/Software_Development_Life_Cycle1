"""Strict SQLite length profile. Never execute SQL supplied in a mapping."""

import re
import sqlite3
from .features import require


def check_mapping(item, rules):
    column = item["name"].split(".")[-1]
    limit = rules["maxLength"]
    require(
        re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", column)
        and rules.get("unit") == "unicode-codepoints"
        and rules["type"] == "string"
        and item["physicalType"].upper() == "TEXT"
        and type(limit) == int
        and 0 <= limit <= 1000000,
        "NOT_VERIFIED: unsupported mapping profile",
    )
    expected = f"CHECK length({column}) <= {limit}" + (
        "" if rules["nullable"] else ", NOT NULL"
    )
    require(item["mapping"] == expected, "mapping mismatch: expected " + expected)
    connection = sqlite3.connect(":memory:")
    try:
        constraint = "" if rules["nullable"] else "NOT NULL"
        connection.execute(
            f'CREATE TABLE probe ("{column}" TEXT {constraint} CHECK(length("{column}") <= {limit}))'
        )
        for value, expected_ok in [
            ("ộ" * limit, True),
            ("ộ" * (limit + 1), False),
            (None, rules["nullable"]),
        ]:
            try:
                connection.execute("INSERT INTO probe VALUES (?)", (value,))
                ok = True
            except sqlite3.IntegrityError:
                ok = False
            require(ok == expected_ok, "SQLite boundary failed")
    finally:
        connection.close()


def verify_database(path, field, rules, basis):
    """Probe an isolated copy of an offline SQLite sandbox, not a production DB."""
    from .features import sha

    require(
        path.is_file() and path.stat().st_size <= 32 * 1024 * 1024,
        "missing or oversized SQLite fixture",
    )
    require(re.fullmatch(r"[A-Za-z_]\w*\.[A-Za-z_]\w*", field), "expected table.column")
    table, column = field.split(".")
    limit = rules["maxLength"]
    require(
        rules["unit"] == "unicode-codepoints"
        and rules["type"] == "string"
        and type(limit) == int
        and 0 <= limit <= 1000000,
        "NOT_VERIFIED: unsupported rules",
    )
    raw = path.read_bytes()
    require(
        raw[:16] == b"SQLite format 3\0" and raw[18:20] == b"\1\1",
        "NOT_VERIFIED: need closed SQLite snapshot without WAL",
    )
    db = sqlite3.connect(":memory:")
    try:
        require(hasattr(db, "deserialize"), "NOT_VERIFIED: need SQLite deserialize")
        db.deserialize(raw)
        db.execute("PRAGMA trusted_schema=OFF")
        require(
            not db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='trigger'"
            ).fetchone(),
            "NOT_VERIFIED: triggers",
        )
        cols = db.execute(f'PRAGMA table_info("{table}")').fetchall()
        require(
            any(
                c[1] == column
                and c[2].upper() == "TEXT"
                and bool(c[3]) == (not rules["nullable"])
                for c in cols
            ),
            "physical column mismatch",
        )
        for n, allowed in [
            (limit, True),
            (limit + 1, False),
            (None, rules["nullable"]),
        ]:
            db.execute("SAVEPOINT boundary")
            try:
                result = db.execute(
                    f'INSERT INTO "{table}" ("{column}") VALUES (?)',
                    (None if n is None else "ộ" * n,),
                )
                require(result.rowcount == 1, "NOT_VERIFIED: insert ignored")
                accepted = True
            except sqlite3.IntegrityError as err:
                require(
                    getattr(err, "sqlite_errorname", "")
                    == (
                        "SQLITE_CONSTRAINT_NOTNULL"
                        if n is None
                        else "SQLITE_CONSTRAINT_CHECK"
                    ),
                    "NOT_VERIFIED: unrelated constraint",
                )
                accepted = False
            finally:
                db.execute("ROLLBACK TO boundary")
                db.execute("RELEASE boundary")
            require(accepted == allowed, "physical length or null mismatch")
        return dict(
            status="BOUNDARIES_MATCHED",
            field=field,
            sha256=sha(raw),
            basis=basis,
            limit=limit,
        )
    except sqlite3.Error as err:
        raise ValueError("NOT_VERIFIED: SQLite snapshot") from err
    finally:
        db.close()
