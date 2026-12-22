"""Operator-only local backup, restore and integrity checks."""

import os, sqlite3, json, contextlib
from pathlib import Path
from .store import require, digest


def inspect_db(db):
    require(
        db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "database corrupt"
    )
    require(not db.execute("PRAGMA foreign_key_check").fetchone(), "broken references")
    issues = []
    for r in db.execute("SELECT job,output,checksum FROM receipts"):
        if digest(r[1]) != r[2]:
            issues.append(["receipt", r[0]])
    for r in db.execute("SELECT name,body,source,checksum FROM memory"):
        if digest([r[1], r[2]]) != r[3]:
            issues.append(["memory", r[0]])
    for r in db.execute("SELECT root,reserved,spent FROM project"):
        held = db.execute(
            """SELECT coalesce(sum(json_extract(spec,'$.tokens')),0) FROM job WHERE root=? AND state IN ('RUNNING','NEEDS_RECONCILIATION')""",
            (r[0],),
        ).fetchone()[0]
        spent = db.execute(
            "SELECT coalesce(sum(tokens),0) FROM receipts WHERE root=?", (r[0],)
        ).fetchone()[0]
        if (held, spent) != (r[1], r[2]):
            issues.append(["project balance", r[0]])
    for name, spent, reserved, cost, held in db.execute(
        "SELECT name,spent,reserved,cost,held FROM account"
    ):
        totals = db.execute(
            "SELECT coalesce(sum(spent),0),coalesce(sum(reserved),0) FROM project WHERE account=?",
            (name,),
        ).fetchone()
        charged = db.execute(
            "SELECT coalesce(sum(micro_usd),0) FROM receipts JOIN project USING(root) WHERE account=?",
            (name,),
        ).fetchone()[0]
        pending = db.execute(
            """SELECT coalesce(sum(json_extract(spec,'$.micro_usd')),0) FROM job JOIN project USING(root) WHERE account=? AND state IN ('RUNNING','NEEDS_RECONCILIATION')""",
            (name,),
        ).fetchone()[0]
        if (spent, reserved, cost, held) != (*totals, charged, pending):
            issues.append(["account balance", name])
    return dict(status="BLOCKED" if issues else "PASS", issues=issues)


def backup(db, root, target):
    path = Path(target).resolve()
    require(
        not path.is_relative_to(root) and not path.exists(),
        "use a new private backup outside project",
    )
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        with contextlib.closing(sqlite3.connect(path)) as dest:
            db.backup(dest)
            info = inspect_db(dest)
            require(info["status"] == "PASS", "broken backup")
            return info
    except Exception:
        path.unlink(missing_ok=True)
        raise


def restore(root, source):
    from .store import state_dir

    directory = state_dir(root)
    require(not any(directory.iterdir()), "restore into new empty SDLC_STATE_DIR only")
    with contextlib.closing(
        sqlite3.connect(
            Path(source).resolve(strict=True).as_uri() + "?mode=ro", uri=True
        )
    ) as db:
        require(
            db.execute("PRAGMA user_version").fetchone()[0] == 2,
            "use a matching backup",
        )
        backup(db, root, directory / "restore.tmp")
    with contextlib.closing(sqlite3.connect(directory / "restore.tmp")) as db, db:
        db.execute("UPDATE project SET stopped=1")
        db.execute("UPDATE job SET lease=0 WHERE state='RUNNING'")
        db.execute(
            "INSERT INTO events(at,root,reason) SELECT CAST(strftime('%s','now') AS INTEGER),root,'restore: verify external state before start' FROM project"
        )
    os.replace(directory / "restore.tmp", directory / "runtime.db")
    return dict(status="STOPPED", reconcile=True)
