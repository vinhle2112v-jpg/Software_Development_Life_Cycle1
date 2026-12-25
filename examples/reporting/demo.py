"""Synthetic local reviewer workflow. No credentials or external tools."""

from pathlib import Path
import sys, tempfile, json

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/sdlc"))
from core.engine import *
from core.reporting import review, md
from examples.demo import example_data

scope = "SAMPLE"
rules = [
    dict(id=k, kind=kind, text=t, check=c, skill="sdlc-research")
    for k, kind, t, c in [
        ("FR-01", "requirement", "Có kết luận đối với câu hỏi đã chốt", "spec"),
        ("BR-01", "rule", "Mỗi kết luận có nguồn đối chiếu", "sources"),
        ("AC-01", "acceptance", "Nêu rõ giới hạn của kết quả", "limitations"),
    ]
]


def setup(path):
    p = example_data("policy")
    p["actors"]["owner"]["skills"] = ["sdlc"]
    for a in p["actors"].values():
        a["scopes"] = [scope]
    p["reporting"] = {scope: dict(baseline="BL", rules=rules)}
    Path(path, "policy.json").write_bytes(encoded(p))
    a, h = [Ledger(path, k, scope) for k in ["agent", "owner"]]
    for e in example_data("seed"):
        (h if e["op"] in ["constitution", "profile", "policy"] else a).apply(e)
    a.apply(
        dict(
            op="artifact",
            id="RULES",
            skill="sdlc-research",
            output="findings",
            revision="1",
            source="simulation",
            digest=digest(rules),
        )
    )
    evidence(a, "E0", "RULES", "spec", "PASS")
    a.apply(dict(op="gate", id="G0", target="RULES", evidence=["E0"]))
    h.apply(
        dict(
            op="approve",
            id="AP",
            target="RULES",
            receipt="simulated",
            expires=4102444800,
        )
    )
    a.apply(dict(op="baseline", id="BL", target="RULES", approval="AP", seal="demo"))
    return a, h


def evidence(a, id, target, check, result):
    a.apply(
        dict(
            id=id,
            op="evidence",
            target=target,
            check=check,
            result=result,
            source="simulated/" + id,
            digest=digest([id, target, check, result]),
        )
    )


def execute(a, rid="R1", passed=False):
    def act(e):
        return run(
            a,
            dict(example("project"), scope=scope, id="DEMO"),
            dict(
                example("request"),
                scope=scope,
                id=rid,
                text="Nghiên cứu tính tương thích của định dạng",
            ),
            example("adapter"),
            e,
        )

    act(example_data("create"))
    d = act(example_data("dispatch"))["run"]["dispatch"]
    out = "OUT" + rid
    a.apply(
        dict(
            op="artifact",
            id=out,
            skill="sdlc-research",
            output="research",
            revision=rid,
            source="synthetic",
            digest=digest(out),
        )
    )
    for r in rules:
        evidence(
            a,
            rid + r["id"],
            out,
            r["check"],
            "FAIL" if r["id"] == "BR-01" and not passed else "PASS",
        )
    a.apply(dict(op="gate", id="G" + rid, target=out, evidence=[rid + "FR-01"]))
    a.apply(dict(op="link", id="L" + rid, target=d, other=out, relation="result"))
    return act(
        dict(
            op="return",
            seq=2,
            dispatch=d,
            inputs=example_data("dispatch")["inputs"],
            status="COMPLETED",
            domain_status="PASS",
            output=out,
        )
    )


def request(report, id, action, reason="Đã đối chiếu hồ sơ", **extra):
    return dict(
        version="1.0",
        scope=scope,
        id=id,
        report_id=report["report_id"],
        revision=report["revision"],
        digest=report["digest"],
        action=action,
        reason=reason,
        receipt="simulated-" + id,
        **extra
    )


def demo(path, export=None):
    a, h = setup(path)
    try:
        execute(a)
        first = review(h, "aggregate", "@DEMO", dict(level="feature", runs=["R1"]))
        fb = request(
            first,
            "FB1",
            "FIX",
            "Bổ sung nguồn và kiểm chứng lại",
            rule="BR-01",
            reference="NONE",
        )
        second = review(h, "feedback", "@DEMO", fb)
        execute(a, "R2", True)
        third = review(
            h,
            "rework",
            "@DEMO",
            dict(digest=second["digest"], replace="R1", **{"with": "R2"}),
        )
        fourth = review(
            h,
            "feedback",
            "@DEMO",
            request(third, "FB2", "RESOLVE", reference="FB1", rule="BR-01"),
        )
        decision = request(fourth, "ACCEPT1", "ACCEPTED", conditions=[])
        last = review(h, "acceptance", "@DEMO", decision)
        if export:
            for name, value in dict(
                feedback=fb,
                acceptance=decision,
                report=last,
                compliance=last["matrix"],
                delta=third["delta"],
                rules=rules,
            ).items():
                (export / (name + ".json")).write_text(
                    json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            (export / "review.md").write_text(
                md(first, "REP-3")
                + "\n\n---\n\n"
                + md(third, "REP-2")
                + "\n\n---\n\n"
                + md(last, "REP-1"),
                encoding="utf-8",
            )
        return review(h, "history", "@DEMO")
    finally:
        a.db.close()
        h.db.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        for x in demo(t, Path(__file__).parent if "--export" in sys.argv else None):
            print(
                x["revision"],
                x["execution_status"],
                x["compliance_status"],
                x["acceptance_status"],
            )
