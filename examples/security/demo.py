"""Offline simulation. No requests or deployments are made."""

import sys, tempfile, runpy
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PKG / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch

eng = runpy.run_path(str(PKG / "examples/engineering/demo.py"))


def prepare(root):
    db = runpy.run_path(str(PKG / "examples/feature/demo.py"))["setup"](
        root, load(PKG / "examples/database/registry.json")
    )
    profile = dispatch(root, "engineering", "init")
    save(root / PROFILE, dict(profile, security_review=True))
    sp = dispatch(root, "security", "profile", "LOGIN")
    sp.update(
        owner="demo-owner",
        assets=["User.email", "Session"],
        treatment="Giảm thiểu và đối soát bằng chứng lab",
        sources=["SIM-P1"],
        reviewBy="2099-01-01",
    )
    maps = {}
    defaults = {
        "CP-01": "identity-service",
        "CP-02": ["self"],
        "CP-03": 1800,
        "CP-06": "schema-01",
        "CP-07": ["sessionState"],
        "CP-08": "D2",
        "CP-11": 28800,
    }
    for k, item in sp["policy"].items():
        if item["target"] is None:
            item["target"] = defaults[k]
        for layer in item["layers"]:
            maps.setdefault(layer, {})[k] = (
                "SIM-TEST" if k == "CP-16" else item["target"]
            )
    save(root / ".spec/security/LOGIN.json", sp)
    for layer, projection in maps.items():
        save(root / f".spec/security-maps/LOGIN/{layer}.json", projection)
    d = eng["draft"](root)
    r = d["security"]
    for k, g in r["groups"].items():
        g.update(
            test="TEST-" + k,
            task="TASK-" + k,
            reason=security.CTRL[g["control"]]["rule"],
        )
    for k, c in r["contracts"].items():
        c.update(id=k + "-DEMO", owner="demo-owner", requirement="REQ-LOGIN")
        for field in c:
            if not c[field]:
                c[field] = "SIM-" + field
    r["contracts"]["SC-07"]["idleTimeout"] = "1800"
    return db, d


def setup(root):
    db, d = prepare(root)
    save(root / "proposal.json", d)
    e = dispatch(
        root, "engineering", "record", "LOGIN", root, "agent", root / "proposal.json"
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
    document = dict(
        feature="LOGIN", revision="build1", decision_digest=e["source"], results={}
    )
    for k, r in d["security"]["groups"].items():
        if r["action"] == "EXCLUDE":
            continue
        file = k + ".txt"
        (root / file).write_text("SIMULATION " + r["test"], encoding="utf-8")
        document["results"][k] = dict(
            test=r["test"],
            result="PASS",
            file=file,
            sha256=sha((root / file).read_bytes()),
        )
    save(root / ".spec/security-results/LOGIN.json", document)
    return db, info, document


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        db, info, doc = setup(root)
        print("SIMULATION", security.results(root, info, doc, "build1")["status"])
        (root / "sec-06.txt").write_text("changed", encoding="utf-8")
        x = security.results(root, info, doc, "build1")
        print(x["status"], "sec-06", x["checks"]["sec-06"])
        assert x["status"] == "BLOCKED"
