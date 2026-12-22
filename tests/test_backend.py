import runpy, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

demo = runpy.run_path(str(BASE / "examples/backend/demo.py"))


class Backend(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        save(self.root / REG, load(BASE / "examples/feature/registry.json"))

    def cmd(self, *args):
        return dispatch(self.root, "backend", *args)

    def feature(self, *flags):
        db = load(self.root / REG)
        db["features"] = {
            "TEST": new("TEST", "MOD", "generic", "standard", list(flags))
        }
        save(self.root / REG, db)
        return self.cmd("plan", "TEST")["selected"]

    def test_inventory(self):
        c = self.cmd("catalog")
        self.assertEqual(len(c), 24)
        self.assertEqual(
            {v["release"] for v in c.values()}, {f"14.{i}.0" for i in range(7)}
        )
        for k in c:
            self.assertIn(c[k]["title"], self.cmd("guide", k))
            self.assertEqual(get_record(k, {})["practice"]["inputs"], c[k]["fields"])

    def test_topics(self):
        for n in range(1, 31):
            v = self.cmd("topic", str(n))
            for key in v["resources"]:
                self.assertIn(v["concept"], self.cmd("guide", key))

    def test_ui_only(self):
        self.assertFalse(self.feature("ui"))

    def test_no_scaling_by_default(self):
        r = self.cmd("plan", "LOGIN")["selected"]
        self.assertFalse({"be-14", "be-15", "be-17", "be-18", "be-20"} & r.keys())
        self.assertTrue({"be-01", "be-03", "be-08", "be-22"} <= r.keys())

    def test_order(self):
        r = self.feature("api", "finance", "storage", "outbox", "concurrent")
        self.assertTrue({"be-09", "be-10", "be-12", "be-15", "be-16"} <= r.keys())

    def test_all_reachable(self):
        r = self.feature(
            "api",
            "public",
            "credentials",
            "storage",
            "cache",
            "jobs",
            "outbox",
            "realtime",
            "distributed",
            "scale",
            "personal",
        )
        self.assertEqual(r.keys(), backend.CARDS.keys())

    def test_context(self):
        x = disclose(self.root, "LOGIN", "sdlc-api-design", 2)
        self.assertIn("be-02", x["items"])
        self.assertNotIn("be-18", x["items"])

    def test_inherit(self):
        rows = self.cmd("template", "LOGIN")
        self.assertEqual(rows["be-08"]["parameters"]["limit"], "5")
        self.assertEqual(rows["be-01"]["parameters"]["method"], "POST")

    def test_required(self):
        _, d = demo["prepare"](self.root)
        del d["backend"]
        with self.assertRaisesRegex(ValueError, "missing backend"):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_no_bypass(self):
        _, d = demo["prepare"](self.root)
        p = load(self.root / PROFILE)
        p["disabled"] = ["be-08"]
        save(self.root / PROFILE, p)
        self.assertEqual(self.cmd("plan", "LOGIN")["status"], "BLOCKED")

    def test_drift(self):
        _, d = demo["prepare"](self.root)
        for field, value in [("method", "GET"), ("path", "/wrong")]:
            review = load(BASE / "examples/backend/login-review.json")
            review["be-01"]["parameters"][field] = value
            with self.assertRaisesRegex(ValueError, "mismatch"):
                backend.check(route(self.root, "LOGIN")[0], review)

    def test_missing(self):
        _, d = demo["prepare"](self.root)
        d["backend"].pop("be-05")
        with self.assertRaisesRegex(ValueError, "coverage"):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_evidence(self):
        db, info, doc = demo["setup"](self.root)
        self.assertEqual(
            backend.results(self.root, info, doc, "build1")["status"], "MATCHED"
        )
        for k, status in [
            ("test", "WRONG_TEST"),
            ("sha256", "STALE"),
            ("result", "FAIL"),
        ]:
            x = doc["results"]["be-08"]
            old = x[k]
            x[k] = "FAIL"
            self.assertEqual(
                backend.results(self.root, info, doc, "build1")["checks"]["be-08"],
                status,
            )
            x[k] = old
        del doc["results"]["be-08"]
        self.assertEqual(
            backend.results(self.root, info, doc, "build1")["status"], "BLOCKED"
        )

    def test_revision(self):
        db, info, doc = demo["setup"](self.root)
        with self.assertRaises(ValueError):
            backend.results(self.root, info, doc, "other")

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
            (self.root / "be-08.txt").write_text("changed")
            knowledge_sections(
                l, "RUN", l.engineering, lambda i, **kw: out.append((i, kw)), blocks
            )
            self.assertIn("STALE_BACKEND", str(blocks))
            self.assertTrue(any(i == 10 and x.get("group") == "be-08" for i, x in out))
            with self.assertRaisesRegex(ValueError, "backend checks"):
                protect(self.root, l, p, q, n)
