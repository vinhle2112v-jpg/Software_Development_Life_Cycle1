"""Local governance ledger. Host supplies verified identity and filtered references."""

import sys, json, sqlite3, time, re, hashlib
from pathlib import Path
from collections import Counter

D = Path(__file__).resolve().parent


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


B = load(D / "bindings.json")
C = load(D / "catalog.json")
OPS = {o: (m, f) for m, x in C.items() for o, f in x["operations"].items()}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def encoded(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()


def describe(skill):
    b = B[skill]
    return dict(
        binding=b,
        hooks={
            h: [i for i in b["required"] if h in C[i]["hooks"]]
            for h in sorted({h for x in C.values() for h in x["hooks"]})
        },
    )


def natural(v):
    return type(v) == int and v >= 0


class Ledger:
    def __init__(self, root, actor, scope):
        self.root = Path(root).resolve()
        self.a = actor
        self.s = scope
        self.p = load(self.root / "policy.json")
        self.role = self.p["actors"][actor]
        require(scope in self.role["scopes"], "scope denied")
        self.db = sqlite3.connect(self.root / "ledger.sqlite", timeout=10)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS log(seq INTEGER PRIMARY KEY, scope TEXT, id TEXT, body BLOB, prev TEXT, digest TEXT, UNIQUE(scope,id))"
        )
        for action in ["UPDATE", "DELETE"]:
            self.db.execute(
                f"CREATE TRIGGER IF NOT EXISTS no_{action} BEFORE {action} ON log BEGIN SELECT RAISE(ABORT,'append only'); END"
            )

    def read(self):
        prev = "0" * 64
        self.all = []
        for scope, key, body, prior, h in self.db.execute(
            "SELECT scope,id,body,prev,digest FROM log ORDER BY seq"
        ):
            x = json.loads(body)
            require(
                prior == prev
                and sha(prev.encode() + body) == h
                and scope == x["scope"]
                and key == x["id"],
                "audit mismatch",
            )
            prev = h
            self.all.append(x)
        self.head = prev
        self.rows = [x for x in self.all if x["scope"] == self.s]
        self.by = {x["id"]: x for x in self.rows}

    def find(self, o, **kw):
        return [
            x
            for x in self.rows
            if x["op"] == o and all(x.get(k) == v for k, v in kw.items())
        ]

    def ref(self, k, *types):
        x = self.by.get(k)
        require(
            x and (not types or x["op"] in types), "reference missing or wrong type"
        )
        return x

    def graph(self, start, dep=False):
        self.ref(start)
        seen = {start}
        while True:
            old = len(seen)
            for x in self.rows:
                if x["op"] == "depends" and dep:
                    if x["target"] in seen:
                        seen.add(x["other"])
                elif not dep:
                    keys = {
                        x[k]
                        for k in ["id", "target", "other", "approval", "evidence"]
                        if k in x and isinstance(x[k], str)
                    }
                    if keys & seen:
                        seen.update(keys)
            if old == len(seen):
                return sorted(seen)

    def live(self, k):
        x = self.ref(k)
        return (
            x.get("expires", float("inf")) > time.time()
            and not self.find("revoke", target=k)
            and x["policy_hash"] == sha(encoded(self.p))
        )

    def rights(self, skill, action):
        require(
            skill in B and action in ("read", "draft", "write", "release"),
            "unsupported",
        )
        for level in [self.p, self.role]:
            require(
                action in level["actions"] and skill in level["skills"],
                "authority denied",
            )

    def blockers(self):
        out = []
        for o, key, fn in [
            ("assumption", "statement", lambda r: r["status"] != "RESOLVED"),
            (
                "risk",
                "owner",
                lambda r: r["severity"] in ["HIGH", "CRITICAL"]
                and r["status"] == "OPEN",
            ),
            ("security", "control", lambda r: r["status"] != "PASS"),
        ]:
            for r in {x.get("risk_id", x[key]): x for x in self.find(o)}.values():
                if fn(r):
                    out.append(r["id"])
        return out

    def check(self, k, ev):
        self.ref(k, "artifact", "revision")
        require(not self.blockers(), "open blockers")
        require(
            type(ev) == list and ev and all(type(a) == str for a in ev), "evidence list"
        )
        passed = set()
        for a in ev:
            r = self.ref(a, "evidence", "waiver")
            require(r["target"] == k and self.live(a), "invalid evidence")
            if r["op"] == "evidence":
                require(
                    r["result"] == "PASS"
                    and self.find("evidence", target=k, check=r["check"])[-1] == r,
                    "failed or superseded",
                )
            else:
                require(
                    r["check"] in self.p["waivable"]
                    and r["check"] not in ("security", "authority", "approval"),
                    "waiver denied",
                )
            passed.add(r["check"])
        require(self.p["checks"] and set(self.p["checks"]) <= passed, "missing checks")

    def status(self, k):
        self.ref(k, "workflow")
        return (
            [
                (
                    x["status"]
                    if x["op"] == "state"
                    else {"resume": "RUNNING", "checkpoint": "PAUSED"}[x["op"]]
                )
                for x in self.rows
                if x["op"] in ["state", "resume", "checkpoint"]
                and (
                    self.ref(x["target"])["target"]
                    if x["op"] == "resume"
                    else x["target"]
                )
                == k
            ]
            or ["PLANNED"]
        )[-1]

    def validate(self, x):
        o = x["op"]
        m, fields = OPS[o]
        require(set(x) == set(fields) | {"id", "op"}, "expected " + str(fields))
        require(re.fullmatch("[A-Za-z0-9_.-]{1,96}", x["id"]), "bad id")
        require(o in self.role["operations"], "operation denied")
        if C[m]["authority"] == "human":
            require(self.role["human"] is True, "human receipt required")
        for k in fields:
            v = x[k]
            if k in ["expires", "tokens", "calls", "cost", "level", "value"]:
                require(natural(v), k)
            elif k != "evidence":
                require(type(v) == str and v.strip() and len(v) <= 512, k)
        if "expires" in x:
            require(x["expires"] > time.time(), "expired")
        if "digest" in x:
            require(re.fullmatch("[0-9a-f]{64}", x["digest"]), "invalid digest")
        if "skill" in x:
            self.rights(x["skill"], x.get("action", "read"))
        t = x.get("target")
        if t:
            self.ref(t)
        if o == "profile":
            require(
                x["tier"]
                in "EXPLORATORY LIGHTWEIGHT STANDARD HIGH_ASSURANCE REGULATED".split(),
                "tier",
            )
        if o == "context":
            require(x["level"] <= 7 and self.live(t), "stale context")
        if o == "decision":
            require(
                x["selected"] in x["alternatives"].split("|"), "unlisted alternative"
            )
        if o == "assumption":
            require(x["status"] in ["UNKNOWN", "CONFLICTING", "RESOLVED"], "status")
        if o == "risk":
            require(
                x["severity"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
                and x["status"] in ["OPEN", "MITIGATED"],
                "risk",
            )
        if o == "security":
            require(x["status"] in ["PASS", "FAIL", "UNKNOWN"], "security")
        if o == "impact":
            require(x["verdict"] in ["AFFECTED", "UNKNOWN", "NO_IMPACT"], "impact")
        if o == "artifact":
            require(x["output"] in B[x["skill"]]["writes"], "unknown output")
            require(
                not self.find(
                    o, skill=x["skill"], output=x["output"], revision=x["revision"]
                ),
                "duplicate revision",
            )
        if o == "revision":
            old = self.ref(t, "artifact", "revision")
            require(
                not self.find(o, target=t)
                and x["revision"] != old["revision"]
                and x["digest"] != old["digest"],
                "revision conflict",
            )
        if o == "approve":
            self.ref(t, "artifact", "revision", "change", "decision", "improvement")
        if o == "revoke":
            self.ref(t, "approve", "waiver")
        if o == "baseline":
            a = self.ref(x["approval"], "approve")
            require(a["target"] == t and self.live(a["id"]), "approval invalid")
            require(self.find("gate", target=t), "gate missing")
            self.check(t, self.find("gate", target=t)[-1]["evidence"])
        if o in ["link", "depends"]:
            self.ref(x["other"])
            require(
                t != x["other"]
                and (o != "depends" or t not in self.graph(x["other"], True)),
                "cycle",
            )
        if o == "gate":
            self.check(t, x["evidence"])
        if o == "waiver":
            require(
                x["check"] in self.p["waivable"]
                and x["check"] not in ("security", "authority", "approval"),
                "not waivable",
            )
        if o == "evidence":
            self.ref(t, "artifact", "revision")
            require(x["result"] in ["PASS", "FAIL", "UNKNOWN"], "result")
        if o == "state":
            allowed = {
                "PLANNED": ["RUNNING", "CANCELLED"],
                "RUNNING": ["VERIFYING", "FAILED", "BLOCKED", "CANCELLED"],
                "BLOCKED": ["RUNNING", "CANCELLED"],
                "VERIFYING": ["COMPLETED", "FAILED", "BLOCKED"],
            }
            require(x["status"] in allowed.get(self.status(t), []), "transition")
            if x["status"] == "COMPLETED":
                links = self.find("link", target=t, relation="result")
                require(links, "result missing")
                k = links[-1]["other"]
                gates = self.find("gate", target=k)
                require(gates, "gate missing")
                self.check(k, gates[-1]["evidence"])
                w = self.ref(t)
                obj = self.ref(k)
                while obj["op"] == "revision":
                    obj = self.ref(obj["target"])
                require(obj["skill"] == w["skill"], "skill mismatch")
                if B[w["skill"]]["human"]:
                    require(
                        any(self.live(a["id"]) for a in self.find("approve", target=k)),
                        "approval missing",
                    )
        if o == "checkpoint":
            require(
                self.status(t) == "RUNNING" and x["external"] in ["UNKNOWN", "CLEAR"],
                "checkpoint",
            )
        if o == "resume":
            cp = self.ref(t, "checkpoint")
            require(
                self.status(cp["target"]) == "PAUSED"
                and self.find("checkpoint", target=cp["target"])[-1] == cp
                and cp["digest"] == x["digest"]
                and self.live(t),
                "drift",
            )
            if cp["external"] == "UNKNOWN":
                require(
                    x["receipt"] != "none"
                    and self.ref(x["receipt"], "audit")["outcome"] == "RECONCILED"
                    and self.ref(x["receipt"])["action"] == t
                    and self.ref(x["receipt"])["time_ns"] > cp["time_ns"],
                    "reconcile",
                )
            self.rights(self.ref(cp["target"])["skill"], "read")
        if o == "usage":
            require(x["basis"] in ["estimated", "measured"], "basis")
            for group, rows in [("project", self.all), ("scope", self.rows)]:
                for k in ["tokens", "cost", "calls"]:
                    require(
                        sum(r[k] for r in rows if r["op"] == o) + x[k]
                        <= self.p[group][k],
                        "budget " + k,
                    )
        if o == "lock":
            held = set()
            for r in self.all:
                if r["op"] == "lock" and r["resource"] == x["resource"]:
                    held.add((r["scope"], r["id"]))
                if r["op"] == "unlock":
                    held.discard((r["scope"], r["target"]))
            require(not held, "locked")
        if o == "unlock":
            require(
                self.ref(t, "lock")["actor"] == self.a and not self.find(o, target=t),
                "lock owner",
            )
        return m

    def apply(self, x):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            return self.append_in_transaction(x)

    def append_in_transaction(self, x):
        require(self.db.in_transaction, "transaction required")
        self.read()
        require(self.p == load(self.root / "policy.json"), "policy drift")
        m = self.validate(x)
        y = dict(
            x,
            module=m,
            actor=self.a,
            scope=self.s,
            time_ns=time.time_ns(),
            policy_hash=sha(encoded(self.p)),
        )
        body = encoded(y)
        self.db.execute(
            "INSERT INTO log(scope,id,body,prev,digest) VALUES(?,?,?,?,?)",
            (self.s, x["id"], body, self.head, sha(self.head.encode() + body)),
        )
        return y

    def preflight(self, q):
        self.read()
        skill = q["skill"]
        self.rights(skill, q["action"])
        b = B[skill]
        require(set(q["inputs"]) == set(b["reads"]), "input mismatch")
        for k in q["inputs"].values():
            require(self.live(k), "expired input")
            r = self.ref(k)
            if r["op"] == "baseline":
                require(self.live(r["approval"]), "approval revoked")
                self.check(
                    r["target"], self.find("gate", target=r["target"])[-1]["evidence"]
                )
        for op in ["constitution", "profile", "policy"]:
            require(
                self.find(op) and self.live(self.find(op)[-1]["id"]),
                op + " missing or stale",
            )
        active = set(b["required"]) | set(q["conditional"])
        require(active <= C.keys(), "module unknown")
        for _ in range(len(C)):
            extra = {v for i in active for v in C[i]["dependencies"]} - active
            if not extra:
                break
            active.update(extra)
        if q["action"] != "read":
            require(not self.blockers(), "open blockers")
            require(self.find("security"), "security review required")
        self.validate(dict(q["estimate"], id="forecast", op="usage"))
        return dict(
            result="LOCAL_CHECKS_PASSED",
            human=b["human"],
            modules=sorted(active),
            hooks={
                h: sorted(i for i in active if h in C[i]["hooks"])
                for h in sorted({h for i in active for h in C[i]["hooks"]})
            },
        )

    def query(self, cmd, key=None):
        self.read()
        if cmd == "history":
            return self.rows
        if cmd == "trace":
            return [x for x in self.rows if x["id"] in self.graph(key)]
        if cmd == "deps":
            return self.graph(key, True)
        if cmd == "status":
            return self.status(key)
        if cmd == "live":
            return self.live(key)
        if cmd == "metrics":
            return dict(
                counts=Counter(x["op"] for x in self.rows),
                blockers=self.blockers(),
                usage={
                    b: {
                        k: sum(x[k] for x in self.find("usage", basis=b))
                        for k in ["tokens", "calls", "cost"]
                    }
                    for b in ["estimated", "measured"]
                },
            )
        if key in C and cmd == "module":
            return [x for x in self.rows if x["module"] == key]
        raise ValueError("unknown query")


def main(cmd, *args):
    if cmd == "describe":
        return describe(*args)
    if cmd == "contract":
        return C[args[0]]
    root, actor, scope, *rest = args
    l = Ledger(root, actor, scope)
    if cmd == "preflight":
        return l.preflight(load(rest[0]))
    if cmd == "event":
        return l.apply(load(rest[0]))
    return l.query(cmd, *rest)


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(*sys.argv[1:]), ensure_ascii=False, indent=2))
    except Exception as e:
        sys.exit("BLOCKED: " + str(e))
