import runpy, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

demo = runpy.run_path(str(BASE / "examples/security/demo.py"))


class Security(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        save(self.root / REG, load(BASE / "examples/feature/registry.json"))

    def cmd(self, *args):
        return dispatch(self.root, "security", *args)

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
            (self.root / "sec-06.txt").write_text("changed")
            knowledge_sections(
                l, "RUN", l.engineering, lambda i, **kw: out.append((i, kw)), blocks
            )
            self.assertIn("STALE_SECURITY", str(blocks))
            self.assertTrue(any(i == 10 and x.get("group") == "sec-06" for i, x in out))
            with self.assertRaisesRegex(ValueError, "security checks"):
                protect(self.root, l, p, q, n)

    def test_scope(self):
        s = security.selection(["web"], {})
        self.assertIn("sec-21", s)
        self.assertNotIn("sec-07", s)
        self.assertIn("sec-29", security.selection(["consent"], {}))
        self.assertEqual(security.rank({"finance"}, "low"), 5)
        for k, c in security.CARDS.items():
            self.assertIn(k, LINK[c["owner"]]["security"])
            self.assertIn(c["title"], self.cmd("guide", k))

    def test_profile(self):
        demo["prepare"](self.root)
        f = self.root / ".spec/security/LOGIN.json"
        x = load(f)
        for k, v in [
            ("unresolved", ["unknown purpose"]),
            ("reviewBy", "2001-01-01"),
            ("risk", 1),
            ("exceptions", [{}]),
            ("assets", []),
        ]:
            save(f, dict(x, **{k: v}))
            self.assertEqual(self.cmd("plan", "LOGIN")["status"], "BLOCKED")

    def test_comparison(self):
        for mode, target, yes, no in [
            ("AT_MOST", 10, 9, 11),
            ("AT_LEAST", 10, 10, 9),
            ("EXACT", 1, 1, True),
            ("SUBSET", ["self"], ["self"], ["all"]),
            ("COMPATIBLE", ["v1"], "v1", "v2"),
            ("PROHIBITED", False, False, True),
            ("REQUIRED", True, True, False),
            ("EVIDENCE_REQUIRED", True, "E-1", ""),
            ("MANUAL_REVIEW", "ref", "ref", "missing"),
            (
                "CONDITIONAL",
                {"active": True, "expected": True},
                {"active": True, "actual": True},
                {"active": False},
            ),
        ]:
            self.assertTrue(security.compare(mode, target, yes))
            self.assertFalse(security.compare(mode, target, no))

    def test_cross(self):
        _, d = demo["prepare"](self.root)
        path = self.root / ".spec/security-maps/LOGIN/frontend.json"
        original = load(path)
        for k, v in [
            ("CP-03", 3600),
            ("CP-10", True),
            ("CP-16", ""),
            ("CP-01", "other"),
        ]:
            save(path, dict(original, **{k: v}))
            self.assertEqual(self.cmd("cross-check", "LOGIN")["status"], "BLOCKED")
        save(path, dict(original, **{"CP-03": 60}))
        with self.assertRaises(ValueError):
            check_decision(route(self.root, "LOGIN")[0], d)

    def test_contract(self):
        _, d = demo["prepare"](self.root)
        plan = route(self.root, "LOGIN")[0]
        for k, c in d["security"]["contracts"].items():
            owner = c.pop("owner")
            with self.assertRaises(ValueError):
                check_decision(plan, d)
            c["owner"] = owner
        d["security"]["contracts"]["SC-17"]["purpose"] = "other"
        with self.assertRaises(ValueError):
            check_decision(plan, d)

    def test_four_packs(self):
        _, d = demo["prepare"](self.root)
        save(
            self.root / PROFILE,
            dict(
                load(self.root / PROFILE),
                backend_review=True,
                frontend_review=True,
                database_review=True,
            ),
        )
        for layer, doc in load(BASE / "examples/database/maps.json").items():
            save(self.root / f".spec/data-maps/LOGIN/{layer}.json", doc)
        for name in ("frontend", "backend", "database"):
            d[name] = load(BASE / f"examples/{name}/login-review.json")
        plan = route(self.root, "LOGIN")[0]
        d["basis"] = plan["basis"]
        self.assertEqual(check_decision(plan, d)["source"], digest(d))

    def test_reports(self):
        _, info, doc = demo["setup"](self.root)
        path = self.root / ".spec/security-results/LOGIN.json"
        rep = self.cmd("report", "LOGIN", path, "build1")
        self.assertEqual(len(rep["reports"]), 12)
        self.assertEqual(rep["approval"], "UNVERIFIED")
        self.assertFalse(self.cmd("history", "LOGIN")[0]["reassess"])
        for i in range(1, 8):
            self.assertFalse(
                self.cmd("gate", "LOGIN", i, self.root, "agent", "build1")[
                    "releaseAuthorized"
                ]
            )
        doc["results"]["sec-01"]["result"] = "UNKNOWN"
        save(path, doc)
        with self.assertRaises(ValueError):
            self.cmd("gate", "LOGIN", 6, self.root, "agent", "build1")

    def test_agent(self):
        x = dict(
            actor="agent",
            revision="rev1",
            checks={
                k: dict(allowed=True, evidence="DEMO") for k in security.REGS["agent"]
            },
        )
        self.assertEqual(security.agent_check(x)["status"], "REVIEW_REQUIRED")
        x["checks"]["AG-03"]["allowed"] = False
        self.assertEqual(security.agent_check(x)["status"], "BLOCKED")
