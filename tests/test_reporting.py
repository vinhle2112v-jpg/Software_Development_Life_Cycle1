import unittest, sys, tempfile, sqlite3, importlib.util
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "report_sample", root / "examples/reporting/demo.py"
)
sample = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sample)
from core.reporting import *
from core.engine import run, example


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.h = sample.setup(tmp.name)
        for l in [self.a, self.h]:
            self.addCleanup(l.db.close)

    def build(self, passed=True):
        sample.execute(self.a, passed=passed)
        return review(self.h, "report", "R1")

    def approve(self, r, **opt):
        return review(
            self.h,
            "acceptance",
            "R1",
            dict(sample.request(r, "A", "ACCEPTED", conditions=[]), **opt),
        )

    def feedback(self, r, **opt):
        return review(
            self.h,
            "feedback",
            "R1",
            dict(sample.request(r, "F", "FIX", rule="BR-01", reference="NONE"), **opt),
        )

    def test_auto(self):
        x = sample.execute(self.a)
        self.assertEqual(x["report"]["compliance_status"], "NON_COMPLIANT")
        self.assertEqual(x["run"]["status"], "COMPLETED")

    def test_block(self):
        with self.assertRaisesRegex(ValueError, "not eligible"):
            self.approve(self.build(False))

    def test_valid(self):
        x = self.approve(self.build())
        self.assertEqual(x["acceptance_status"], "ACCEPTED")
        self.assertEqual(x["revision"], 2)

    def test_schema(self):
        x = self.build()
        self.assertEqual(set(x["sections"]), set(TYPES))
        self.assertEqual(len(x["sections"]), 16)
        with self.assertRaises(ValueError):
            validate_contract("report", dict(x, version="9.0"))

    def test_wrong_digest(self):
        with self.assertRaisesRegex(ValueError, "wrong report"):
            self.approve(self.build(), digest="wrong")

    def test_old_revision(self):
        x = self.build()
        self.feedback(x)
        with self.assertRaisesRegex(ValueError, "wrong report"):
            self.approve(x)

    def test_independence(self):
        x = self.build()
        with self.assertRaisesRegex(ValueError, "human reviewer"):
            review(
                self.a,
                "acceptance",
                "R1",
                sample.request(x, "A", "ACCEPTED", conditions=[]),
            )

    def test_unresolved(self):
        x = self.feedback(self.build())
        with self.assertRaisesRegex(ValueError, "not eligible"):
            self.approve(x)

    def test_evidence(self):
        x = self.feedback(self.build())
        with self.assertRaisesRegex(ValueError, "fresh passing"):
            self.feedback(x, id="F2", action="RESOLVE", reference="F")

    def test_routing(self):
        x = self.feedback(self.build(), action="CHANGE")
        self.assertEqual(x["actions"][-1]["route"], "sdlc-change-request")

    def test_stale(self):
        x = self.build()
        sample.evidence(self.a, "new", "OUTR1", "sources", "FAIL")
        with self.assertRaisesRegex(ValueError, "STALE"):
            self.approve(x)
        updated = review(self.h, "report", "R1")
        self.assertEqual(updated["compliance_status"], "NON_COMPLIANT")
        self.assertEqual(updated["delta"]["changed"], ["BR-01 SATISFIED → VIOLATED"])

    def test_approval_revocation(self):
        self.approve(self.build())
        self.h.apply(dict(id="REVOKE", op="revoke", target="AP", reason="withdrawn"))
        x = review(self.h, "report", "R1")
        self.assertEqual(x["compliance_status"], "UNVERIFIED")
        self.assertEqual(x["acceptance_status"], "PENDING_REVIEW")

    def test_reopen(self):
        x = self.approve(self.build())
        self.assertEqual(
            self.approve(x, id="B", action="REOPENED")["acceptance_status"], "REOPENED"
        )

    def test_conditional(self):
        x = self.build()
        with self.assertRaises(ValueError):
            self.approve(x, action="CONDITIONALLY_ACCEPTED")
        self.assertEqual(
            self.approve(
                x, action="CONDITIONALLY_ACCEPTED", conditions=["check next release"]
            )["acceptance_status"],
            "CONDITIONALLY_ACCEPTED",
        )

    def test_reject(self):
        x = self.approve(self.build(), action="REJECTED")
        with self.assertRaises(ValueError):
            self.approve(x, id="C")

    def test_immutable(self):
        self.build()
        with self.assertRaises(sqlite3.IntegrityError):
            self.h.db.execute("DELETE FROM reports")

    def test_depth(self):
        x = self.build()
        self.assertIn("BR-01", md(x, "REP-2"))
        self.assertGreater(len(md(x, "REP-3")), len(md(x, "REP-0")))

    def test_level(self):
        self.build()
        for k in C["levels"]:
            r = review(self.h, "aggregate", "@" + k, dict(level=k, runs=["R1"]))
            self.assertEqual(k, r["level"])

    def test_group(self):
        self.build()
        sample.execute(self.a, "R2", False)
        r = review(self.h, "aggregate", "@F", dict(level="feature", runs=["R1", "R2"]))
        self.assertEqual(r["matrix"]["rows"][1]["status"], "VIOLATED")
        with self.assertRaises(ValueError):
            review(self.h, "aggregate", "@F", dict(level="feature", runs=["R1"]))

    def test_demo(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(
                [x["acceptance_status"] for x in sample.demo(folder)],
                [
                    "PENDING_REVIEW",
                    "CHANGES_REQUESTED",
                    "CHANGES_REQUESTED",
                    "PENDING_REVIEW",
                    "ACCEPTED",
                ],
            )

    def test_pause(self):
        def act(e):
            return run(
                self.a,
                dict(example("project"), scope=sample.scope),
                dict(example("request"), scope=sample.scope),
                example("adapter"),
                e,
            )

        act(sample.example_data("create"))
        act(sample.example_data("dispatch"))
        x = act(dict(op="pause", seq=2, external="UNKNOWN"))
        self.assertEqual(x["report"]["execution_status"], "RECONCILING")

    def test_repeated_history(self):
        x = self.build()
        self.assertEqual(x, review(self.h, "revision", "R1", 1))
        self.assertEqual(x, review(self.h, "report", "R1"))
