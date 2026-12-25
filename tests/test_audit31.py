import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit import run as a


class Audit31(unittest.TestCase):
    def setUp(self):
        a.activate(ROOT)

    def test_baseline(self):
        x = a.verify_archive(a.A / "baseline-v30")
        self.assertEqual(x["baseline"]["version"], "30.0.0")
        self.assertEqual(x["regression"]["count"], 305)
        self.assertEqual(x["acceptance"]["status"], "BLOCKED")
        self.assertEqual(x["stats"]["checks"], 686)
        self.assertEqual(len(a.reports(x)), 16)
        self.assertEqual(len(x["mapping"]), 84)
        self.assertTrue(all(t["status"] == "PASS" for t in x["mapping"].values()))

    def test_counts(self):
        self.assertEqual(len(a.project_list()), 12)
        self.assertEqual(len(a.read(a.A / "rules.json")), 64)
        self.assertEqual(len(a.read(a.SIM / "failures.json")), 20)

    def test_all_boundary(self):
        rows = [x for c in a.project_list().values() for x in a.measurement_cases(c)]
        self.assertEqual(len(set(r["id"] for r in rows)), 240)
        self.assertTrue(all(r["status"] == "PASS" for r in rows))

    def test_expected_mismatch(self):
        case = a.project_list()["SIM-01"]
        case["required"] = ["ai"]
        x = a.simulate(case)
        self.assertGreater(a.tally([x])["fn"], 0)

    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "state.json"
            a.checkpoint(path, 1)
            with self.assertRaises(ValueError):
                a.checkpoint(path, 2)
            doc = a.read(path)
            doc["data"]["marker"]["target"] = "old"
            a.write(path, doc)
            with self.assertRaises(ValueError):
                a.resume(path)

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t)
            a.write(path / "integrity.json", {"results.json": "invalid"})
            a.write(path / "results.json", {})
            with self.assertRaises(ValueError):
                a.verify_archive(path)

    def test_diff(self):
        x = a.verify_archive(a.A / "baseline-v30")
        y = a.deepcopy(x)
        y["probes"][2]["status"] = "FAIL"
        self.assertEqual(a.regression_diff(x, y)["regressions"], ["T3"])

    def test_suite_missing(self):
        self.assertEqual(a.parse_suite("Ran 0 tests in 0.00s", 0)["status"], "FAIL")

    def test_cli(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "launch.py"), "audit", "acceptance"],
            text=True, encoding="utf-8",
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["status"], "BLOCKED")
