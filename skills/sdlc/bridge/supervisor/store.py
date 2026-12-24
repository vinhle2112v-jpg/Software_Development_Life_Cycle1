"""Single-user local supervisor. Transactions serialize account reservations across projects."""

import os, json, sqlite3, time, hashlib
from contextlib import contextmanager
from pathlib import Path
from ..common import require, inside, ident, digest

DDL = """
CREATE TABLE IF NOT EXISTS account(
 name TEXT PRIMARY KEY, provider TEXT, model TEXT, adapter TEXT, fingerprint TEXT,
 cap INTEGER, spent INTEGER DEFAULT 0, reserved INTEGER DEFAULT 0,
 cost_cap INTEGER, cost INTEGER DEFAULT 0, held INTEGER DEFAULT 0,
 quota TEXT DEFAULT 'UNKNOWN', reset INTEGER DEFAULT 0, reason TEXT DEFAULT '',
 stopped INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS project(
 root TEXT PRIMARY KEY, account TEXT REFERENCES account(name), cap INTEGER,
 spent INTEGER DEFAULT 0,reserved INTEGER DEFAULT 0, stopped INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS job(
 root TEXT REFERENCES project(root), id TEXT, spec TEXT, basis TEXT, state TEXT,
 step INTEGER DEFAULT 0, attempts INTEGER DEFAULT 0, fence INTEGER DEFAULT 0,
 lease INTEGER DEFAULT 0, worker TEXT, wake INTEGER DEFAULT 0,
 PRIMARY KEY(root,id));
DROP INDEX IF EXISTS one_worker;
CREATE UNIQUE INDEX IF NOT EXISTS worker_slot ON job(root,coalesce(json_extract(spec,'$.assignment.name'),'')) WHERE state='RUNNING';
CREATE TABLE IF NOT EXISTS agents(root TEXT,name TEXT,model TEXT,cap INTEGER,rank INTEGER,skills TEXT,enabled INTEGER,PRIMARY KEY(root,name));
CREATE TABLE IF NOT EXISTS memory(root TEXT,name TEXT,body TEXT,source TEXT,checksum TEXT,expires INTEGER,PRIMARY KEY(root,name));
CREATE TABLE IF NOT EXISTS reviews(root TEXT,job TEXT,at INTEGER,verdict TEXT,reason TEXT,PRIMARY KEY(root,job));
CREATE TABLE IF NOT EXISTS limits(account TEXT,seconds INTEGER,token_cap INTEGER,call_cap INTEGER,cost_cap INTEGER,PRIMARY KEY(account,seconds));
CREATE TABLE IF NOT EXISTS events(
 seq INTEGER PRIMARY KEY, at INTEGER, root TEXT, job TEXT, before TEXT, after TEXT,
 reason TEXT, fence INTEGER, worker TEXT);
CREATE TABLE IF NOT EXISTS receipts(
 root TEXT,job TEXT,fence INTEGER,step INTEGER,at INTEGER,status TEXT,
 tokens INTEGER,micro_usd INTEGER,output TEXT,checksum TEXT,PRIMARY KEY(root,job,fence));
PRAGMA user_version=2;
"""


def str_model(value):
    import re

    require(
        isinstance(value, str)
        and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,99}", value),
        "invalid model",
    )
    return value


def number(value, minimum=0):
    require(
        type(value) is int and minimum <= value <= 10**12,
        "invalid nonnegative integer or cap",
    )
    return value


def fingerprint(path):
    require(
        path.is_file() and path.stat().st_size <= 16 * 1024 * 1024,
        "missing or oversized input",
    )
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root, spec, previous=False):
    from ..project import skill

    result = {}
    for name in sorted(set(spec["files"] + [".spec/project.json"])):
        parts = Path(name).parts
        require(
            not any(
                x.lower()
                in {
                    ".git",
                    ".sdlc",
                    ".ssh",
                    ".aws",
                    "credentials",
                    "id_rsa",
                    "id_ed25519",
                }
                or x.lower().startswith(".env")
                for x in parts
            )
            and not name.lower().endswith(
                (".key", ".pem", ".p12", ".pfx", ".sqlite", ".db")
            ),
            "sensitive input",
        )
        path = inside(root, name)
        result[name] = fingerprint(path)
    guidance = skill(spec["skill"])
    if previous:
        guidance = guidance.replace(
            "## Bộ chuyên môn v44.47.0", "## Bộ chuyên môn v33.0.0"
        )
    return digest([spec, result, guidance])


