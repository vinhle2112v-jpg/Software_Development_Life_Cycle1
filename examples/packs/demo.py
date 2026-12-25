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
    save(root / PROFILE, dict(profile, packs_review=True))
    d = eng["draft"](root)
    for k, g in d["packs"].items():
        g.update(
            test="TEST-" + k,
            task="TASK-" + k,
            reason=packs.CARDS[k]["title"],
            requirement="REQ-LOGIN",
            owner="demo-owner",
            limit=1 if packs.CARDS[k]["mode"] == "min" else 0,
        )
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
    for k, r in d["packs"].items():
        if r["action"] == "EXCLUDE":
            continue
        file = k + ".txt"
        save(
            root / file,
            dict(
                feature="LOGIN",
                revision="build1",
                test=r["test"],
                metric=r["metric"],
                value=r["limit"],
                source="simulation",
            ),
        )
        document["results"][k] = dict(
            test=r["test"],
            result="PASS",
            file=file,
            sha256=sha((root / file).read_bytes()),
        )
    save(root / ".spec/packs-results/LOGIN.json", document)
    return db, info, document


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        db, info, doc = setup(root)
        print("SIMULATION", packs.results(root, info, doc, "build1")["status"])
        (root / "architecture-09.txt").write_text("changed", encoding="utf-8")
        x = packs.results(root, info, doc, "build1")
        print(x["status"], "architecture-09", x["checks"]["architecture-09"])
        assert x["status"] == "BLOCKED"
