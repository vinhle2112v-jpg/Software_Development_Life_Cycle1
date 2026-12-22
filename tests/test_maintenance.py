"""Offline Phase 7 contracts, gates and integration with a sealed Phase 6 fixture."""

import sys, unittest, copy, tempfile, sqlite3
from pathlib import Path
import test_release
from test_plan import ROOT

sys.path.insert(0, str(ROOT / "examples/maintenance-trip"))
from demo import Trip, m, PLAN, CFG


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.t = Trip(temp.name)
        self.db = self.t.cli

    def test_reopen(self):
        t = self.t
        t.complete()
        t.evaluate()
        t.learn()
        original = t.close()
        self.assertEqual(original, t.query("verify"))
        self.assertEqual(t.query("changes")["gates"], list(range(1, 11)))
        self.assertNotIn("scope", t.query("delta"))
        self.assertEqual(t.reopen()["cycle"], 2)
        self.assertEqual(self.db.run("verify", "CR-001", 1), original)
        with self.assertRaises(ValueError):
            t.send("triage", issue_id="ISSUE-01", cycle=1)
        t.analyze()
        t.approve("REJECTED")
        t.close("REJECTED")
        self.assertEqual(t.query("verify")["outcome"], "REJECTED")
        self.assertEqual(self.db.run("verify", "CR-001", 1), original)

    def test_decline(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve("REJECTED")
        with self.assertRaises(ValueError):
            t.start()
        t.close("REJECTED")
        self.assertEqual(t.query("delta"), {})

    def test_partial(self):
        t = self.t
        t.complete()
        t.evaluate("PARTIALLY_EFFECTIVE", "FAIL")
        t.learn()
        with self.assertRaises(ValueError):
            t.close()
        with self.assertRaises(ValueError):
            t.close("PARTIAL_ACCEPTED")
        t.close("PARTIAL_ACCEPTED", owner="team", followup_ref="BL-01")

    def test_missing(self):
        t = self.t
        t.complete()
        with self.assertRaises(ValueError):
            t.evaluate(results={})
        with self.assertRaises(ValueError):
            t.evaluate(verdict="FAIL")
        t.evaluate("INSUFFICIENT_EVIDENCE", "UNKNOWN")
        self.assertEqual(t.query()["status"], "OBSERVING")
        with self.assertRaises(ValueError):
            t.close()
        t.evaluate()
        with self.assertRaises(ValueError):
            t.close()

    def test_rollback(self):
        t = self.t
        t.complete()
        t.evaluate("REGRESSION_DETECTED", "REGRESSION")
        t.learn()
        with self.assertRaises(ValueError):
            t.close()
        t.close(
            "ROLLED_BACK", owner="team", followup_ref="INC-001", recovery_ref="RB-01"
        )
        self.assertNotIn("release", t.query("delta"))

    def test_bad_route(self):
        t = self.t
        t.setup()
        t.send("triage", issue_id="ISSUE-01")
        with self.assertRaises(ValueError):
            t.send(
                "analyze",
                assessment_ref="demo",
                coverage_ref="demo",
                rationale="demo",
                route={"phases": [5]},
            )

    def test_role(self):
        t = self.t
        t.setup()
        t.analyze()
        with self.assertRaises(ValueError):
            t.send(
                "approve",
                actor="maintainer",
                digest=t.query()["digest"],
                decision="APPROVED",
                receipt="demo",
                reason="demo",
            )
        t.approve()
        t.start()
        with self.assertRaises(ValueError):
            t.phase(5)
        with self.assertRaises(ValueError):
            t.phase(2, actor="qa")

    def test_deferred(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve("DEFERRED")
        with self.assertRaises(ValueError):
            t.start()
        t.send(
            "analyze",
            route=t.query("route"),
            assessment_ref="new",
            coverage_ref="new",
            rationale="new",
        )
        t.approve()
        t.start()

    def test_impact(self):
        t = self.t
        t.setup()
        t.send(
            "links",
            record=dict(
                id="edge",
                source="REL-OLD",
                target="BRL-01",
                relation="HARD",
                reason="cycle",
            ),
        )
        t.send(
            "links",
            record=dict(
                id="soft",
                source="T01",
                target="API",
                relation="SOFT",
                reason="possible",
            ),
        )
        result = t.query("impact")["affected"]
        self.assertEqual(result["BRL-01"]["status"], "STALE")
        self.assertEqual(result["API"]["status"], "CHECK_IMPACT")
        self.assertEqual(result["REL-OLD"]["path"][0], "BRL-01")
        self.assertTrue(self.db.run("trace", "EV-01")["relationships"])

    def test_invalidated(self):
        t = self.t
        t.setup()
        t.analyze()
        t.send(
            "links",
            record=dict(
                id="new",
                source="BRL-01",
                target="BRL-04",
                relation="HARD",
                reason="new",
            ),
        )
        with self.assertRaises(ValueError):
            t.approve()
        t.send("invalidate", reason="New scope")
        self.assertEqual(t.query()["gates"], [1, 2])

    def test_tamper(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve("REJECTED")
        t.close("REJECTED")
        m.write(t.f / "changes/CR-001/1/baseline/change.json", {})
        with self.assertRaises(ValueError):
            t.reopen()

    def test_history_integrity(self):
        t = self.t
        t.setup()
        with sqlite3.connect(t.f / "maintenance.sqlite") as conn:
            conn.execute("UPDATE ledger SET digest='bad' WHERE seq=1")
        with self.assertRaises(ValueError):
            self.db.run("status")

    def test_duplicates(self):
        t = self.t
        t.setup()
        event = self.db.run("history")[0]["event"]
        self.db.run("event", event)
        self.assertEqual(self.db.run("status")["events"], 8)
        with self.assertRaises(ValueError):
            self.db.run("event", dict(event, extra="conflict"))

    def test_budget(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve()
        t.start()
        with self.assertRaises(ValueError):
            t.phase(2, usage=dict(tokens=22000, minutes=30))
        t.send(
            "checkpoint",
            revision="r",
            next_action="replan",
            usage=dict(tokens=22000, minutes=30),
        )
        with self.assertRaises(ValueError):
            t.phase(2)

    def test_no_release(self):
        t = self.t
        t.c.update(category="DOCUMENTATION", level="L0", release_required=False)
        t.complete()
        self.assertEqual(t.query("changes")["phases"], [4, 5])
        self.assertEqual(t.query()["status"], "IMPLEMENTED")

    def test_due(self):
        t = self.t
        sched = dict(
            id="SCH",
            owner="ops",
            next_due="2020-01-01T00:00:00Z",
            trigger="quarterly",
            source_ref="policy",
            status="ACTIVE",
        )
        row = t.send("schedule", record=sched)
        self.assertEqual(self.db.run("due")[0]["id"], "SCH")
        with self.assertRaises(ValueError):
            t.send("schedule", record=sched)
        t.send(
            "schedule",
            record=dict(
                sched,
                next_due="2099-01-01T00:00:00Z",
                last_result="pass",
                evidence_ref="test",
            ),
            reason="run",
            previous_digest=row["digest"],
        )
        self.assertEqual(self.db.run("due", "2026-01-01T00:00:00Z"), [])

    def test_knowledge(self):
        t = self.t
        k = dict(
            id="KN-1",
            topic="Rule",
            summary="old",
            source_ref="BRL-01",
            version="1",
            review_due="2099-01-01T00:00:00Z",
        )
        t.send("knowledge", record=k)
        t.send("knowledge", record=dict(k, id="KN-2", supersedes="KN-1", summary="new"))
        self.assertEqual(self.db.run("knowledge", "KN-1")["status"], "SUPERSEDED")
        self.assertEqual(len(self.db.run("knowledge")), 1)

    def test_evidence(self):
        t = self.t
        t.complete()
        t.evaluate()
        t.learn()
        next((t.f / "reports").iterdir()).write_text("fake")
        with self.assertRaises(ValueError):
            t.close()

    def test_batch_atomic(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve()
        bad = copy.deepcopy(PLAN)
        bad["change_refs"].append(dict(change_id="CR-002", cycle=1))
        with self.assertRaises((KeyError, ValueError)):
            t.start(bad)
        self.assertEqual(t.query()["status"], "APPROVED")

    def test_lifecycle(self):
        t = self.t
        a = dict(
            id="API1",
            subject="api",
            owner="ops",
            authority_ref="demo",
            evidence_ref="ev",
            status="ACTIVE",
        )
        row = t.send("lifecycle", record=a)
        with self.assertRaises(ValueError):
            t.send(
                "lifecycle",
                record=dict(a, status="REMOVED"),
                reason="skip",
                previous_digest=row["digest"],
            )

    def test_revised_contract(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve()
        t.send(
            "invalidate", reason="Change scope", contract=dict(t.c, category="SCOPE")
        )
        self.assertEqual(t.query("route")["entry"], 1)
        with self.assertRaises(ValueError):
            t.start()

    def test_multi_plan(self):
        t = self.t
        t.setup()
        t.analyze()
        t.approve()
        t.send("plan", contract=PLAN)
        t.send("plan", contract=dict(PLAN, maintenance_id="MNT-002"))
        self.assertEqual(len(t.query("changes")["plans"]), 2)

    def test_issue_changed(self):
        t = self.t
        t.setup()
        t.analyze()
        issue = self.db.run("issues", "ISSUE-01")
        t.send(
            "issues",
            record=dict(issue, severity="HIGH"),
            reason="new evidence",
            previous_digest=m.sha(issue),
        )
        with self.assertRaises(ValueError):
            t.approve()

    def test_outside_window(self):
        t = Trip(self.t.f, dict(CFG, simulation=False))
        t.setup()
        t.analyze()
        t.approve()
        with self.assertRaisesRegex(ValueError, "window"):
            t.start(
                dict(
                    PLAN,
                    window_start="2000-01-01T00:00:00Z",
                    window_end="2000-02-01T00:00:00Z",
                )
            )


class ImportRelease(unittest.TestCase):
    def test_verified_release(self):
        cls = test_release.ReleaseTests
        cls.setUpClass()
        self.addCleanup(cls.doClassCleanups)
        r = cls("test_release")
        r.setUp()
        self.addCleanup(r.doCleanups)
        r.launch()
        for n in [5, 25, 100]:
            r.stage(n)
        r.close()
        t = Trip(r.p / "maintenance", dict(CFG, simulation=False))
        t.c.update(
            category="OPERATIONS",
            level="L2",
            current="Previously installed client",
            desired="Deploy verified release",
        )
        t.c["baseline_before"]["release"] = "1.1.0"
        t.setup()
        t.analyze()
        t.approve()
        t.start(
            dict(
                PLAN,
                target_version="1.2.0",
                window_start="2000-01-01T00:00:00Z",
                window_end="2099-01-01T00:00:00Z",
            )
        )
        with self.assertRaises((KeyError, ValueError)):
            t.phase(6, revision="1.2.0", release_id="REL-001")
        receipt = t.send("import-release", path="../release")
        t.phase(6, revision="1.2.0", release_id="REL-001", receipt=receipt["checksum"])
        self.assertEqual(t.query()["status"], "RELEASED")
        self.assertTrue(t.cli.run("trace", "REL-001")["relationships"])