def state_dir(root):
    path = (
        Path(os.environ.get("SDLC_STATE_DIR", Path.home() / ".local/state/sdlc-ai"))
        .expanduser()
        .resolve()
    )
    require(not path.is_relative_to(root), "state directory must be outside project")
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(
        os.name == "nt" or (path.stat().st_mode & 0o077) == 0,
        "private state directory required (0700)",
    )
    return path


@contextmanager
def contextmanager_backup(path):
    fd = os.open(path, os.O_EXCL | os.O_CREAT | os.O_WRONLY, 0o600)
    os.close(fd)
    backup = sqlite3.connect(path)
    try:
        yield backup
    finally:
        backup.close()


def connect(root):
    path = state_dir(root)
    file = path / "runtime.db"
    require(not file.is_symlink(), "linked state file")
    db = sqlite3.connect(file, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=FULL")
    require(
        db.execute("PRAGMA user_version").fetchone()[0] in (0, 1, 2),
        "incompatible database",
    )
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 1:
        require(
            not db.execute("SELECT 1 FROM job WHERE state='RUNNING'").fetchone(),
            "stop old workers and reconcile before migration",
        )
        old = path / "before-v2.sqlite"
        require(
            not old.exists() and not old.is_symlink(),
            "preserve existing backup before migration",
        )
        with contextmanager_backup(old) as copy:
            db.backup(copy)
            require(
                copy.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
                "invalid backup",
            )
    if version != 2:
        db.executescript("BEGIN IMMEDIATE;" + DDL + "COMMIT;")
    return db


class State:
    def __init__(self, root, db, clock=time.time):
        self.root = root
        self.key = str(root)
        self.db = db
        self.clock = clock

    def now(self):
        return int(self.clock())

    @contextmanager
    def tx(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def one(self, sql, *params):
        row = self.db.execute(sql, params).fetchone()
        require(row is not None, "missing account, project or job")
        return dict(row)

    def project(self):
        return self.one("SELECT * FROM project WHERE root=?", self.key)

    def account(self):
        return self.one("SELECT * FROM account WHERE name=?", self.project()["account"])

    def job(self, jid):
        return self.one("SELECT * FROM job WHERE root=? AND id=?", self.key, jid)

    def event(self, j, state, reason, **patch):
        fields = {**patch, "state": state}
        self.db.execute(
            "UPDATE job SET "
            + ",".join(k + "=?" for k in fields)
            + " WHERE root=? AND id=?",
            (*fields.values(), self.key, j["id"]),
        )
        self.db.execute(
            "INSERT INTO events(at,root,job,before,after,reason,fence,worker) VALUES(?,?,?,?,?,?,?,?)",
            (
                self.now(),
                self.key,
                j["id"],
                j["state"],
                state,
                reason,
                patch.get("fence", j["fence"]),
                patch.get("worker", j.get("worker")),
            ),
        )
        return {"task": j["id"], "state": state, "reason": reason}

    def register(self, cfg, cap):
        name = ident(cfg["account"])
        path = Path(cfg["adapter"])
        require(
            path.is_absolute() and not path.is_symlink() and os.access(path, os.X_OK),
            "absolute trusted executable required",
        )
        path = path.resolve()
        require(not path.is_relative_to(self.root), "adapter must be outside target")
        values = (
            name,
            ident(cfg["provider"]),
            str_model(cfg["model"]),
            str(path),
            fingerprint(path),
            number(cfg["tokens"], 1),
            number(cfg["micro_usd"]),
        )
        self.db.execute(
            "INSERT OR IGNORE INTO account(name,provider,model,adapter,fingerprint,cap,cost_cap) VALUES(?,?,?,?,?,?,?)",
            values,
        )
        require(
            tuple(
                self.one(
                    "SELECT name,provider,model,adapter,fingerprint,cap,cost_cap FROM account WHERE name=?",
                    name,
                ).values()
            )
            == values,
            "shared account config mismatch",
        )
        self.db.execute(
            "INSERT INTO project(root,account,cap) VALUES(?,?,?)",
            (self.key, name, number(cap, 1)),
        )
        return {"account": name, "quota": "UNKNOWN"}

    def add(self, spec):
        require(
            set(spec) - {"agent", "memory", "expected"}
            == {
                "id",
                "skill",
                "steps",
                "files",
                "depends",
                "tokens",
                "micro_usd",
                "priority",
            },
            "invalid task fields",
        )
        from .control import route

        require(isinstance(spec.get("memory", []), list), "invalid memory")
        spec = route(self, dict(spec))
        jid = ident(spec["id"])
        from ..common import S

        require(spec["skill"] in S, "unknown skill")
        for k in ("steps", "files", "depends"):
            v = spec[k]
            require(
                type(v) == list
                and len(v) <= 100
                and all(isinstance(i, str) and 0 < len(i) <= 4096 for i in v),
                "invalid " + k,
            )
        require(spec["steps"] and spec["files"], "need steps and inputs")
        if "expected" in spec:
            expected = spec["expected"]
            require(
                type(expected) == list
                and len(expected) == len(spec["steps"])
                and all(
                    type(x) == str and x.strip() and len(x) <= 4096 for x in expected
                ),
                "one exact answer per step",
            )
        snapshot(self.root, spec)
        total = 0
        for name in spec["files"]:
            path = inside(self.root, name)
            total += path.stat().st_size
            require(total <= 128000, "inputs exceed 128000 bytes")
            path.read_bytes().decode("utf8")
        for dep in spec["depends"]:
            self.job(dep)
        number(spec["tokens"], 1)
        number(spec["micro_usd"])
        number(spec["priority"])
        pin = snapshot(self.root, spec)
        self.db.execute(
            "INSERT INTO job(root,id,spec,basis,state) VALUES(?,?,?,?,?)",
            (self.key, jid, json.dumps(spec), pin, "CREATED"),
        )
        self.event(self.job(jid), "WAITING_APPROVAL", "review inputs")
        return {"task": jid, "basis": pin}

    def adjust(self, spec, sign, tokens=0, cost=0):
        self.db.execute(
            "UPDATE account SET reserved=reserved+?,held=held+?,spent=spent+?,cost=cost+? WHERE name=?",
            (
                sign * spec["tokens"],
                sign * spec["micro_usd"],
                tokens,
                cost,
                self.project()["account"],
            ),
        )
        self.db.execute(
            "UPDATE project SET reserved=reserved+?,spent=spent+? WHERE root=?",
            (sign * spec["tokens"], tokens, self.key),
        )

    def recover(self):
        for row in self.db.execute(
            "SELECT * FROM job WHERE root=? AND state='RUNNING' AND lease<=?",
            (self.key, self.now()),
        ).fetchall():
            self.event(
                dict(row), "NEEDS_RECONCILIATION", "expired lease, reservation held"
            )

    def control(self, op, jid, *args):
        j = self.job(jid)
        spec = json.loads(j["spec"])
        state = j["state"]
        if op == "approve":
            require(
                state in ("WAITING_APPROVAL", "STALE", "PAUSED"),
                "not awaiting approval",
            )
            pin = snapshot(self.root, spec)
            require(args[0] == pin, "review current basis via inspect")
            require(
                j["basis"] == pin
                or j["step"] == 0
                or (
                    state == "STALE"
                    and j["basis"] == snapshot(self.root, spec, previous=True)
                ),
                "changed inputs after completed steps: create a new task",
            )
            return self.event(
                j, "READY", "operator approved " + pin, basis=pin, wake=0, attempts=0
            )
        if op == "reconcile":
            require(state == "NEEDS_RECONCILIATION", "no uncertain attempt")
            tokens, cost = map(int, args[:2])
            self.record(j, "RECONCILED", number(tokens), number(cost), "")
            return self.event(
                j, "PAUSED", "operator accounted uncertain attempt, review before retry"
            )
        require(
            state not in ("RUNNING", "NEEDS_RECONCILIATION", "COMPLETED", "CANCELLED"),
            "running, uncertain or terminal",
        )
        require(op in ("pause", "cancel"), "unknown control")
        return self.event(j, "PAUSED" if op == "pause" else "CANCELLED", "operator")

    def record(self, j, status, tokens, cost, output):
        self.adjust(json.loads(j["spec"]), -1, tokens, cost)
        self.db.execute(
            "INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                self.key,
                j["id"],
                j["fence"],
                j["step"],
                self.now(),
                status,
                tokens,
                cost,
                output,
                digest(output),
            ),
        )
