import sys, tempfile, runpy
from pathlib import Path

base = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(base / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    db, prepared = runpy.run_path(str(base / "examples/security/demo.py"))["prepare"](root)
    for k, v in load(base / "examples/database/maps.json").items():
        save(root / f".spec/data-maps/LOGIN/{k}.json", v)
    save(
        root / PROFILE,
        dict(
            load(root / PROFILE),
            frontend_review=True,
            backend_review=True,
            database_review=True,
            packs_review=True,
            specialties=list(packs.CAT),
        ),
    )
    d = runpy.run_path(str(base / "examples/engineering/demo.py"))["draft"](root)
    for name in ("frontend", "backend", "database"):
        d[name] = load(base / f"examples/{name}/login-review.json")
    d["security"] = prepared["security"]
    for k, g in d["packs"].items():
        g.update(
            test="TEST-" + k,
            task="TASK-" + k,
            reason=packs.CARDS[k]["title"],
            requirement="REQ-LOGIN",
            owner="demo-owner",
            limit=1 if packs.CARDS[k]["mode"] == "min" else 0,
        )
    save(root / "decision.json", d)
    e = dispatch(
        root, "engineering", "record", "LOGIN", root, "agent", root / "decision.json"
    )
    l = Ledger(root, "owner", db["scope"])
    with closing(l.db):
        l.apply(
            dict(
                op="approve",
                id="APP",
                target=e["id"],
                receipt="simulation-only",
                expires=4102444800,
            )
        )
    info = dispatch(
        root, "engineering", "bind", "LOGIN", root, "agent", e["source"], "APP"
    )
    print("All reviews bound", len(d["packs"]), len(d["resources"]))
    x = dispatch(root, "packs", "page", "LOGIN")
    seen = list(x["items"])
    pages = 1
    while x["next"] != None:
        x = dispatch(root, "packs", "page", "LOGIN", x["next"], x["basis"])
        seen.extend(x["items"])
        pages += 1
    assert len(set(seen)) == len(seen) == 120
    print(
        "Pages",
        pages,
        "topics",
        len(seen),
        "waves",
        dispatch(root, "packs", "schedule", "LOGIN")["waves"],
    )
    for name in ("frontend", "backend", "database", "security", "packs"):
        document = dict(
            feature="LOGIN", revision="build1", decision_digest=e["source"], results={}
        )
        for k, g in info[name + "_review"].items():
            if g["action"] != "APPLY":
                continue
            file = root / (k + ".json")
            save(
                file,
                dict(
                    feature="LOGIN",
                    revision="build1",
                    test=g["test"],
                    metric=g.get("metric", "simulated"),
                    value=g.get("limit", 0),
                    source="simulation",
                ),
            )
            doc = dict(
                test=g["test"],
                result="PASS",
                file=file.name,
                sha256=sha(file.read_bytes()),
            )
            if name == "frontend":
                doc.update(browser="SIMULATED 1", viewport="320x720")
            document["results"][k] = doc
        save(root / f".spec/{name}-results/LOGIN.json", document)
        print(name, len(document["results"]))
    p = dict(
        id=db["project"],
        environment=db["environment"],
        scope=db["scope"],
        revision="build1",
    )
    r = compute(db)["LOGIN"]
    q = dict(
        feature="LOGIN",
        feature_digest=r["digests"]["3"],
        engineering_digest=info["decision_digest"],
        mode="release",
    )
    n = dict(skill="sdlc-deployment", action="release")
    f = root / "evidence"
    f.write_text("SIMULATION", encoding="utf-8")
    save(
        root / ".spec/observations/LOGIN.json",
        dict(
            feature="LOGIN",
            digest=q["feature_digest"],
            revision="build1",
            observations={
                k: dict(
                    value=v,
                    file=f.name,
                    sha256=sha(f.read_bytes()),
                    task="T",
                    test="T" + str(i % 3 + 1),
                )
                for i, (k, v) in enumerate(flat(r).items())
            },
        ),
    )
    l = Ledger(root, "agent", db["scope"])
    l.feature_root = root
    with closing(l.db):
        protect(root, l, p, q, n)
        assert len(l.engineering["packs_results"]["checks"]) == 120
        for k in ["be-01", "fe-18", "db-06", "sec-06", "architecture-09"]:
            path = root / (k + ".json")
            prev = path.read_bytes()
            path.write_text("simulated change", encoding="utf-8")
            try:
                protect(root, l, p, q, n)
            except ValueError as exc:
                assert "checks blocked" in str(exc)
                print(k, "blocked after evidence change")
            else:
                raise AssertionError(k)
            path.write_bytes(prev)
        protect(root, l, p, q, n)
        print("Release evidence restored and accepted in simulation")
