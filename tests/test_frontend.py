import runpy, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

demo = runpy.run_path(str(BASE / "examples/frontend/demo.py"))


class Frontend(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        save(self.root / REG, load(BASE / "examples/feature/registry.json"))

    def cmd(self, *args):
        return dispatch(self.root, "frontend", *args)

    def feature(self, *flags):
        db = load(self.root / REG)
        db["features"] = {"TEST": new("TEST", "UI", "generic", "standard", list(flags))}
        save(self.root / REG, db)
        return self.cmd("plan", "TEST")["selected"]

    def test_inventory(self):
        c = self.cmd("catalog")
        self.assertEqual(len(c), 24)
        self.assertEqual(
            {v["release"] for v in c.values()}, {f"15.{i}.0" for i in range(8)}
        )
        for k in c:
            self.assertIn(c[k]["title"], self.cmd("guide", k))
            self.assertEqual(get_record(k, {})["practice"]["inputs"], c[k]["fields"])

    def test_images(self):
        for i, code in enumerate(frontend.PREFIX, 1):
            x = self.cmd("topics", code)
            self.assertEqual(len(x), 20)
            self.assertEqual({v["image"] for v in x.values()}, {i})
            for key, v in x.items():
                self.assertIn(v["concept"], self.cmd("guide", v["resource"]))
                self.assertEqual(self.cmd("topic", key), v)

    def test_cors(self):
        a, b = [self.cmd("topic", k) for k in ["NET-14", "SEC-04"]]
        self.assertEqual(a["title"], b["title"])
        self.assertNotEqual(a["verify"], b["verify"])

    def test_no_frontend(self):
        self.assertFalse(self.feature("api", "credentials", "backend", "storage"))
        self.assertFalse(
            any(k.startswith("fe-") for k in route(self.root, "TEST")[0]["resources"])
        )

    def test_no_backend(self):
        self.feature("ui")
        self.assertFalse(backend.cli(self.root, "plan", "TEST")["selected"])

    def test_optional(self):
        r = self.cmd("plan", "LOGIN")["selected"]
        self.assertFalse({"fe-11", "fe-20", "fe-21", "fe-24"} & r.keys())
        self.assertTrue({"fe-06", "fe-09", "fe-10", "fe-18"} <= r.keys())

    def test_all(self):
        r = self.feature(
            "web", "api", "form", "motion", "pwa", "analytics", "locale", "seo"
        )
        self.assertEqual(r.keys(), frontend.CARDS.keys())

    def test_context(self):
        x = disclose(self.root, "LOGIN", "sdlc-ui-design", 2)
        self.assertIn("fe-14", x["items"])

    def test_budget(self):
        config = cli_knowledge(self.root, "init")
        save(self.root / PROFILE, dict(config, budget=200))
        x = disclose(self.root, "LOGIN", "sdlc-ui-design", 4)
        self.assertEqual(x["status"], "PARTIAL")
        self.assertLessEqual(x["estimated_tokens"], 200)

    def test_inherit(self):
        rows = self.cmd("template", "LOGIN")
        self.assertEqual(rows["fe-06"]["parameters"]["method"], "POST")
        self.assertEqual(rows["fe-19"]["parameters"]["path"], "/dang-nhap")

    def test_required(self):
        _, d = demo["prepare"](self.root)
        del d["frontend"]
        with self.assertRaisesRegex(ValueError, "missing frontend"):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_disabled(self):
        _, d = demo["prepare"](self.root)
        p = load(self.root / PROFILE)
        p["disabled"] = ["fe-10"]
        save(self.root / PROFILE, p)
        self.assertEqual(self.cmd("plan", "LOGIN")["status"], "BLOCKED")

    def test_conflict(self):
        _, d = demo["prepare"](self.root)
        d["frontend"]["fe-06"]["parameters"]["endpoint"] = "/changed"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_missing(self):
        _, d = demo["prepare"](self.root)
        d["frontend"].pop("fe-05")
        with self.assertRaisesRegex(ValueError, "coverage"):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_metrics(self):
        doc = load(BASE / "examples/frontend/metrics.json")
        self.assertEqual(frontend.vitals(doc)["status"], "LAB_ONLY")
        doc["source"] = "field"
        self.assertEqual(frontend.vitals(doc)["status"], "WITHIN_BUDGET")
        doc["samples"]["inpMs"] = []
        self.assertEqual(frontend.vitals(doc)["status"], "BLOCKED")
        doc["samples"]["inpMs"] = [0, -1]
        with self.assertRaises(ValueError):
            frontend.vitals(doc)

    def test_frontend_results(self):
        db, info, doc = demo["setup"](self.root)
        self.assertEqual(
            frontend.results(self.root, info, doc, "build1")["status"], "MATCHED"
        )
        for k, status in [
            ("viewport", "MISSING_ENVIRONMENT"),
            ("test", "WRONG_TEST"),
            ("sha256", "STALE"),
            ("result", "FAIL"),
        ]:
            x = doc["results"]["fe-18"]
            old = x[k]
            x[k] = "FAIL"
            self.assertEqual(
                frontend.results(self.root, info, doc, "build1")["checks"]["fe-18"],
                status,
            )
            x[k] = old
        del doc["results"]["fe-18"]
        self.assertEqual(
            frontend.results(self.root, info, doc, "build1")["status"], "BLOCKED"
        )

    def test_both(self):
        _, d = demo["prepare"](self.root)
        p = load(self.root / PROFILE)
        save(self.root / PROFILE, dict(p, backend_review=True))
        d["backend"] = load(BASE / "examples/backend/login-review.json")
        plan = route(self.root, "LOGIN")[0]
        d["basis"] = plan["basis"]
        self.assertEqual(check_decision(plan, d)["id"], d["id"])
        d["backend"]["be-01"]["parameters"]["method"] = "GET"
        with self.assertRaises(ValueError):
            check_decision(plan, d)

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
            (self.root / "fe-18.txt").write_text("changed")
            knowledge_sections(
                l, "RUN", l.engineering, lambda i, **kw: out.append((i, kw)), blocks
            )
            self.assertIn("STALE_FRONTEND", str(blocks))
            self.assertTrue(any(i == 10 and x.get("group") == "fe-18" for i, x in out))
            with self.assertRaisesRegex(ValueError, "frontend checks"):
                protect(self.root, l, p, q, n)
