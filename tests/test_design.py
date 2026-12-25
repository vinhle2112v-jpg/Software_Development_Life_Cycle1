"""Temporary synthetic approvals only. No real project data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/sdlc-design/scripts"
sys.path.insert(0, str(SCRIPTS))
import design


def save(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


class DesignTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.spec = base / "spec"
        self.d = base / "design"
        shutil.copytree(ROOT / "examples/trip", self.spec)
        shutil.copytree(ROOT / "examples/design-trip", self.d)
        self.doc = json.loads((self.d / "design.json").read_bytes())
        self.reg = json.loads((self.d / "registry.json").read_bytes())

    def ready(self):
        def run(command):
            result = subprocess.check_output(
                [sys.executable, SCRIPTS / "spec_gate.py", command, self.spec], text=True, encoding="utf-8")
            return dict(line.split() for line in result.splitlines())

        digest = run("check")["digest"]
        save(self.spec / "review.json", dict(status="PASS", reviewer="demo", findings=[],
                                              at="2026-01-04T00:00:00Z", digest=digest))
        save(self.spec / "approval.json", dict(status="approved", by="demo-owner",
             at="2026-01-05T00:00:00Z", confirmation_ref="SIMULATION", revision=1,
             scope_id="TRIP-01", version="1.0.0", **run("review")))
        self.doc["spec_digest"] = run("seal")["BASELINED"]
        save(self.d / "design.json", self.doc)

    def gate(self, command):
        return design.gate(command, self.d, self.spec)

    def approve(self):
        self.ready()
        save(self.d / "review.json", dict(status="PASS", reviewer="demo", findings=[],
             at="2026-01-07T00:00:00Z", **self.gate("check")))
        save(self.d / "approval.json", dict(status="approved", by="demo-owner",
             at="2026-01-08T00:00:00Z", confirmation_ref="SIMULATION", scope_id="TRIP-01",
             spec_digest=self.doc["spec_digest"], version="1.0.0", **self.gate("review")))

    def test_flow(self):
        self.approve()
        sealed = self.gate("seal")
        self.assertEqual(sealed, self.gate("seal"))
        self.assertEqual(sealed, self.gate("verify"))
        with self.assertRaises(ValueError):
            design.apply_change(self.d, ["FR-01"], "CH", "PO", "Change")
        (self.d / "baseline/artifacts/API-01.json").write_text('{"broken":true}')
        with self.assertRaises(ValueError):
            self.gate("verify")

    def test_impact(self):
        self.assertEqual(design.impact(self.reg, ["FR-01"]), {
            "API-01": "STALE", "TD-01": "REVIEW_REQUIRED", "UX-01": "CHECK_IMPACT"})
        self.assertEqual(design.impact(self.reg, ["SYS-01"])["TD-01"], "REVIEW_REQUIRED")
        self.assertIn("ADR-D-01", design.impact(self.reg, ["ADR-01"]))
        with self.assertRaises(ValueError):
            design.impact(self.reg, ["unknown"])

    def test_repeat(self):
        args = (self.d, ["FR-01"], "CH-1", "PO", "Change")
        self.assertEqual(design.apply_change(*args), design.apply_change(*args))
        self.assertEqual(len(json.loads((self.d / "registry.json").read_bytes())["history"]), 1)
        with self.assertRaises(ValueError):
            design.apply_change(self.d, ["DEC-01"], "CH-1", "PO", "Change")

    def test_cycle(self):
        self.reg["artifacts"][0]["depends_on"] = ["TD-01"]
        with self.assertRaises(ValueError):
            design.graph(self.reg)

    def test_authority(self):
        for tags, expected in [(["reuse"], "agent"), (["reuse", "new_dependency"], "approval"),
                               (["other"], "approval"), (["behavior_change"], "phase_2"),
                               (["business_rule", "scope_change"], "phase_1")]:
            self.assertEqual(design.authority(tags), expected)

    def test_missing_spec(self):
        with self.assertRaises(ValueError):
            self.gate("check")

    def test_blocking_conditions(self):
        self.ready()
        self.doc["conditions"][0]["due_phase"] = 3
        save(self.d / "design.json", self.doc)
        with self.assertRaises(ValueError):
            self.gate("check")

    def test_decisions(self):
        self.ready()
        for key, value in [("by", "unknown"), ("status", "pending"), ("tags", ["scope_change"])]:
            doc = json.loads(json.dumps(self.doc))
            doc["decisions"][0][key] = value
            save(self.d / "design.json", doc)
            with self.assertRaises(ValueError):
                self.gate("check")

    def test_ac(self):
        self.ready()
        file = self.d / "artifacts/TD-01.json"
        plan = json.loads(file.read_bytes())
        plan["cases"].pop()
        save(file, plan)
        with self.assertRaises(ValueError):
            self.gate("check")

    def test_stale(self):
        self.ready()
        design.apply_change(self.d, ["FR-01"], "CH", "PO", "Change")
        with self.assertRaises(ValueError):
            self.gate("check")

    def test_change_after_approval(self):
        self.approve()
        self.doc["summary"] = "Updated"
        save(self.d / "design.json", self.doc)
        with self.assertRaises(ValueError):
            self.gate("seal")

    def test_wrong_spec(self):
        self.ready()
        self.doc["spec_digest"] = "different"
        save(self.d / "design.json", self.doc)
        with self.assertRaises(ValueError):
            self.gate("check")


if __name__ == "__main__":
    unittest.main()

