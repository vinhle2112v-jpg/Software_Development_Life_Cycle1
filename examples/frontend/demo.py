"""Offline simulation. No requests or deployments are made."""

import sys, tempfile, runpy
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PKG / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch

eng = runpy.run_path(str(PKG / "examples/engineering/demo.py"))


def prepare(root):
    db = eng["setup_feature"](root)
    profile = dispatch(root, "engineering", "init")
    save(root / PROFILE, dict(profile, frontend_review=True))
    d = eng["draft"](root)
    d.update(
        problem="Tránh lưu trạng thái mật khẩu ngoài form",
        why="Trạng thái tạm chỉ dùng tại form đăng nhập",
        evidence=["SIM-LOGIN-FORM"],
    )
    d["frontend"] = load(PKG / "examples/frontend/login-review.json")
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
    for k, r in d["frontend"].items():
        if r["action"] == "EXCLUDE":
            continue
        file = k + ".txt"
        (root / file).write_text("SIMULATION " + r["test"], encoding="utf-8")
        document["results"][k] = dict(
            test=r["test"],
            result="PASS",
            browser="SIMULATION",
            viewport="320x720",
            file=file,
            sha256=sha((root / file).read_bytes()),
        )
    save(root / ".spec/frontend-results/LOGIN.json", document)
    return db, info, document


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        db, info, doc = setup(root)
        print("SIMULATION", frontend.results(root, info, doc, "build1")["status"])
        (root / "fe-18.txt").write_text("changed", encoding="utf-8")
        x = frontend.results(root, info, doc, "build1")
        print(x["status"], "fe-18", x["checks"]["fe-18"])
        assert x["status"] == "BLOCKED"
