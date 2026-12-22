"""Evidence-backed project-local ADR evaluation. No outbound requests."""

import json, math, sqlite3, time
from datetime import date, timedelta
from contextlib import closing
from .common import BASE, S, require, inside, load
from . import conversation as c
from .supervisor.store import state_dir

CAT = load(BASE / "shared/advisory/catalog.json")
DOM = load(BASE / "engineering/registry/domains.json")
HELP = """advice clarify | catalog [GROUP] | profile [SKILL] | research GROUP
advice evaluate | propose | approve ID DIGEST | check ID | impact ID | report | history
evaluate/propose: JSON stdin. approve: reviewed owner, reason and confirmation via JSON stdin.
No automatic approval. See shared/advisory/README.md."""
MARKERS = {
    "package.json": "Node.js",
    "pom.xml": "JVM",
    "build.gradle": "JVM",
    "go.mod": "Go",
    "pyproject.toml": "Python",
    "requirements.txt": "Python",
    "Cargo.toml": "Rust",
    "Dockerfile": "Docker",
    "composer.json": "PHP",
    "pubspec.yaml": "Dart",
}


def bindings():
    require(
        len(CAT) == 36
        and all(v["domain"] in DOM and v["options"] for v in CAT.values()),
        "invalid catalog",
    )
    for v in S.values():
        b = v["advisory"]
        require(
            b["memory"] == b["advice"] == "1.0"
            and b["groups"]
            and set(b["groups"]) <= CAT.keys(),
            "missing binding",
        )
    return len(S)


def profile(root, skill="sdlc"):
    require(skill in S, "unknown skill")
    files = {}
    tech = set()
    for folder in [
        root,
        *[
            root / k
            for k in ("backend", "frontend", "server", "client", "src", ".spec")
        ],
    ]:
        if not folder.is_dir() or folder.is_symlink():
            continue
        for p in folder.iterdir():
            name = p.name
            lang = MARKERS.get(
                name, "DotNET" if p.suffix in (".csproj", ".sln") else None
            )
            if not lang and not (
                folder.name == ".spec"
                and name in ("project.json", "engineering.json", "features.json")
            ):
                continue
            if p.is_symlink() or not p.is_file():
                continue
            require(p.stat().st_size < 5000000, "manifest too large")
            data = p.read_bytes()
            files[str(p.relative_to(root))] = c.hashlib.sha256(data).hexdigest()
            if lang:
                tech.add(lang)
            if name == "package.json":
                pkg = json.loads(data)
                for k in ("dependencies", "devDependencies"):
                    tech.update(
                        set(pkg.get(k, {}))
                        & {
                            "react",
                            "vue",
                            "svelte",
                            "@angular/core",
                            "typescript",
                            "@nestjs/core",
                            "next",
                        }
                    )
    return dict(
        technologies=sorted(tech),
        manifests=files,
        phase=S[skill]["phase"],
        groups=list(CAT) if skill == "sdlc" else S[skill]["advisory"]["groups"],
    )


def number(x):
    require(
        type(x) in (float, int) and math.isfinite(x) and 0 <= x <= 1e12,
        "invalid metric",
    )
    return x


def source(root, x):
    require(set(x) == {"file", "date", "source", "finding"}, "source fields")
    p = inside(root, x["file"])
    require(
        p.is_file() and p.stat().st_size <= 2000000, "missing or oversized evidence"
    )
    age = (date.today() - date.fromisoformat(x["date"])).days
    require(age >= 0, "future evidence")
    require(
        x["source"].startswith(("https://", "local:")),
        "need official URL or local source",
    )
    return dict(
        file=x["file"],
        date=x["date"],
        source=c.clean(x["source"]),
        finding=c.clean(x["finding"]),
        sha256=c.hashlib.sha256(p.read_bytes()).hexdigest(),
        age=age,
    )


