import unittest, runpy, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import calculate, save_source, review
from core.engine import run, example, plan as workflow

demo = runpy.run_path(str(BASE / "examples/engineering/demo.py"))


class Engineering(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.db = load(BASE / "examples/feature/registry.json")
        save(self.root / REG, self.db)
        self.pack = load(BASE / "examples/engineering/pack.json")
        self.r = self.pack["resources"][0]

    def cmd(self, *args):
        return dispatch(self.root, "engineering", *args)

    def activate(self, stack=None, required=None):
        path = self.root / "new.json"
        save(path, self.pack)
        h = self.cmd("inspect", path)["digest"]
        x = self.cmd("install", path, h)
        p = profile(self.root, self.db)
        p.update(
            packs=x["activate_in_profile"],
            stack={"web": "1.0.0"} if stack is None else stack,
            required=required or [],
        )
        save(self.root / PROFILE, p)
        return h

    def test_diagnostics(self):
        self.assertEqual(
            audit(),
            dict(
                engineering_domains=20,
                engineering_resources=273,
                engineering_bindings=121,
                resource_types=8,
            ),
        )

    def test_binding(self):
        self.cmd("init")
        for skill, b in LINK.items():
            out = dispatch(self.root, "feature", "context", "LOGIN", skill)[
                "engineering"
            ]
            self.assertEqual(out["level"], b["level"])
            self.assertLessEqual(out["estimated_tokens"], 4000)

    def test_levels(self):
        for n in range(5):
            x = self.cmd("context", "LOGIN", "sdlc-api-design", n)
            item = x["items"]["api-guide"]
            for i, k in enumerate(["summary", "decision", "practice", "references"]):
                self.assertEqual(k in item, n > i)

    def test_budget(self):
        p = self.cmd("init")
        p["budget"] = 128
        save(self.root / PROFILE, p)
        x = self.cmd("context", "LOGIN", "sdlc", 4)
        self.assertEqual(x["status"], "PARTIAL")
        self.assertLessEqual(x["estimated_tokens"], 128)

    def test_external(self):
        self.activate()
        self.assertEqual(
            self.cmd("read", "LOGIN", "demo-web")["source"], self.r["source"]
        )

    def test_optional_incompatible(self):
        self.activate(stack={})
        self.assertEqual(
            self.cmd("route", "LOGIN")["skipped"]["demo-web"], "INCOMPATIBLE"
        )

    def test_required_incompatible(self):
        self.activate(stack={}, required=["demo-web"])
        self.assertEqual(self.cmd("route", "LOGIN")["status"], "BLOCKED")

    def test_pin(self):
        h = self.activate()
        self.r["title"] = "changed"
        save(self.root / (".spec/engineering/packs/" + h + ".json"), self.pack)
        with self.assertRaises(ValueError):
            self.cmd("route", "LOGIN")

    def test_untrusted_permissions(self):
        self.r["permissions"] = ["write"]
        with self.assertRaises(ValueError):
            self.activate()

    def test_no_scripts(self):
        self.r["command"] = "example"
        with self.assertRaises(ValueError):
            self.activate()

    def test_offline(self):
        self.r["status"] = "ARCHIVED"
        self.activate()
        self.assertEqual(self.cmd("context", "LOGIN", "sdlc")["items"], {})

    def test_expiry(self):
        self.r.update(reviewed="2001-01-01", expires="2002-02-01")
        self.activate()
        self.assertEqual(self.cmd("route", "LOGIN")["status"], "BLOCKED")

    def test_cycle(self):
        self.r["depends"] = ["demo-web"]
        self.activate()
        self.assertEqual(self.cmd("route", "LOGIN")["status"], "BLOCKED")

    def test_conflict(self):
        self.r["conflicts"] = ["frontend-guide"]
        self.activate()
        self.assertEqual(self.cmd("route", "LOGIN")["status"], "BLOCKED")

    def test_unresolved(self):
        self.r["depends"] = ["absent"]
        self.activate()
        self.assertEqual(self.cmd("route", "LOGIN")["status"], "BLOCKED")

    def test_complexity(self):
        doc = demo["draft"](self.root)
        doc["selected"] = "shared"
        with self.assertRaisesRegex(ValueError, "complexity"):
            check_decision(self.cmd("route", "LOGIN"), doc)

    def test_changed_spec(self):
        db, e = demo["setup"](self.root)
        self.assertEqual(
            self.cmd("gate", "LOGIN", self.root, "agent")["review"], "LIVE"
        )
        db["features"]["LOGIN"]["groups"]["quota"]["limit"] = 7
        save(self.root / REG, db)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.cmd("gate", "LOGIN", self.root, "agent")

    def test_drift(self):
        db, e = demo["setup"](self.root)
        p = profile(self.root, db)
        p["stack"]["web"] = "2.0.0"
        save(self.root / PROFILE, p)
        with self.assertRaises(ValueError):
            self.cmd("gate", "LOGIN", self.root, "agent")

    def test_reporting(self):
        db, e = demo["setup"](self.root)
        gov = Ledger(self.root, "agent", db["scope"])
        self.addCleanup(gov.db.close)
        p = dict(example("project"), scope=db["scope"], id=db["project"])
        q = dict(
            example("request"),
            scope=db["scope"],
            feature="LOGIN",
            feature_digest=compute(db)["LOGIN"]["digests"]["3"],
            engineering_digest=e["source"],
        )
        protect(
            self.root,
            gov,
            p,
            dict(q, mode="write"),
            dict(skill="sdlc-coding", action="write"),
        )
        run(gov, p, q, example("adapter"), dict(op="create", seq=0))
        run(gov, p, q, example("adapter"), dict(op="cancel", seq=1, external="CLEAR"))
        x = review(gov, "report", "R1")
        self.assertTrue(
            any(z.get("resource") == "api-guide" for z in x["sections"]["RPT-13"])
        )
        self.assertTrue(
            any(z.get("decision") == e["id"] for z in x["sections"]["RPT-08"])
        )
        human = Ledger(self.root, "owner", db["scope"])
        with closing(human.db):
            human.apply(dict(op="revoke", id="REVOKE", target="AP-ENG", reason="demo"))
        with self.assertRaisesRegex(ValueError, "approval"):
            self.cmd("gate", "LOGIN", self.root, "agent")
        gov.read()
        x = calculate(gov, ["R1"])
        self.assertIn("STALE_ENGINEERING", str(x["sections"]["RPT-15"]))

    def test_bridge(self):
        db, e = demo["setup"](self.root)
        l = Ledger(self.root, "agent", db["scope"])
        with closing(l.db):
            q = dict(
                mode="write",
                feature="LOGIN",
                feature_digest=compute(db)["LOGIN"]["digests"]["3"],
            )
            p = dict(id=db["project"], scope=db["scope"], environment=db["environment"])
            n = dict(skill="sdlc-coding", action="write")
            with self.assertRaisesRegex(ValueError, "engineering decision pin"):
                protect(self.root, l, p, q, n)
            q["engineering_digest"] = e["source"]
            protect(self.root, l, p, q, n)
            self.assertEqual(l.engineering["review"], "LIVE")

    def test_map_skill(self):
        src = self.root / "SKILL.md"
        src.write_text("review this guidance")
        self.r["kind"] = "technical-skill"
        doc = self.root / "reviewed.json"
        save(doc, self.pack)
        with self.assertRaises(ValueError):
            self.cmd("map-skill", src, doc, "bad")
        new = self.cmd("map-skill", src, doc, sha(src.read_bytes()))
        self.assertEqual(new["resources"][0]["status"], "DRAFT")
        path = self.root / "draft.json"
        save(path, new)
        self.assertEqual(self.cmd("compare", doc, path)["changed"], ["demo-web"])

    def test_read_current_report(self):
        db, e = demo["setup"](self.root)
        l = Ledger(self.root, "agent", db["scope"])
        self.addCleanup(l.db.close)
        p = dict(example("project"), scope=db["scope"], id=db["project"])
        q = dict(
            example("request"),
            scope=db["scope"],
            feature="LOGIN",
            feature_digest=compute(db)["LOGIN"]["digests"]["3"],
            engineering_digest=e["source"],
        )
        protect(
            self.root,
            l,
            p,
            dict(q, mode="write"),
            dict(skill="sdlc-coding", action="write"),
        )
        for i, op in enumerate(["create", "cancel"]):
            run(l, p, q, example("adapter"), dict(op=op, seq=i))
        db["features"]["LOGIN"]["groups"]["quota"]["limit"] = 9
        save(self.root / REG, db)
        rep = dispatch(self.root, "report", self.root, "agent", db["scope"], "R1")
        self.assertIn("STALE_ENGINEERING_PROFILE", str(rep))

    def test_simple(self):
        self.db["features"]["THEME"] = new("THEME", "UX", "preference", "low", ["ui"])
        save(self.root / REG, self.db)
        r = self.cmd("route", "THEME")["resources"]
        self.assertIn("frontend-guide", r)
        self.assertFalse(
            {"backend-guide", "api-guide", "ai-guide", "desktop-guide"} & r.keys()
        )
