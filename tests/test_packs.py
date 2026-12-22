import runpy, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

demo = runpy.run_path(str(BASE / "examples/packs/demo.py"))


class Packs(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        save(self.root / REG, load(BASE / "examples/feature/registry.json"))

    def cmd(self, *args):
        return dispatch(self.root, "packs", *args)

    def test_release(self):
        db, info, doc = demo["setup"](self.root)
        p = dict(
            id=db["project"],
            environment=db["environment"],
            scope=db["scope"],
            revision="build1",
        )
        r = compute(db)["LOGIN"]
        q = dict(
            feature="LOGIN",
            feature_digest=r["digests"]["3"],
            engineering_digest=info["decision_digest"],
            mode="release",
        )
        n = dict(skill="sdlc-deployment", action="release")
        f = self.root / "evidence"
        f.write_text("SIMULATION")
        save(
            self.root / ".spec/observations/LOGIN.json",
            dict(
                feature="LOGIN",
                digest=q["feature_digest"],
                revision="build1",
                observations={
                    k: dict(
                        value=v,
                        file=f.name,
                        sha256=sha(f.read_bytes()),
                        task="T",
                        test="T" + str(i % 3 + 1),
                    )
                    for i, (k, v) in enumerate(flat(r).items())
                },
            ),
        )
        l = Ledger(self.root, "agent", db["scope"])
        l.feature_root = self.root
        with closing(l.db):
            protect(self.root, l, p, q, n)
            out = []
            blocks = []
            (self.root / "architecture-09.txt").write_text("changed")
            knowledge_sections(
                l, "RUN", l.engineering, lambda i, **kw: out.append((i, kw)), blocks
            )
            self.assertIn("STALE_PACKS", str(blocks))
            self.assertTrue(
                any(i == 10 and x.get("group") == "architecture-09" for i, x in out)
            )
            with self.assertRaisesRegex(ValueError, "packs checks"):
                protect(self.root, l, p, q, n)

    def test_registry(self):
        self.assertEqual(len(packs.CAT), packs.VERSION - 17)
        for key, val in packs.CAT.items():
            self.assertIn(val["title"], self.cmd("guide", key))
            for t in val["topics"]:
                self.assertIn(t, LINK[val["owner"]]["specialties"])
                self.assertEqual(get_record(t, {})["title"], packs.CARDS[t]["title"])

    def test_closure(self):
        plan = packs.select(set(), {}, dict(specialties=list(packs.CAT)))
        seen = set()
        for batch in plan["waves"]:
            for key in batch:
                self.assertTrue(set(packs.CAT[key]["depends"]) <= seen)
            seen.update(batch)
        self.assertEqual(set(plan["selected"]), packs.CARDS.keys())
        with self.assertRaises(ValueError):
            packs.select(set(), {}, dict(specialties=["absent"]))

    def test_contract(self):
        _, d = demo["prepare"](self.root)
        plan = route(self.root, "LOGIN")[0]
        self.assertEqual(packs.check(plan, d["packs"])["status"], "REVIEW_REQUIRED")
        d["packs"]["architecture-09"]["limit"] = 1
        with self.assertRaises(ValueError):
            check_decision(plan, d)
        del d["packs"]["architecture-09"]
        with self.assertRaises(ValueError):
            check_decision(plan, d)

    def test_threshold(self):
        _, info, doc = demo["setup"](self.root)
        self.assertEqual(
            packs.results(self.root, info, doc, "build1")["status"], "MATCHED"
        )
        row = doc["results"]["architecture-09"]
        file = self.root / row["file"]
        save(file, dict(load(file), value=2))
        row["sha256"] = sha(file.read_bytes())
        self.assertEqual(
            packs.results(self.root, info, doc, "build1")["checks"]["architecture-09"],
            "THRESHOLD_FAILED",
        )
        save(file, dict(load(file), revision="previous"))
        row["sha256"] = sha(file.read_bytes())
        with self.assertRaises(ValueError):
            packs.results(self.root, info, doc, "build1")

    def test_graph(self):
        for f, status in [("graph", "MATCHED"), ("cycle", "BLOCKED")]:
            self.assertEqual(
                self.cmd("graph", BASE / f"examples/packs/{f}.json")["status"], status
            )

    def test_pages(self):
        if packs.VERSION < 30:
            return
        x = self.cmd("page", "LOGIN")
        seen = list(x["items"])
        while x["next"] != None:
            x = self.cmd("page", "LOGIN", x["next"], x["basis"])
            self.assertLessEqual(x["estimatedTokens"], 4000)
            seen.extend(x["items"])
        self.assertEqual(seen, list(self.cmd("plan", "LOGIN")["selected"]))
        with self.assertRaises(ValueError):
            self.cmd("page", "LOGIN", 1, "stale")
        self.assertIn("orchestration", str(self.cmd("schedule", "LOGIN")["waves"]))