def evaluate(root, x):
    c.ident(x["owner"])
    group = x["group"]
    require(group in CAT, "unknown group")
    w = x["weights"]
    require(
        w and all(number(n) > 0 for n in w.values()) and sum(w.values()) == 100,
        "weights must sum to 100",
    )
    require(type(x["months"]) is int and 1 <= x["months"] <= 120, "invalid horizon")
    facts = profile(root, x.get("skill", "sdlc"))
    gates = {
        "security",
        "license",
        "compliance",
        "compatibility",
        "scalability",
        *x.get("gates", []),
    }
    require(2 <= len(x["options"]) <= 20, "compare 2..20 options")
    names = set()
    results = []
    for opt in x["options"]:
        name = c.ident(opt["name"])
        require(name not in names, "duplicate option")
        names.add(name)
        why = [g for g in sorted(gates) if opt["checks"].get(g) is not True]
        evidence = [source(root, row) for row in opt["evidence"]]
        if not evidence or any(r["age"] > 365 for r in evidence):
            why.append("research missing/stale")
        if opt["eol"] != "rolling" and date.fromisoformat(opt["eol"]) <= date.today():
            why.append("end of support")
        if (
            opt["eol"] != "rolling"
            and date.fromisoformat(opt["eol"])
            <= date.today() + timedelta(days=round(30.44 * x["months"]))
            and not opt.get("upgrade_plan")
        ):
            why.append("support ends within horizon without upgrade plan")
        if opt.get("new_service", False) and not opt.get("need", "").strip():
            why.append("unjustified service")
        if set(opt.get("conflicts", [])) & set(facts["technologies"]):
            why.append("stack conflict")
        if set(opt.get("requires", [])) - set(facts["technologies"]):
            why.append("missing prerequisite")
        cost = opt["cost"]
        tco = (
            number(cost["setup"])
            + number(cost["monthly"]) * x["months"]
            + number(cost["migration"])
        )
        if "budget" in x and tco > number(x["budget"]):
            why.append("over budget")
        bench = opt.get("benchmark", {})
        for metric, cap in x.get("max_metrics", {}).items():
            if metric not in bench or number(bench[metric]) > number(cap):
                why.append("benchmark:" + metric)
        require(set(opt["ratings"]) == set(w), "same criteria required")
        points = {}
        for k, weight in w.items():
            score = number(opt["ratings"][k])
            require(score <= 10, "rating 0..10")
            points[k] = round(score * weight / 100, 5)
        results.append(
            dict(
                name=name,
                excluded=why,
                score=round(sum(points.values()), 5),
                points=points,
                tco=tco,
                evidence=evidence,
                benefit=c.clean(opt["benefit"]),
                risk=c.clean(opt["risk"]),
                exit=c.clean(opt["exit"]),
                benchmark=bench,
            )
        )
    results.sort(key=lambda o: (bool(o["excluded"]), -o["score"], o["tco"], o["name"]))
    viable = [r for r in results if not r["excluded"]]
    questions = [
        q
        for q in x.get("questions", [])
        if q not in x.get("facts", {}) and q not in facts["technologies"]
    ]
    winner = None
    if viable and not questions:
        top = viable[0]
        if len(viable) == 1 or top["score"] > viable[1]["score"]:
            winner = top["name"]
        else:
            questions.append("Resolve tie by evidence or revised criteria")
    for r in results:
        for item in r["evidence"]:
            item.pop("age")
    report = dict(
        id=c.ident(x["id"]),
        group=group,
        domain=CAT[group]["domain"],
        profile=facts,
        problem=c.clean(x["problem"]),
        currency=c.ident(x["currency"]),
        months=x["months"],
        weights=w,
        options=results,
        questions=questions,
        winner=winner,
        status="REVIEW" if winner else "BLOCKED",
        trigger=c.clean(x["review_trigger"]),
        authority="L3",
        confidence=(
            "insufficient"
            if not winner
            else (
                "needs independent review"
                if len(viable) == 1 or not x.get("max_metrics")
                else "comparative evidence supplied"
            )
        ),
        verification=x.get("max_metrics", {}),
        additional_gates=sorted(gates),
        refs=[c.ident(r) for r in x["refs"]],
    )
    require(report["refs"], "reference requirements or messages")
    if winner:
        report["rationale"] = {
            "highest_weighted_score": top["score"],
            "eligible": len(viable),
            "benefit": top["benefit"],
            "tradeoff": top["risk"],
            "exit": top["exit"],
        }
        report["comparison"] = {
            r["name"]: dict(
                advantage=[k for k in w if top["points"][k] > r["points"][k]],
                disadvantage=[k for k in w if top["points"][k] < r["points"][k]],
                extra_cost=top["tco"] - r["tco"],
                excluded=r["excluded"],
            )
            for r in results
            if r is not top
        }
    report["digest"] = c.digest([x, report])
    return report


def safe_fields(value):
    if isinstance(value, dict):
        for k, v in value.items():
            require(
                k.lower()
                not in {"password", "secret", "token", "api_key", "authorization"},
                "sensitive field",
            )
            if k in ("date", "eol") and v != "rolling":
                date.fromisoformat(v)
            else:
                safe_fields(v)
    elif isinstance(value, list):
        for v in value:
            safe_fields(v)
    elif isinstance(value, str) and value.strip():
        require(c.clean(value) == value.strip(), "remove sensitive input")


