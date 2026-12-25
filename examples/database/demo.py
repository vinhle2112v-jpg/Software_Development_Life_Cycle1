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
    for layer, projection in load(PKG / "examples/database/maps.json").items():
        save(root / f".spec/data-maps/LOGIN/{layer}.json", projection)
    profile = dispatch(root, "engineering", "init")
    save(root / PROFILE, dict(profile, database_review=True))
    d = eng["draft"](root)
    d.update(
        problem="Giới hạn email theo đặc tả",
        why="Ràng buộc tại nơi ghi trong lab",
        evidence=["SIM-DATA"],
    )
    d["database"] = load(PKG / "examples/database/login-review.json")
    d.update(
        alternatives=[
            dict(option=x, benefit=b, cost=c, risk=r, operations=o)
            for x, b, c, r, o in [
                (
                    "SQLite",
                    "Triển khai cục bộ",
                    "Một tệp",
                    "Giới hạn ghi đồng thời",
                    "Backup tệp nhất quán",
                ),
                (
                    "Postgres",
                    "Nhiều kết nối",
                    "Dịch vụ riêng",
                    "Tăng công vận hành",
                    "Theo dõi pool",
                ),
            ]
        ],
        simplest="SQLite",
        selected="SQLite",
        revisit="Khi mở rộng nhiều máy",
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
    for k, r in d["database"]["groups"].items():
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
    save(root / ".spec/database-results/LOGIN.json", document)
    return db, info, document


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        db, info, doc = setup(root)
        print("SIMULATION", database.results(root, info, doc, "build1")["status"])
        (root / "db-06.txt").write_text("changed", encoding="utf-8")
        x = database.results(root, info, doc, "build1")
        print(x["status"], "db-06", x["checks"]["db-06"])
        assert x["status"] == "BLOCKED"
