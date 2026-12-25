"""Local commands for the proposal supervisor."""

from contextlib import closing
from pathlib import Path
import json, time
from .worker import Worker
from .store import connect, require, snapshot, number, inside

HELP = """ai init TRUSTED_CONFIG.json PROJECT_TOKENS | add TASK.json | inspect ID | approve ID BASIS
ai overview | stop-all | tick | watch [SECONDS] | status | dashboard | history | output ID | stop | start
ai pause ID | cancel ID | reconcile ID TOKENS MICRO_USD | quota available|limited [RESET_UNIX]
ai budget PROJECT_TOKENS ACCOUNT_TOKENS ACCOUNT_MICRO_USD | freeze | thaw
ai agent NAME MODEL MAX_STEP_TOKENS RANK SKILL... | agents | enable NAME | disable NAME
ai sync | ai window SECONDS TOKENS CALLS MICRO_USD | metrics | check | backup NEW_FILE | restore BACKUP
ai remember KEY SOURCE EXPIRES_UNIX_OR_0 TEXT | memory [QUERY] | forget KEY
ai review ID accept|reject REASON | handoff ID KEY | export ID NEW.txt CHECKSUM | serve [PORT] | pool WORKERS"""


def report(s):
    a = s.account()
    jobs = []
    for row in s.db.execute("SELECT * FROM job WHERE root=? ORDER BY rowid", (s.key,)):
        j = dict(row)
        spec = json.loads(j.pop("spec"))
        j.update(
            total=len(spec["steps"]),
            skill=spec["skill"],
            blockedBy=[k for k in spec["depends"] if s.job(k)["state"] != "COMPLETED"],
        )
        jobs.append(j)
    return dict(
        project=s.project(),
        account=a,
        jobs=jobs,
        completed=sum(j["state"] == "COMPLETED" for j in jobs),
        total=len(jobs),
        releaseAuthorized=False,
    )


