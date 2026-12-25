"""Fictional participants and receipts. All changes stay inside a temporary directory."""
from pathlib import Path
import tempfile
import unittest
import json
import subprocess
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


class Gates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "demo"
        shutil.copytree(ROOT / "examples/trip", self.path)

    def call(self, command, success=True):
        owner = "spec-review" if command in ("check", "review") else "spec-approval"
        script = ROOT / "skills" / ("sdlc-" + owner) / "scripts/gate.py"
        result = subprocess.run([sys.executable, script, command, self.path],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        if not success:
            self.assertIn("BLOCKED", result.stderr)
        return dict(line.split() for line in result.stdout.splitlines())

    def write(self, name, data):
        (self.path / name).write_text(json.dumps(data))

    def review(self):
        digest = self.call("check")["digest"]
        self.report = dict(status="PASS", reviewer="DEMO", at="2026-01-04T00:00:00Z",
                           digest=digest, findings=[])
        self.write("review.json", self.report)
        code = self.call("review")["review_digest"]
        self.receipt = dict(status="approved", scope_id="TRIP-01", revision=1, version="1.0.0",
                            digest=digest, review_digest=code, by="demo-owner",
                            at="2026-01-05T00:00:00Z", confirmation_ref="SIMULATED")
        self.write("approval.json", self.receipt)

    def test_review_seal_retry_verify(self):
        self.review()
        self.call("seal")
        self.call("seal")
        self.call("verify")
        (self.path / "baseline/spec.md").write_text("changed")
        self.call("verify", False)

    def test_cannot_replace_baseline(self):
        self.review()
        self.call("seal")
        self.receipt["confirmation_ref"] = "another receipt"
        self.write("approval.json", self.receipt)
        self.call("seal", False)
        self.call("verify")

    def test_edited_after_review(self):
        self.review()
        with (self.path / "spec.md").open("a", encoding="utf-8") as spec:
            spec.write("changed")
        self.call("seal", False)

    def test_changed_report(self):
        self.review()
        self.report["reviewer"] = "other"
        self.write("review.json", self.report)
        self.call("seal", False)

    def test_blocking_finding(self):
        self.review()
        self.report["findings"] = [dict(status="open", severity="MAJOR")]
        self.write("review.json", self.report)
        self.call("review", False)

    def test_missing_approval(self):
        self.review()
        (self.path / "approval.json").unlink()
        self.call("seal", False)

    def test_wrong_approval(self):
        self.review()
        for key, value in [("by","other"), ("revision",2), ("version","1.1.0"),
                           ("at","2025-01-01T00:00:00Z"), ("status","pending")]:
            self.write("approval.json", {**self.receipt, key: value})
            self.call("seal", False)

    def test_inputs(self):
        source = (self.path / "dossier.json").read_text(encoding="utf-8")
        for group, field, value in [
            ("metadata","confirmed_revision",2), ("metadata","handoff_state","BLOCKED"),
            ("requirements","refs",["unknown"]), ("rules","id","DEC-01"),
            ("sources","status","stale"), ("conditions","due_phase",2),
            ("risks","blocking",True), ("decisions","status","pending")]:
            with self.subTest(group=group, field=field):
                obj = json.loads(source)
                row = obj[group] if group == "metadata" else obj[group][0]
                row[field] = value
                self.write("dossier.json", obj)
                self.call("check", False)

    def test_uncovered(self):
        obj = json.loads((self.path / "dossier.json").read_text(encoding="utf-8"))
        obj["acceptance"] = obj["acceptance"][:1]
        self.write("dossier.json", obj)
        self.call("check", False)


if __name__ == "__main__":
    unittest.main()
