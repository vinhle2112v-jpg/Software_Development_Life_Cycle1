from pathlib import Path
import tempfile, unittest, sys, shutil, sqlite3

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "shared/governance-contract"))
from govern import Ledger, load, C, B, OPS, describe

sample = base / "examples/governance-trip"


class Governance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        shutil.copy(sample / "policy.json", temp.name)
        self.a, self.h, self.alt = [
            Ledger(temp.name, actor, scope)
            for actor, scope in [
                ("agent", "TRIP-01"),
                ("owner", "TRIP-01"),
                ("agent", "TRIP-02"),
            ]
        ]
        for l in [self.a, self.h, self.alt]:
            self.addCleanup(l.db.close)
        self.events = {x["id"]: x for x in load(sample / "events.json")}

    def run_to(self, k="END"):
        for i, x in self.events.items():
            (self.h if C[OPS[x["op"]][0]]["authority"] == "human" else self.a).apply(x)
            if i == k:
                return

    def deny(self, i, **changes):
        with self.assertRaises(ValueError):
            self.a.apply(dict(self.events[i], id="wrong", **changes))

    def test_all(self):
        self.run_to()
        self.assertEqual(self.a.query("status", "W"), "COMPLETED")
        self.assertEqual({x["module"] for x in self.a.query("history")}, set(C))
        self.assertIn("FR", [x["id"] for x in self.a.query("trace", "BL")])
        self.assertEqual(self.alt.query("history"), [])

    def test_all_bindings(self):
        self.assertEqual(len(B), 121)
        for skill, b in B.items():
            self.assertEqual(set(C), set(b["required"] + b["conditional"]))
            self.assertIn("before_skill", describe(skill)["hooks"])

    def test_human(self):
        self.run_to("G")
        self.deny("AP")
        self.deny("AUTH", action="release")

    def test_stale(self):
        self.run_to("AP")
        self.deny("BL", target="FR")
        self.h.apply(dict(id="rev", op="revoke", target="AP", reason="changed"))
        self.deny("BL")

    def test_budget(self):
        self.run_to("U")
        self.deny("U")
        with self.assertRaises(ValueError):
            self.alt.apply(self.events["U"])
        self.deny("U", tokens=-1)

    def test_lock(self):
        self.run_to("L")
        with self.assertRaises(ValueError):
            self.alt.apply(self.events["L"])

    def test_cycle(self):
        self.run_to("DEP")
        self.deny("DEP", target="D", other="V")
        self.deny("V", revision="3")

    def test_recovery(self):
        self.run_to("CP")
        self.deny("NEXT", receipt="none")
        self.deny("NEXT", digest="0" * 64)
        self.assertEqual(self.a.query("status", "W"), "PAUSED")

    def test_gate(self):
        self.run_to("WA")
        self.deny("G", evidence=["EV"])
        self.a.apply(dict(self.events["EV"], id="fail", result="FAIL"))
        self.deny("G")

    def test_risk(self):
        self.run_to("WA")
        self.a.apply(dict(self.events["R"], id="r2", status="OPEN"))
        self.deny("G")

    def test_waiver(self):
        self.run_to("EV")
        for changes in [dict(check="security"), dict(expires=1)]:
            with self.assertRaises(ValueError):
                self.h.apply(dict(self.events["WA"], **changes))

    def test_log(self):
        self.run_to("S")
        with self.assertRaises(sqlite3.IntegrityError):
            self.a.db.execute("DELETE FROM log")

    def test_preflight(self):
        self.run_to()
        q = load(sample / "preflight.json")
        self.assertEqual(self.a.preflight(q)["result"], "LOCAL_CHECKS_PASSED")
        with self.assertRaises(ValueError):
            self.a.preflight(dict(q, inputs={}))
        with self.assertRaises(ValueError):
            self.a.preflight(dict(q, action="release"))
