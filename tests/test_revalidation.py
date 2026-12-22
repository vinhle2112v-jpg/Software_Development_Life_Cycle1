import runpy, sqlite3, tempfile, sys, unittest
from pathlib import Path
from copy import deepcopy

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from audit import run as audit

audit.activate(BASE)
from bridge.engineering import route, check_decision
from bridge.features import save, load
from bridge.cli import dispatch


class Revalidate(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.trace = self.root / ".spec/trace/LOGIN.json"

    def prep(self, pack):
        return runpy.run_path(str(BASE / f"examples/{pack}/demo.py"))["prepare"](
            self.root
        )[1]

    def plan(self):
        return route(self.root, "LOGIN")[0]

    def test_original_probes(self):
        results = audit.probes()
        self.assertEqual(len(results), 17)
        self.assertFalse([r for r in results if r["status"] != "PASS"])

    def test_reference_drift(self):
        doc = self.prep("security")
        check_decision(self.plan(), doc)
        refs = load(self.trace)
        refs["records"]["SIM-TEST"]["body"] = "changed"
        save(self.trace, refs)
        with self.assertRaises(ValueError):
            check_decision(self.plan(), doc)
        refs["records"]["SIM-TEST"]["kind"] = "test"
        save(self.trace, refs)
        self.assertEqual(self.plan()["security"]["cross"]["status"], "BLOCKED")

    def test_evidence_changed(self):
        self.prep("security")
        (self.root / "cross-lab.txt").write_text("changed")
        with self.assertRaisesRegex(ValueError, "stale evidence"):
            self.plan()

    def test_scope(self):
        self.prep("database")
        source = load(self.trace)
        for k in ("scope", "feature", "version", "project"):
            save(self.trace, {**source, k: "other"})
            with self.assertRaises(ValueError):
                self.plan()

    def test_missing_source(self):
        doc = self.prep("database")
        self.trace.unlink()
        plan = self.plan()
        doc["basis"] = plan["basis"]
        with self.assertRaisesRegex(ValueError, "requirement"):
            check_decision(plan, doc)

    def test_wrong_kind(self):
        doc = self.prep("packs")
        for k in ("test", "task"):
            bad = deepcopy(doc)
            next(iter(bad["packs"].values()))[k] = "REQ-LOGIN"
            with self.assertRaises(ValueError):
                check_decision(self.plan(), bad)

    @unittest.skipUnless(
        hasattr(sqlite3.Connection, "deserialize"), "need SQLite snapshot API"
    )
    def test_snapshot(self):
        save(self.root / "d.json", self.prep("database"))
        for limit in (100, 50, 101):
            file = self.root / f"{limit}.sqlite"
            db = sqlite3.connect(file)
            db.execute(
                f"CREATE TABLE User(email TEXT NOT NULL CHECK(length(email)<={limit}))"
            )
            db.close()
            before = file.read_bytes()
            args = (self.root, "physical", "LOGIN", "d.json", file.name, "User.email")
            if limit == 100:
                self.assertEqual(dispatch(*args)["status"], "BOUNDARIES_MATCHED")
            else:
                with self.assertRaises(ValueError):
                    dispatch(*args)
            self.assertEqual(before, file.read_bytes())

    def test_cost(self):
        r = dict(
            provider="fixture",
            model="demo",
            receiptId="r",
            rateDate="fixture",
            input=100,
            cached=20,
            output=10,
            inputUSDPerM=2,
            cachedUSDPerM=1,
            outputUSDPerM=4,
        )
        self.assertEqual(audit.cost(r)["textUSD"], "0.00022")
        for invalid in [dict(cached=101), dict(input=-1), dict(output=True)]:
            with self.assertRaises(ValueError):
                audit.cost({**r, **invalid})

    def test_recheck(self):
        old = audit.verify_archive(BASE / "audit/baseline-v30")
        old["baseline"]["version"] = audit.F.V
        self.assertEqual(audit.recheck(old)["status"], "BLOCKED")
        self.assertFalse(audit.recheck(old)["releaseAuthorized"])

    def test_bound_evidence(self):
        case = audit.verify_archive(BASE / "audit/baseline-v30")
        case["baseline"]["version"] = audit.F.V
        case["stats"]["passed"] = case["stats"]["checks"]
        for r in case["probes"]:
            r["status"] = "PASS"
        case["acceptance"]["status"] = "PENDING"
        case["findings"] = []
        folder = self.root / "lab"
        save(folder / "results.json", case)
        checksum = audit.h((folder / "results.json").read_bytes())
        save(folder / "integrity.json", {"results.json": checksum})
        receipt = dict(
            version=audit.F.V, auditSHA256=checksum, project="LAB", revision="a" * 40
        )
        for k in ("agentRun", "deployment", "rollback", "monitoring", "approval"):
            (self.root / k).write_text(k)
            receipt[k] = dict(
                file=k,
                sha256=audit.h(k.encode()),
                project="LAB",
                revision="a" * 40,
                actor=k,
            )
        self.assertFalse(
            audit.acceptance_evidence(self.root, folder, receipt)["releaseAuthorized"]
        )
        (self.root / "monitoring").write_text("drift")
        with self.assertRaises(ValueError):
            audit.acceptance_evidence(self.root, folder, receipt)
