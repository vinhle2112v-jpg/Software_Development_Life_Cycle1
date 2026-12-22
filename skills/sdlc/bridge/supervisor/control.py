"""Project-scoped routing, resource windows and reviewed context. SQL under State.tx."""

import json, math
from .store import require, ident, digest, number, str_model
from ..common import S


def query(s, sql, *params):
    return [dict(row) for row in s.db.execute(sql, params)]


def log(s, action):
    s.db.execute(
        "INSERT INTO events(at,root,reason) VALUES(?,?,?)", (s.now(), s.key, action)
    )


def route(s, spec):
    requested = spec.pop("agent", None)
    eligible = []
    for row in query(
        s, "SELECT * FROM agents WHERE root=? AND enabled=1 ORDER BY rank,name", s.key
    ):
        if requested and requested != row["name"]:
            continue
        if spec["skill"] in json.loads(row["skills"]) and row["cap"] >= spec["tokens"]:
            eligible.append(row)
    if eligible:
        row = eligible[0]
        spec["assignment"] = {k: row[k] for k in ("name", "model", "cap")}
    else:
        require(
            not requested and not query(s, "SELECT 1 FROM agents WHERE root=?", s.key),
            "no authorized agent",
        )
    context = []
    for key in spec.pop("memory", []):
        entry = s.one(
            "SELECT name,body,source,checksum,expires FROM memory WHERE root=? AND name=?",
            s.key,
            ident(key),
        )
        require(not entry["expires"] or entry["expires"] > s.now(), "expired memory")
        require(
            digest([entry["body"], entry["source"]]) == entry["checksum"],
            "damaged memory",
        )
        context.append(entry)
    if context:
        require(
            len(context) <= 10
            and sum(len(r["body"].encode()) for r in context) <= 16384,
            "context budget",
        )
        spec["references"] = context
    return spec


def active(s, spec):
    agent = spec.get("assignment")
    if agent:
        rows = query(
            s,
            "SELECT * FROM agents WHERE root=? AND name=? AND enabled=1",
            s.key,
            agent["name"],
        )
        if (
            not rows
            or rows[0]["model"] != agent["model"]
            or spec["skill"] not in json.loads(rows[0]["skills"])
        ):
            return False
    elif query(s, "SELECT 1 FROM agents WHERE root=?", s.key):
        return False
    for entry in spec.get("references", []):
        rows = query(
            s, "SELECT * FROM memory WHERE root=? AND name=?", s.key, entry["name"]
        )
        if (
            not rows
            or rows[0]["checksum"] != entry["checksum"]
            or (entry["expires"] and entry["expires"] <= s.now())
        ):
            return False
    return True


def ledger(s):
    a = s.account()
    return query(
        s,
        """SELECT r.at,r.tokens,r.micro_usd,r.status,r.root,r.job,r.step,json_extract(j.spec,'$.skill') skill
        FROM receipts r JOIN project p ON r.root=p.root JOIN job j ON r.root=j.root AND r.job=j.id
        WHERE p.account=? ORDER BY r.at DESC""",
        a["name"],
    )


def windows(s):
    a = s.account()
    limits = query(
        s, "SELECT * FROM limits WHERE account=? ORDER BY seconds", a["name"]
    )
    if not limits:
        return []
    usage = ledger(s)
    running = s.one(
        """SELECT count(*) n FROM job j JOIN project p ON j.root=p.root
          WHERE p.account=? AND j.state IN ('RUNNING','NEEDS_RECONCILIATION')""",
        a["name"],
    )["n"]
    for row in limits:
        cutoff = s.now() - row["seconds"]
        rows = [r for r in usage if r["at"] > cutoff]
        row.update(
            tokens=sum(r["tokens"] for r in rows) + a["reserved"],
            calls=len(rows) + running,
            cost=sum(r["micro_usd"] for r in rows) + a["held"],
            next_expiry=min((r["at"] + row["seconds"] for r in rows), default=None),
        )
    return limits


def allowed(s, spec):
    return all(
        w["tokens"] + spec["tokens"] <= w["token_cap"]
        and w["calls"] < w["call_cap"]
        and w["cost"] + spec["micro_usd"] <= w["cost_cap"]
        for w in windows(s)
    )


def metrics(s):
    a = s.account()
    p = s.project()
    rows = [r for r in ledger(s) if r["root"] == s.key]
    jobs = query(s, "SELECT * FROM job WHERE root=?", s.key)
    alerts = []
    forecast = 0
    groups = {}
    for row in rows:
        group = groups.setdefault(
            row["skill"], dict(tokens=0, cost=0, successful=0, retries=0)
        )
        group["tokens"] += row["tokens"]
        group["cost"] += row["micro_usd"]
        if row["status"] == "DONE":
            group["successful"] += 1
        else:
            group["retries"] += 1
    for job in jobs:
        if job["state"] in ("CANCELLED", "COMPLETED"):
            continue
        spec = json.loads(job["spec"])
        if job["state"] in (
            "STALE",
            "NEEDS_RECONCILIATION",
            "WAITING_BUDGET",
            "WAITING_QUOTA",
            "PAUSED",
            "WAITING_APPROVAL",
        ):
            alerts.append([job["id"], job["state"]])
        samples = [
            r["tokens"]
            for r in rows
            if r["skill"] == spec["skill"] and r["status"] == "DONE"
        ]
        estimate = math.ceil(sum(samples) / len(samples)) if samples else spec["tokens"]
        forecast += estimate * (len(spec["steps"]) - job["step"])
    if forecast > min(a["cap"] - a["spent"], p["cap"] - p["spent"]):
        alerts.append(["budget", "FORECAST_OVER_CAP"])
    feedback = query(s, "SELECT * FROM reviews WHERE root=? ORDER BY at DESC", s.key)
    return dict(
        estimated_remaining_tokens=forecast,
        method="mean successful step by skill or reservation",
        alerts=alerts,
        windows=windows(s),
        skills=groups,
        reviews=len(feedback),
        accepted=sum(r["verdict"] == "accept" for r in feedback),
        recommendations=[
            dict(skill=k, action="inspect retries before increasing cap")
            for k, g in groups.items()
            if g["retries"] >= 2
        ]
        + [
            dict(task=r["job"], action="revise and submit a new version")
            for r in feedback
            if r["verdict"] == "reject"
        ],
        releaseAuthorized=False,
    )


