"""Synthetic, isolated example only. No production receipts."""

import sys, tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PKG / "skills/sdlc"))
from bridge.features import *


def setup(root,registry=None):
    db = registry or load(PKG / "examples/feature/registry.json")
    p = load(D / "examples/policy.json")
    for role in p["actors"].values():
        role["scopes"] = [db["scope"]]
    for role in [p, p["actors"]["agent"]]:
        role["skills"] += ["sdlc-spec-approval", "sdlc-design-approval"]
    p["feature_required"] = True
    save(root / "policy.json", p)
    r = compute(db)["LOGIN"]
    for phase, skill, output in [
        ("2", "sdlc-spec-approval", "baseline"),
        ("3", "sdlc-design-approval", "design_baseline"),
    ]:
        target = "artifact" + phase
        l = Ledger(root, "agent", db["scope"])
        with closing(l.db):
            l.apply(
                dict(
                    op="artifact",
                    id=target,
                    skill=skill,
                    revision="LOGIN-1",
                    output=output,
                    source="demo",
                    digest=r["digests"][phase],
                )
            )
            l.apply(
                dict(
                    op="evidence",
                    id="E" + phase,
                    target=target,
                    check="spec",
                    result="PASS",
                    source="demo",
                    digest=sha(b"synthetic"),
                )
            )
            l.apply(
                dict(op="gate", id="G" + phase, target=target, evidence=["E" + phase])
            )
        l = Ledger(root, "owner", db["scope"])
        with closing(l.db):
            l.apply(
                dict(
                    op="approve",
                    id="A" + phase,
                    target=target,
                    receipt="simulation-only",
                    expires=4102444800,
                )
            )
        l = Ledger(root, "agent", db["scope"])
        with closing(l.db):
            l.apply(
                dict(
                    op="baseline",
                    id="B" + phase,
                    target=target,
                    approval="A" + phase,
                    seal="demo",
                )
            )
        db["features"]["LOGIN"]["seals"][phase] = "B" + phase
    save(root / REG, db)
    return db


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        db = setup(root)
        print("SIMULATION", cli(root, "gate", "LOGIN", root, "agent"))
        print(
            next(
                x
                for x in cli(
                    root, "report", "LOGIN", PKG / "examples/feature/mismatch.json"
                )["rows"]
                if x["path"] == "quota.limit"
            )
        )
        old = cli(root, "archive")["archive"]
        db["features"]["LOGIN"]["groups"]["quota"]["limit"] = 10
        save(root / REG, db)
        print(cli(root, "impact", old))
        try:
            cli(root, "gate", "LOGIN", root, "agent")
        except ValueError as e:
            print("BLOCKED", e)
        else:
            raise AssertionError("stale approval accepted")