def run(s, op, *args):
    if op == "init":
        require(inside(s.root, ".spec/project.json").is_file(), "run onboard first")
        cfg = Path(args[0]).resolve()
        require(
            not cfg.is_relative_to(s.root), "use a trusted config outside the project"
        )
        return s.register(json.loads(cfg.read_text(encoding="utf-8")), int(args[1]))
    s.recover()
    a = s.account()
    if op in (
        "agent",
        "agents",
        "enable",
        "disable",
        "window",
        "metrics",
        "remember",
        "memory",
        "forget",
        "review",
        "handoff",
        "export",
    ):
        from .control import admin

        return admin(s, op, *args)
    if op == "stop-all":
        s.db.execute("UPDATE project SET stopped=1")
        s.db.execute(
            "INSERT INTO events(at,root,reason) SELECT ?,root,'stop-all' FROM project",
            (s.now(),),
        )
    if op in ("overview", "stop-all"):
        return dict(
            accounts=[
                dict(row)
                for row in s.db.execute(
                    "SELECT name,provider,model,quota,reset,stopped,spent,reserved,cap,cost,held,cost_cap FROM account"
                )
            ],
            projects=[
                dict(row)
                for row in s.db.execute(
                    """SELECT p.*,COUNT(j.id) AS jobs,COALESCE(SUM(j.state='COMPLETED'),0) AS completed,COALESCE(SUM(j.state='RUNNING'),0) AS running FROM project p LEFT JOIN job j ON j.root=p.root GROUP BY p.root"""
                )
            ],
        )
    if op == "add":
        return s.add(json.loads(Path(args[0]).read_text(encoding="utf-8")))
    if op == "inspect":
        j = s.job(args[0])
        spec = json.loads(j["spec"])
        return dict(
            task=spec,
            state=j["state"],
            step=j["step"],
            basis=snapshot(s.root, spec),
            approvedBasis=j["basis"],
            adapter=a["adapter"],
        )
    if op in ("approve", "pause", "cancel", "reconcile"):
        return s.control(op, *args)
    if op == "history":
        return [
            dict(x)
            for x in s.db.execute(
                "SELECT * FROM events WHERE root=? ORDER BY seq DESC LIMIT 500",
                (s.key,),
            )
        ]
    if op == "output":
        return [
            dict(x)
            for x in s.db.execute(
                "SELECT * FROM receipts WHERE root=? AND job=? ORDER BY fence",
                (s.key, args[0]),
            )
        ]
    if op in ("stop", "start"):
        s.db.execute(
            "UPDATE project SET stopped=? WHERE root=?", (int(op == "stop"), s.key)
        )
    elif op in ("freeze", "thaw"):
        s.db.execute(
            "UPDATE account SET stopped=? WHERE name=?",
            (int(op == "freeze"), a["name"]),
        )
    elif op == "quota":
        require(args[0] in ("available", "limited"), "invalid quota")
        reset = number(int(args[1])) if len(args) > 1 else 0
        require(
            not reset or (args[0] == "limited" and reset > s.now()), "invalid reset"
        )
        s.db.execute(
            "UPDATE account SET quota=?,reset=?,reason='operator' WHERE name=?",
            (args[0].upper(), reset, a["name"]),
        )
        if args[0] == "available":
            s.db.execute(
                "UPDATE job SET wake=0 WHERE state='WAITING_QUOTA' AND root IN (SELECT root FROM project WHERE account=?)",
                (a["name"],),
            )
    elif op == "budget":
        project, account, cost = (number(int(v)) for v in args)
        s.db.execute("UPDATE project SET cap=? WHERE root=?", (project, s.key))
        s.db.execute(
            "UPDATE account SET cap=?,cost_cap=? WHERE name=?",
            (account, cost, a["name"]),
        )
    elif op not in ("status", "dashboard"):
        raise ValueError(HELP)
    else:
        data = report(s)
        if op == "status":
            return data
        return "\n".join(
            [
                f'{a["provider"]}/{a["model"]} · quota {a["quota"]} · reset {a["reset"] or "?"}',
                f'Tokens {a["spent"]} + {a["reserved"]} / {a["cap"]} · micro USD {a["cost"]} / {a["cost_cap"]}',
                f'Completed {data["completed"]}/{data["total"]} · stopped {bool(data["project"]["stopped"] or a["stopped"])}',
            ]
            + [
                f'{j["id"]} {j["state"]} {j["step"]}/{j["total"]} dependencies={j["blockedBy"]}'
                for j in data["jobs"]
            ]
        )
    s.db.execute(
        "INSERT INTO events(at,root,reason) VALUES(?,?,?)",
        (s.now(), s.key, " ".join((op, *args))),
    )
    return report(s)


def main(root, op="help", *args):
    if op == "help":
        return HELP
    from .operations import backup, restore, inspect_db

    if op == "restore":
        return restore(root, args[0])
    if op == "serve":
        from .web import serve

        return serve(root, int(args[0]) if args else 8765)
    if op == "pool":
        from concurrent.futures import ThreadPoolExecutor

        n = number(int(args[0]), 1)
        require(n <= 8, "at most 8 workers")
        with ThreadPoolExecutor(max_workers=n) as pool:
            return list(pool.map(lambda i: main(root, "tick"), range(n)))
    with closing(connect(root)) as db:
        if op == "backup":
            return backup(db, root, args[0])
        if op == "check":
            with Worker(root, db).tx():
                return inspect_db(db)
        s = Worker(root, db)
        if op == "sync":
            from .monitor import poll

            return poll(s, True)
        if op == "tick":
            return s.tick()
        if op == "watch":
            interval = number(int(args[0]) if args else 30, 1)
            while True:
                a = s.account()
                if (
                    a["provider"] == "codex"
                    and a["quota"] == "LIMITED"
                    and not a["reset"]
                    and a["reason"] != "operator"
                ):
                    from .monitor import poll

                    poll(s)
                result = s.tick()
                if result["state"] != "IDLE":
                    print(json.dumps(result), flush=True)
                if s.project()["stopped"] or s.account()["stopped"]:
                    return {"state": "STOPPED"}
                if result["state"] != "READY":
                    time.sleep(interval)
        with s.tx():
            return run(s, op, *args)
