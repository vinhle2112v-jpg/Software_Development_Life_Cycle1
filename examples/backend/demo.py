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
    save(root / PROFILE, dict(profile, backend_review=True))
    d = eng["draft"](root)
    d.update(
        problem="Giới hạn đăng nhập theo tài khoản trên một instance thử nghiệm",
        evidence=["DEMO-LIMIT-1"],
        alternatives=[
            dict(
                option="database",
                benefit="Tận dụng kho có sẵn",
                cost="Ghi khi xác thực",
                risk="Tranh chấp",
                operations="Dọn dữ liệu hết hạn",
            ),
            dict(
                option="cache",
                benefit="Giảm ghi DB",
                cost="Thêm dịch vụ",
                risk="Mất trạng thái",
                operations="Cần giám sát kho",
            ),
        ],
        selected="database",
        simplest="database",
        why="Tải giả định nằm trong ngân sách DB",
        revisit="Khi p95 vượt ngân sách hoặc đổi số replica",
    )
    d["backend"] = load(PKG / "examples/backend/login-review.json")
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
    for k, r in d["backend"].items():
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
    save(root / ".spec/backend-results/LOGIN.json", document)
    return db, info, document


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        db, info, doc = setup(root)
        print("SIMULATION", backend.results(root, info, doc, "build1")["status"])
        (root / "be-08.txt").write_text("changed", encoding="utf-8")
        x = backend.results(root, info, doc, "build1")
        print(x["status"], "be-08", x["checks"]["be-08"])
        assert x["status"] == "BLOCKED"