def admin(s, op, *args):
    a = s.account()
    if op == "metrics":
        return metrics(s)
    if op == "agents":
        return query(s, "SELECT * FROM agents WHERE root=?", s.key)
    if op == "agent":
        name, model, cap, rank, *skills = args
        require(skills and all(k in S for k in skills), "unknown skills")
        require(
            not query(
                s,
                "SELECT 1 FROM job WHERE root=? AND state NOT IN ('COMPLETED','CANCELLED') AND json_extract(spec,'$.assignment.name') IS NULL",
                s.key,
            ),
            "drain unassigned work first",
        )
        s.db.execute(
            "INSERT INTO agents VALUES(?,?,?,?,?,?,1)",
            (
                s.key,
                ident(name),
                str_model(model),
                number(int(cap), 1),
                number(int(rank)),
                json.dumps(skills),
            ),
        )
    elif op in ("disable", "enable"):
        require(
            s.db.execute(
                "UPDATE agents SET enabled=? WHERE root=? AND name=?",
                (int(op == "enable"), s.key, ident(args[0])),
            ).rowcount,
            "unknown agent",
        )
    elif op == "window":
        duration, tokens, calls, cost = map(int, args)
        s.db.execute(
            "INSERT OR REPLACE INTO limits VALUES(?,?,?,?,?)",
            (
                a["name"],
                number(duration, 1),
                number(tokens, 1),
                number(calls, 1),
                number(cost),
            ),
        )
    elif op == "remember":
        key, source, expires, body = args
        expiry = number(int(expires))
        require(not expiry or expiry > s.now(), "past expiry")
        require(0 < len(body.encode()) <= 16384 and body.strip(), "invalid context")
        s.db.execute(
            "INSERT INTO memory VALUES(?,?,?,?,?,?)",
            (s.key, ident(key), body, ident(source), digest([body, source]), expiry),
        )
    elif op == "handoff":
        jid, key = args
        require(s.job(jid)["state"] == "COMPLETED", "unfinished work")
        r = s.one(
            "SELECT output,checksum FROM receipts WHERE root=? AND job=? AND status='DONE' ORDER BY step DESC LIMIT 1",
            s.key,
            jid,
        )
        require(
            digest(r["output"]) == r["checksum"]
            and s.one("SELECT verdict FROM reviews WHERE root=? AND job=?", s.key, jid)[
                "verdict"
            ]
            == "accept",
            "review first",
        )
        return admin(s, "remember", key, jid, "0", r["output"])
    elif op == "forget":
        require(
            s.db.execute(
                "DELETE FROM memory WHERE root=? AND name=?", (s.key, ident(args[0]))
            ).rowcount,
            "missing memory",
        )
    elif op == "memory":
        return query(
            s,
            "SELECT name,source,expires,checksum FROM memory WHERE root=? AND instr(lower(name||' '||body),lower(?))>0 AND (expires=0 OR expires>?)",
            s.key,
            args[0] if args else "",
            s.now(),
        )
    elif op == "export":
        from .store import snapshot
        import os
        from pathlib import Path

        jid, dest, checksum = args
        row = s.job(jid)
        require(
            row["state"] == "COMPLETED"
            and s.one("SELECT verdict FROM reviews WHERE root=? AND job=?", s.key, jid)[
                "verdict"
            ]
            == "accept",
            "review first",
        )
        r = s.one(
            "SELECT output,checksum FROM receipts WHERE root=? AND job=? AND status='DONE' ORDER BY step DESC LIMIT 1",
            s.key,
            jid,
        )
        require(
            digest(r["output"]) == checksum == r["checksum"]
            and snapshot(s.root, json.loads(row["spec"])) == row["basis"],
            "changed source or proposal",
        )
        path = Path(dest).resolve()
        require(
            not path.is_relative_to(s.root) and path.suffix == ".txt",
            "export new .txt outside project",
        )
        with os.fdopen(
            os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
            "w",
            encoding="utf8",
        ) as f:
            f.write(r["output"])
    elif op == "review":
        jid, verdict, reason = args
        require(
            verdict in ("accept", "reject")
            and reason.strip()
            and s.job(jid)["state"] == "COMPLETED",
            "invalid review",
        )
        s.db.execute(
            "INSERT INTO reviews VALUES(?,?,?,?,?)",
            (s.key, jid, s.now(), verdict, reason),
        )
    else:
        raise ValueError("unknown operation")
    log(s, op + " " + args[0])
    return dict(operation=op, status="RECORDED", releaseAuthorized=False)
