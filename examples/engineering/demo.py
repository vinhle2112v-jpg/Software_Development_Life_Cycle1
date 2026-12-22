"""Synthetic engineering approvals in a temporary project only."""

import sys, runpy, tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PKG / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

setup_feature = runpy.run_path(str(PKG / "examples/feature/demo.py"))["setup"]


def draft(root):
    d = dispatch(root, "engineering", "template", "LOGIN")
    d.update(
        problem="Điều phối trạng thái chờ của form",
        evidence=["DEMO-UX-1"],
        alternatives=[
            dict(
                option="local",
                benefit="Cô lập trong form",
                cost="1 component",
                risk="Mất trạng thái khi rời trang",
                operations="Không cần đồng bộ",
            ),
            dict(
                option="shared",
                benefit="Đồng bộ nhiều màn hình",
                cost="Thêm store",
                risk="Dữ liệu cũ",
                operations="Xóa khi rời phiên",
            ),
        ],
        selected="local",
        simplest="local",
        why="Chỉ form này dùng trạng thái chờ",
        why_not_simplest="N/A",
        revisit="Khi cần đồng bộ nhiều màn hình",
        owner="demo-owner",
        review_by="2099-01-01",
    )
    return d


def setup(root):
    db = setup_feature(root)
    dispatch(root, "engineering", "init")
    doc = draft(root)
    save(root / "decision.json", doc)
    e = dispatch(
        root, "engineering", "record", "LOGIN", root, "agent", root / "decision.json"
    )
    l = Ledger(root, "owner", db["scope"])
    with closing(l.db):
        l.apply(
            dict(
                op="approve",
                id="AP-ENG",
                target=e["id"],
                receipt="simulation-only",
                expires=4102444800,
            )
        )
    dispatch(root, "engineering", "bind", "LOGIN", root, "agent", e["source"], "AP-ENG")
    return db, e


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        db, event = setup(root)
        result = dispatch(root, "engineering", "gate", "LOGIN", root, "agent")
        print(
            "SIMULATION",
            result["review"],
            result["decision"],
            result["choice"],
            len(result["resources"]),
        )
        print(
            "L2",
            list(
                dispatch(root, "feature", "context", "LOGIN", "sdlc-api-design")[
                    "engineering"
                ]["items"]
            ),
        )
        db["features"]["LOGIN"]["groups"]["quota"]["limit"] = 8
        save(root / REG, db)
        try:
            dispatch(root, "engineering", "gate", "LOGIN", root, "agent")
        except ValueError as exc:
            print("BLOCKED", exc)
        else:
            raise AssertionError("stale decision was usable")
