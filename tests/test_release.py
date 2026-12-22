"""Synthetic TRIP-01 release scenarios. No provider or credentials."""

from pathlib import Path
import sys, unittest, json, shutil, tempfile, os
from datetime import timedelta
import test_implementation
from test_plan import ROOT, plan

sys.path.insert(0, str(ROOT / "skills/sdlc-release/scripts"))
import release as rel


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_implementation.Trip.setUpClass()
        cls.addClassCleanup(test_implementation.Trip.doClassCleanups)
        fixture = test_implementation.Trip("test_trip")
        fixture.setUp()
        cls.addClassCleanup(fixture.doCleanups)
        for k in fixture.r.tasks:
            fixture.complete(k)
        fixture.release()
        cls.base = fixture.f.parent

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)
        shutil.copytree(self.base, self.p, dirs_exist_ok=True)
        self.f = self.p / "release"
        self.ops = self.p / "operations"
        plan.write(
            self.ops / "authority.json",
            dict(operators=["ops"], reviewers=["qa"], approvers=["owner"]),
        )
        plan.write(
            self.f / "inputs.json",
            dict(operations="../operations", implementation="../implementation"),
        )
        artifact = self.f / "artifacts/app.txt"
        artifact.parent.mkdir()
        artifact.write_text("Synthetic TRIP-01 package")
        self.target = dict(
            id="prod",
            identity="demo/project/prod",
            owner="team",
            configuration_ref="CFG-01",
            previous_version="1.1.0",
            snapshot_ref="SNAP-0",
            recovery_ref="RP-0",
            stages=[dict(percent=n, samples=10, seconds=0) for n in [5, 25, 100]],
        )
        self.data = dict(
            contract_version="1.0",
            release_id="REL-001",
            scope_id="TRIP-01",
            version="1.2.0",
            release_type="FEATURE",
            previous_release="REL-000",
            plan_ref="PLAN",
            impact_ref="IMPACT",
            implementation_checksum=plan.read(
                self.p / "implementation/baseline/checksum.json"
            )["checksum"],
            risk_level="L3",
            artifacts=[
                dict(
                    id="A1",
                    path="artifacts/app.txt",
                    provenance_ref="BUILD",
                    digest=rel.imp.digest(artifact),
                )
            ],
            targets=[self.target],
            migration=False,
            limits=dict(
                max_error_percent=1,
                max_p95_ms=500,
                max_integrity_errors=0,
                max_cost=100,
                max_age_seconds=600,
            ),
            requirements=["FR-01"],
            changes=["E2", "E6", "E10"],
        )
        self.i = 0
        self.env = "prod"
        self.load()

    def load(self):
        plan.write(self.f / "release.json", self.data)
        self.r = rel.Release(self.f)

    def e(self, op, **kw):
        self.i += 1
        x = dict(
            id=self.data["release_id"] + "-E" + str(self.i),
            environment=self.env,
            op=op,
            digest=self.r.digest,
            actor={
                "ready": "qa",
                "grant": "owner",
                "revoke": "owner",
                "close": "owner",
            }.get(op, "ops"),
        )
        if (
            op
            in "unknown result reconcile verify_deployment promote sample rollback recover".split()
        ):
            x["deployment_id"] = self.env + "-D1"
        if (
            op
            in "ready result reconcile verify_deployment sample incident resolve close runtime".split()
        ):
            path = "reports/" + x["id"] + ".json"
            plan.write(self.f / path, dict(simulation=True, op=op))
            x["evidence"] = dict(
                path=path,
                observed_at=rel.utc().isoformat(),
                valid_until=(rel.utc() + timedelta(hours=1)).isoformat(),
            )
        x.update(kw)
        return self.r.run("event", x)

    def ready(self, **kw):
        args = dict(
            checks={k: "demo-" + k for k in self.r.req},
            decision="PASS",
            blockers=[],
            conditions={"C-01": "demo-V03"},
            review_ref="QA-review",
            identity="demo/project/" + self.env,
            configuration_ref="CFG-01",
            recovery_ref="RP-0",
        )
        args.update(kw)
        return self.e("ready", **args)

    def grant(self, cap=100, **kw):
        args = dict(
            actions=["deploy", "rollout", "recover", "rollback"],
            operator="ops",
            receipt="DEMO",
            cap=cap,
            until=(rel.utc() + timedelta(hours=1)).isoformat(),
        )
        args.update(kw)
        self.g = self.e("grant", **args)["event"]["id"]

    def begin(self, **kw):
        d = dict(
            contract_version="1.0",
            deployment_id=self.env + "-D1",
            environment=self.env,
            actor="ops",
            strategy="rolling",
            authorization_ref=self.g,
            pipeline_run_ref="CI-01",
            snapshot_ref="SNAP-0",
            target_version="1.2.0",
            configuration_ref="CFG-01",
            attempt=1,
            release_id=self.r.id,
            release_digest=self.r.digest,
            artifact_digests=self.r.art,
            task_refs=["T01", "T02", "T03"],
            execution_refs=["E1", "E5", "E9"],
        )
        d.update(kw)
        return self.e("begin", deployment=d, grant=self.g)

    def result(self, op="result"):
        return self.e(
            op,
            provider_ref="demo",
            result="APPLIED",
            artifact_digests=self.r.art,
            configuration_ref="CFG-01",
            reconciliation_ref="remote-read",
        )

    def verify(self):
        self.e(
            "verify_deployment",
            result="PASSED",
            health_ref="health",
            smoke_ref="smoke",
            data_ref="data",
            monitoring_ref="monitor",
            stability_ref="stable",
        )

    def launch(self, cap=100):
        self.ready()
        self.grant(cap)
        self.begin()
        self.result()
        self.verify()

    def stage(self, n, **kw):
        self.e("promote", percent=n, grant=self.g)
        self.e("result", percent=n, result="APPLIED", provider_ref="demo")
        return self.sample(n, **kw)

    def sample(self, n, **kw):
        metrics = dict(
            samples=10,
            seconds=0,
            p95_ms=100,
            integrity_errors=0,
            cost=10,
            error_percent=0.1,
        )
        metrics.update(kw)
        return self.e("sample", percent=n, metrics=metrics)["state"]["phase"]

    def close(self):
        self.e(
            "close",
            receipt="DEMO",
            handoff_ref="OPS",
            documentation_ref="docs",
            review_ref="review",
        )
        self.assertEqual(self.r.run("seal"), self.r.run("verify"))

    def export(self, label):
        if os.environ.get("SDLC_RELEASE_EXPORT"):
            p = Path(os.environ["SDLC_RELEASE_EXPORT"]) / label
            for f in ["release.json", "inputs.json"]:
                plan.write(p / f, plan.read(self.f / f))
            shutil.copytree(self.f / "artifacts", p / "artifacts")
            shutil.copytree(self.f / "reports", p / "reports")
            plan.write(p / "authority.json", self.r.policy)
            for i, z in enumerate(self.r.run("history")):
                plan.write(
                    p / "events" / f"{i+1:02}-{z['event']['op']}.json", z["event"]
                )
            plan.write(p / "outcome.json", self.r.run("verify"))

    def test_release(self):
        self.assertIn("C-01", self.r.run("check")["conditions"])
        self.launch()
        for n in (5, 25, 100):
            self.stage(n)
        self.close()
        self.assertEqual(self.r.run("verify")["outcome"], "RELEASED")
        self.export("success")
        self.e("runtime", version="1.2.0", health="DEGRADED")
        self.assertEqual(
            self.r.run("runtime")[self.target["identity"]]["health"], "DEGRADED"
        )
        self.assertEqual(self.r.run("verify")["outcome"], "RELEASED")
        plan.write(self.f / "baseline/ledger.json", [])
        with self.assertRaises(ValueError):
            self.r.run("verify")

    def test_rollback(self):
        self.launch()
        self.stage(5)
        self.assertEqual(self.stage(25, integrity_errors=1), "PAUSED")
        self.e(
            "incident",
            incident_id="INC-01",
            owner="ops",
            severity="SEV-2",
            symptom="legacy client",
            defect_ref="DEF-002",
        )
        self.e(
            "rollback",
            grant=self.g,
            reason="client error",
            compatibility_ref="ok",
            recovery_ref="RP-0",
        )
        self.e(
            "result",
            provider_ref="demo",
            result="APPLIED",
            version="1.1.0",
            compatibility_ref="ok",
            integrity_ref="ok",
        )
        self.verify()
        with self.assertRaises(ValueError):
            self.close()
        self.e(
            "resolve",
            incident_id="INC-01",
            mitigation_ref="rollback",
            verification_ref="smoke",
            followup_ref="DEF-002",
        )
        self.close()
        self.assertEqual(self.r.run("verify")["outcome"], "ROLLED_BACK")
        self.export("rollback")

    def test_recovery(self):
        self.ready()
        self.grant()
        self.begin()
        self.e("result", result="FAILED", provider_ref="demo")
        self.e(
            "recover",
            grant=self.g,
            reason="down",
            compatibility_ref="ok",
            recovery_ref="RP-0",
        )
        self.e(
            "result",
            result="APPLIED",
            version="1.1.0",
            provider_ref="demo",
            compatibility_ref="ok",
            integrity_ref="ok",
        )
        self.verify()
        self.close()
        self.assertEqual(self.r.run("verify")["outcome"], "RECOVERED")

    def test_retry(self):
        row = self.ready()
        self.assertEqual(row, self.r.run("event", row["event"]))
        with self.assertRaises(ValueError):
            self.r.run("event", dict(row["event"], actor="other"))
        self.grant()
        self.begin()
        self.e("unknown", provider_ref="demo", reason="timeout")
        with self.assertRaises(ValueError):
            self.begin()
        with self.assertRaises(ValueError):
            self.result()
        self.result("reconcile")
        self.verify()

    def test_expiry(self):
        self.ready()
        with self.assertRaises(ValueError):
            self.grant(until="2020-01-01T00:00:00Z")
        with self.assertRaises(ValueError):
            self.grant(actor="ops")
        self.grant()
        self.e("revoke", grant=self.g, reason="withdrawn")
        with self.assertRaises(ValueError):
            self.begin()

    def test_binding(self):
        self.ready()
        self.grant()
        with self.assertRaises(ValueError):
            self.begin(artifact_digests=["f" * 64])
        with self.assertRaises(ValueError):
            self.begin(environment="elsewhere")
        with self.assertRaises(ValueError):
            self.begin(execution_refs=["ghost"])

    def test_limits(self):
        self.launch(5)
        with self.assertRaises(ValueError):
            self.stage(25)
        self.assertEqual(self.stage(5, samples=1), "HOLD")
        with self.assertRaises(ValueError):
            self.stage(25)
        self.sample(5)
        with self.assertRaises(ValueError):
            self.stage(25)

    def test_conditions(self):
        with self.assertRaises(ValueError):
            self.ready(conditions={})
        with self.assertRaises(ValueError):
            self.ready(identity="other")
        with self.assertRaises(ValueError):
            self.ready(password="synthetic")

    def test_stale(self):
        self.ready()
        self.grant()
        (self.f / "reports/REL-001-E1.json").write_text("changed")
        with self.assertRaises(ValueError):
            self.begin()

    def test_source(self):
        (self.p / "source/new").touch()
        with self.assertRaises(ValueError):
            self.r.run("check")

    def test_artifact(self):
        (self.f / "artifacts/app.txt").write_text("changed")
        with self.assertRaises(ValueError):
            self.r.run("check")

    def test_reservation(self):
        self.ready()
        self.grant()
        self.begin()
        self.data["release_id"] = "REL-002"
        self.load()
        self.ready()
        self.grant()
        with self.assertRaisesRegex(ValueError, "reserved"):
            self.begin(deployment_id="D2")

    def test_migration(self):
        self.data["migration"] = True
        self.load()
        self.ready()
        self.grant()
        with self.assertRaises(ValueError):
            self.begin()

    def test_targets(self):
        self.data["targets"].insert(
            0, dict(self.target, id="staging", identity="demo/project/staging")
        )
        self.load()
        self.env = "staging"
        self.launch()
        for n in [5, 25, 100]:
            self.stage(n)
        with self.assertRaises(ValueError):
            self.close()
        self.e("advance")
        self.env = "prod"
        self.launch()
        for n in [5, 25, 100]:
            self.stage(n)
        self.close()
        self.assertEqual(len(self.r.run("deployments")), 2)

    def test_no_skip(self):
        self.launch()
        with self.assertRaises(ValueError):
            self.close()
        self.stage(5, error_percent=10)
        self.assertEqual(self.r.run("status")["phase"], "PAUSED")
        with self.assertRaises(ValueError):
            self.sample(5)

    def test_no_unobserved_stability(self):
        self.target["stages"][0]["seconds"] = 600
        self.load()
        self.launch()
        self.assertEqual(self.stage(5), "HOLD")
        with self.assertRaises(ValueError):
            self.sample(5, seconds=600)

    def test_changed_release(self):
        self.ready()
        self.data["version"] = "1.2.1"
        self.load()
        with self.assertRaises(ValueError):
            self.r.run("status")

    def test_evidence_after_closure(self):
        self.launch()
        for n in [5, 25, 100]:
            self.stage(n)
        self.close()
        (self.f / "reports/REL-001-E1.json").write_text("changed")
        with self.assertRaises(ValueError):
            self.r.run("verify")
