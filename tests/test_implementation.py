"""TRIP-01 synthetic integration scenario. No product test or human approval is implied."""

import json, sys, unittest, shutil, os
from pathlib import Path
import test_plan
from test_plan import ROOT, plan

sys.path.insert(0, str(ROOT / "skills/sdlc-implementation/scripts"))
import run as engine


class Trip(unittest.TestCase):
    setUpClass = classmethod(test_plan.Planning.setUpClass.__func__)
    seal = test_plan.Planning.seal

    def setUp(self):
        test_plan.Planning.setUp(self)
        self.seal()
        self.f = self.p.parent / "implementation"
        self.w = self.p.parent / "source"
        self.w.mkdir()
        plan.write(
            self.f / "inputs.json",
            dict(plan="../plan", source="../source", approvers=["owner"]),
        )
        self.r = engine.Run(self.f)
        self.i = 0

    def e(self, op, actor="dev", **kw):
        self.i += 1
        return self.r.run(
            "event", dict(id="E" + str(self.i), task=self.k, actor=actor, op=op, **kw)
        )

    def start(self, k="T01", **kw):
        self.k = k
        self.t = self.r.tasks[k]
        return self.e(
            "start",
            workspace="../source",
            profile=self.t["profile"],
            readiness_ref="demo",
            base_ref="demo-commit",
            **kw,
        )

    def modify(self):
        for name in self.t["outputs"]:
            plan.write(self.w / name, {"synthetic_change": self.i})

    def implement(self, **kw):
        self.modify()
        return self.e(
            "implement",
            reason="demo",
            kind="IMPLEMENTATION",
            diff_ref="diff",
            documentation_ref="docs",
            scope_check_ref="scope",
            **kw,
        )

    def rev(self):
        return engine.sha(engine.manifest(self.w))

    def reports(self, keys):
        expected = {
            v["id"]: v["expected"]
            for t in self.data["tasks"]
            for v in t["verification"]
        }
        out = {}
        for key in keys:
            report = f"reports/{self.i}-{key}.json"
            plan.write(self.f / report, dict(demo=key))
            out[key] = dict(
                method="demo",
                actual="demo",
                environment="demo",
                expected=expected.get(key, "demo"),
                report=report,
                result="PASSED",
                revision=self.rev(),
            )
        return out

    def verify(self):
        return self.e("verify", reports=self.reports(engine.checks(self.t)))

    def approve(self, actor="reviewer"):
        return self.e(
            "review",
            actor,
            revision=self.rev(),
            decision="APPROVED",
            review_ref="demo",
            done=True,
        )

    def complete(self, k):
        self.start(k)
        self.implement()
        self.verify()
        self.approve()

    def release(self):
        checks = self.r.run("status")["checks"]
        plan.write(
            self.f / "release.json",
            dict(
                version="1.0",
                build_ref="demo",
                rollback_ref="demo",
                scope_check_ref="demo",
                handoff_ref="demo",
                integrated_review_ref="demo",
                revision=self.rev(),
                limitations=[],
                conditions={
                    "C-01": dict(owner="QA", status="PENDING", evidence_ref="V03")
                },
                reports=self.reports(
                    set(sum(checks.values(), ["@build", "@compliance"]))
                ),
            ),
        )
        c = self.r.run("check")
        plan.write(
            self.f / "review.json",
            dict(
                **c,
                status="PASS",
                reviewer="qa-review",
                findings=[],
                review_ref="demo",
                at="2026-01-10T01:00:00Z",
            ),
        )
        a = self.r.run("review")
        plan.write(
            self.f / "approval.json",
            dict(
                **a,
                status="approved",
                by="owner",
                confirmation_ref="DEMO ONLY",
                at="2026-01-11T01:00:00Z",
            ),
        )
        self.assertEqual(self.r.run("seal"), self.r.run("verify"))

    def defect(self, status, **kw):
        self.k = "T01"
        self.e(
            "defect",
            actor="qa",
            defect="DEF-001",
            status=status,
            severity="MAJOR",
            reason="Nhóm đóng",
            evidence_ref="T03",
            **kw,
        )

    def test_trip(self):
        self.complete("T01")
        self.complete("T02")
        self.start("T03")
        self.implement()
        reports = self.reports(engine.checks(self.t))
        reports["V03"]["result"] = "FAILED"
        self.e("verify", reports=reports)
        for step in ["REPORTED", "TRIAGED", "CONFIRMED", "IN_PROGRESS"]:
            self.defect(step)
        with self.assertRaises(ValueError):
            self.e("reopen", reason="bug", impact_ref="T03")
        self.k = "T03"
        self.e("ready", reason="retest")
        self.k = "T01"
        self.e("reopen", reason="bug", impact_ref="T03")
        self.e("ready", reason="fix")
        self.start(new_evidence="DEF-001")
        fix = self.implement(defect="DEF-001")
        self.defect("FIXED", change_id=fix["id"])
        self.verify()
        self.approve()
        self.start("T03", new_evidence=fix["id"])
        self.implement()
        self.verify()
        self.approve()
        with self.assertRaises(ValueError):
            self.r.run("check")
        for step in ["VERIFIED", "CLOSED"]:
            self.defect(step, regression_ref="V03")
        self.release()
        self.assertEqual(len(self.r.run("executions")), 5)
        self.assertEqual(len(self.r.run("trace", "DEF-001")), 1)
        if os.environ.get("SDLC_DEMO_EXPORT"):
            p = Path(os.environ["SDLC_DEMO_EXPORT"])
            for name in ["executions", "trace", "history"]:
                plan.write(p / (name + ".json"), self.r.run(name))
            shutil.copytree(self.f / "baseline", p / "baseline")
        with self.assertRaises(ValueError):
            self.e("reopen", reason="test", impact_ref="T03")
        plan.write(self.f / "baseline/handoff.json", {})
        with self.assertRaises(ValueError):
            self.r.run("verify")

    def test_stale_code(self):
        self.start()
        self.implement()
        self.modify()
        with self.assertRaises(ValueError):
            self.verify()

    def test_out_of_scope(self):
        self.start()
        (self.w / "other").touch()
        with self.assertRaises(ValueError):
            self.implement()
        self.assertEqual(self.r.run("status")["status"]["T01"], "IN_PROGRESS")

    def test_report_tamper(self):
        self.start()
        self.implement()
        v = self.verify()
        (self.f / v["evidence"]["V01"]["report"]).write_text("tampered")
        with self.assertRaises(ValueError):
            self.approve()

    def test_missing_and_review(self):
        self.start()
        self.implement()
        with self.assertRaises(ValueError):
            self.e("verify", reports=self.reports(["V01"]))
        self.verify()
        with self.assertRaises(ValueError):
            self.approve("dev")
        self.e(
            "review",
            "qa",
            decision="CHANGES_REQUESTED",
            reason="change",
            review_ref="demo",
        )
        self.e("ready", reason="change")
        with self.assertRaises(ValueError):
            self.start()

    def test_pause(self):
        self.start()
        self.e(
            "pause",
            reason="interrupted",
            checkpoint=dict(
                completed=[],
                remaining=["task"],
                issues=[],
                verification=[],
                next_action="review diff",
            ),
            usage=dict(tokens=50, tool_calls=1, basis="estimated"),
        )
        self.e("ready", reason="resume", reconciliation_ref="check")
        self.start(new_evidence="check")
        self.assertEqual(self.r.run("status")["total_tokens"], 50)

    def test_isolation(self):
        row = self.start()
        self.assertEqual(self.r.run("event", row["input"]), row)
        with self.assertRaises(ValueError):
            self.start("T02")
        with self.assertRaises(ValueError):
            self.r.run("event", dict(row["input"], actor="other"))

    def test_defect(self):
        self.defect("REPORTED")
        with self.assertRaises(ValueError):
            self.defect("CLOSED")

    def test_release_drift(self):
        for k in self.r.tasks:
            self.complete(k)
        self.release()
        (self.w / "new").touch()
        with self.assertRaises(ValueError):
            self.r.run("verify")

    def test_failed_report(self):
        self.start()
        self.implement()
        reports = self.reports(engine.checks(self.t))
        reports["V01"]["result"] = "SKIPPED"
        self.e("verify", reports=reports)
        self.assertEqual(self.r.run("status")["status"]["T01"], "VERIFICATION_FAILED")

    def test_no_mixed_writer(self):
        self.start()
        with self.assertRaises(ValueError):
            plan.execution(
                self.p,
                self.data,
                self.digest,
                "event",
                dict(actor="dev", task="T01", id="external", to="IMPLEMENTED"),
            )

    def test_registry(self):
        self.complete("T01")
        self.assertEqual(self.r.run("evidence")["E3/V01"]["state"], "CURRENT")
        self.modify()
        self.assertEqual(self.r.run("evidence")["E3/V01"]["state"], "STALE")
        self.e("reopen", reason="review", impact_ref="T03")
        self.assertEqual(self.r.run("evidence")["E3/V01"]["state"], "SUPERSEDED")

    def test_base_ref(self):
        self.k = "T01"
        with self.assertRaises(ValueError):
            self.e(
                "start",
                workspace="../source",
                profile="backend",
                base_ref="new",
                readiness_ref="demo",
            )