def cli(root, op="help", *args):
    if op == "help":
        return HELP
    if op == "catalog":
        return CAT[args[0]] if args else CAT
    if op == "clarify":
        request = c.body()
        known = profile(root)["technologies"]
        result = []
        for q in request["items"]:
            topic = c.ident(q["topic"])
            if topic in request.get("facts", {}) or topic in known:
                action = "L0-reuse"
            elif topic in ("legal", "business", "budget", "personal-data"):
                action = "L4-owner"
            elif topic in CAT or q.get("irreversible"):
                action = "L3-recommend"
            elif q.get("local") and q.get("reversible"):
                action = "L1-local"
            else:
                action = "L2-document"
            result.append(dict(topic=topic, action=action))
        return result
    if op == "profile":
        return profile(root, *args)
    if op == "research":
        group = CAT[args[0]]
        return dict(
            **group,
            existing=profile(root)["technologies"],
            pack=DOM[group["domain"]],
            collect=[
                "requirements",
                "existing constraints",
                "support lifecycle",
                "security advisories",
                "license",
                "migration and recurring costs",
                "comparable workload and measurements",
                "risks and exit plan",
            ],
        )
    if op == "evaluate":
        return evaluate(root, c.body())
    require(inside(root, ".spec/project.json").is_file(), "onboard first")
    path = inside(state_dir(root), "advice-" + c.digest(str(root)) + ".sqlite")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("begin immediate")
        db.execute(
            "create table if not exists decisions(id text primary key,category text,request text,result text,status text)"
        )
        db.execute("create table if not exists history(event text)")

        def log(k, action, info):
            db.execute(
                "insert into history values(?)",
                (
                    c.serialize(
                        dict(id=k, action=action, time=int(time.time()), info=info)
                    ),
                ),
            )

        if op == "history":
            return [
                json.loads(r[0])
                for r in db.execute("select event from history order by rowid")
            ]
        if op == "report":
            return [
                dict(id=i, group=g, status=s, winner=json.loads(v)["winner"])
                for i, g, s, v in db.execute(
                    "select id,category,status,result from decisions order by rowid"
                )
            ]
        if op == "propose":
            x = c.body()
            report = evaluate(root, x)
            if not report["winner"]:
                return report
            safe_fields(x)
            db.execute(
                "insert into decisions values(?,?,?,?,'REVIEW')",
                (report["id"], report["group"], c.serialize(x), c.serialize(report)),
            )
            log(report["id"], "proposed", report["digest"])
            return report
        k = c.ident(args[0])
        row = db.execute(
            "select request,result,status from decisions where id=?", (k,)
        ).fetchone()
        require(row, "unknown ADR")
        x, old, status = json.loads(row[0]), json.loads(row[1]), row[2]
        require(
            old["digest"]
            == c.digest([x, {k: v for k, v in old.items() if k != "digest"}]),
            "ADR integrity mismatch",
        )
        current = evaluate(root, x)
        drift = old["digest"] != current["digest"]
        previous = db.execute(
            "select id,result from decisions where category=? and status='LOCKED'",
            (x["group"],),
        ).fetchone()
        impact = dict(
            drift=drift,
            previous=previous[0] if previous else None,
            affected=sorted(
                set(old["refs"] + (json.loads(previous[1])["refs"] if previous else []))
            ),
            recheck=[
                name for name, v in S.items() if x["group"] in v["advisory"]["groups"]
            ],
        )
        if op == "impact":
            return impact
        if op == "check":
            return dict(
                adr=old,
                impact=impact,
                status="LOCKED" if status == "LOCKED" and not drift else "BLOCKED",
                recorded=status,
            )
        require(
            op == "approve"
            and status == "REVIEW"
            and not drift
            and args[1] == old["digest"],
            "review required or stale digest",
        )
        approval = c.body()
        require(
            approval["by"] == x["owner"] and approval["confirm"] == old["winner"],
            "wrong authority or choice",
        )
        reason = c.clean(approval["reason"])
        if previous:
            require(
                x.get("replaces") == previous[0]
                and approval.get("replace") == previous[0],
                "explicit replacement required",
            )
            db.execute(
                "update decisions set status='SUPERSEDED' where id=?", (previous[0],)
            )
            log(previous[0], "superseded", k)
        db.execute("update decisions set status='LOCKED' where id=?", (k,))
        log(
            k,
            "locked",
            dict(
                by=c.ident(approval["by"]),
                reason=reason,
                digest=old["digest"],
                impact=impact,
            ),
        )
        return dict(id=k, status="LOCKED", choice=old["winner"])
