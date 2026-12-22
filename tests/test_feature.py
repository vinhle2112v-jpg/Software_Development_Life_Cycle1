from pathlib import Path
import sys, tempfile, unittest, runpy, copy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.features import *
from bridge.cli import dispatch

EX = BASE / "examples/feature"
setup = runpy.run_path(str(EX / "demo.py"))["setup"]


class Feature(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.db = load(EX / "registry.json")
        self.f = self.db["features"]["LOGIN"]
        self.g = self.f["groups"]
        self.store()

    def store(self):
        save(self.root / REG, self.db)

    def runf(self, *args):
        return dispatch(self.root, "feature", *args)

    def check(self):
        self.store()
        return self.runf("check", "LOGIN")

    def test_catalog(self):
        self.assertEqual(
            (len(C), len(BIND), len(self.runf("mechanisms"))), (36, 121, 24)
        )
        for k, v in C.items():
            self.assertIn(v["owner"], BIND)

    def test_context(self):
        for k in BIND:
            self.assertEqual(
                self.runf("context", "LOGIN", k)["binding"], S[k]["feature"]
            )

    def test_lazy(self):
        f = self.runf("template", "NEW", "DEMO", "internal", "low")
        self.assertNotIn("api", f["groups"])
        self.assertNotIn("negative", f["groups"]["acceptance"])

    def test_not_ready(self):
        del self.g["quota"]["limit"]
        self.assertEqual(self.check()["states"]["quota"], "MISSING")

    def test_credentials(self):
        self.g["api"]["method"] = "GET"
        self.assertEqual(self.check()["status"], "BLOCKED")

    def test_inherit(self):
        self.assertEqual(
            self.runf("show", "LOGIN")["origins"]["api.contentType"], "inherited"
        )

    def test_lock(self):
        self.g["api"]["contentType"] = "text/html"
        self.assertEqual(self.check()["status"], "BLOCKED")

    def test_override(self):
        std = self.db["standards"]["api"]
        std["locked"] = []
        self.g["api"]["contentType"] = "application/xml"
        self.f["overrides"]["api.contentType"] = dict(
            base=digest(std), reason="XML contract"
        )
        self.assertEqual(self.check()["status"], "DRAFT_COMPLETE")
        std["version"] = "2"
        self.assertEqual(self.check()["status"], "BLOCKED")

    def test_cycle(self):
        self.f["parent"] = "LOGIN"
        with self.assertRaises(ValueError):
            self.check()

    def test_research(self):
        self.f["issues"] = [
            dict(path="quota.limit", status="NEEDS_RESEARCH", detail="vendor policy")
        ]
        self.assertEqual(self.check()["issues"][0]["next"], "sdlc-research")

    def test_partial(self):
        del self.g["verification"]["tests"]["T3"]
        self.assertEqual(self.check()["status"], "BLOCKED")
        self.runf("snapshot", "LOGIN", "2")
        with self.assertRaises(ValueError):
            self.runf("snapshot", "LOGIN", "3")

    def test_duplicate(self):
        self.db["features"]["OTHER"] = copy.deepcopy(self.f)
        self.assertEqual(self.check()["status"], "BLOCKED")

    def test_history(self):
        old = self.runf("archive")["archive"]
        self.g["quota"]["limit"] = 10
        self.store()
        self.assertEqual(self.runf("impact", old)["LOGIN"]["recheck"], ["3"])
        self.assertEqual(len(self.runf("history")), 1)
        save(Path(old), {})
        with self.assertRaises(ValueError):
            self.runf("history")

    def test_transitive(self):
        self.db["features"]["OTHER"] = new("OTHER", "TEST", "service", "low", [])
        self.f["depends"] = ["OTHER"]
        self.store()
        old = self.runf("archive")["archive"]
        self.db["features"]["OTHER"]["groups"]["purpose"]["outcome"] = "new outcome"
        self.store()
        self.assertEqual(self.runf("impact", old)["LOGIN"]["recheck"], ["2", "3"])

    def test_report(self):
        r = self.runf("report", "LOGIN", EX / "mismatch.json")
        self.assertEqual(
            {x["status"] for x in r["rows"]},
            {"MISSING", "UNVERIFIED", "VIOLATED", "OUT_OF_SCOPE"},
        )

    def test_gate(self):
        self.db = setup(self.root)
        self.assertEqual(
            self.runf("gate", "LOGIN", self.root, "agent")["status"], "READY"
        )
        self.db["features"]["LOGIN"]["groups"]["api"]["endpoint"] = "/changed"
        self.store()
        self.runf("gate", "LOGIN", self.root, "agent", "2")
        with self.assertRaisesRegex(ValueError, "STALE"):
            self.runf("gate", "LOGIN", self.root, "agent")

    def test_revoke(self):
        setup(self.root)
        l = Ledger(self.root, "owner", "DEMO-01")
        with closing(l.db):
            l.apply(dict(op="revoke", id="R", target="A2", reason="demo"))
        with self.assertRaises(ValueError):
            self.runf("gate", "LOGIN", self.root, "agent")

    def test_bridge(self):
        db = setup(self.root)
        l = Ledger(self.root, "agent", "DEMO-01")
        p = dict(id="DEMO", scope=l.s, environment="sandbox", revision="r1")
        q = dict(mode="write", feature="LOGIN")
        with closing(l.db):
            n = dict(skill="sdlc-coding", action="write")
            with self.assertRaises(ValueError):
                protect(self.root, l, p, q, n)
            r = compute(db)["LOGIN"]
            q["feature_digest"] = r["digests"]["3"]
            protect(self.root, l, p, q, n)
            n = dict(skill="sdlc-deployment", action="release")
            f = self.root / "result.txt"
            f.write_text("simulated")
            obs = dict(
                feature="LOGIN",
                digest=q["feature_digest"],
                revision="r1",
                observations={
                    k: dict(
                        value=v,
                        file=f.name,
                        sha256=sha(f.read_bytes()),
                        task="TASK",
                        test="T" + str(i % 3 + 1),
                    )
                    for i, (k, v) in enumerate(flat(r).items())
                },
            )
            save(self.root / ".spec/observations/LOGIN.json", obs)
            protect(self.root, l, p, q, n)
            f.write_text("changed")
            with self.assertRaises(ValueError):
                protect(self.root, l, p, q, n)

    def test_dispatch_enforces(self):
        setup(self.root)
        p = dict(load(D / "examples/project.json"), id="DEMO", scope="DEMO-01")
        q = dict(
            load(D / "examples/request.json"),
            scope="DEMO-01",
            mode="draft",
            intent="sdlc-coding",
            text="test feature",
            feature="LOGIN",
            feature_digest="0" * 64,
        )
        a = dict(
            load(BASE / "integration/examples/adapter.json"),
            identity="agent",
            verified=True,
            session="offline",
            actions=["read", "draft"],
            capabilities=["file_read", "file_write"],
        )
        files = [self.root / f"{i}.json" for i in range(4)]
        for file, value in zip(files, [p, q, a, load(D / "examples/create.json")]):
            save(file, value)
        dispatch(self.root, "event", self.root, *files)
        save(files[-1], load(D / "examples/dispatch.json"))
        with self.assertRaisesRegex(ValueError, "feature digest"):
            dispatch(self.root, "event", self.root, *files)

    def test_rules(self):
        self.assertEqual(len(self.runf("rules", "LOGIN")), 6)

    def test_add(self):
        self.runf("add", "PREF", "UI", "settings", "low", "ui")
        self.assertEqual(self.runf("check", "PREF")["status"], "BLOCKED")
        with self.assertRaises(ValueError):
            self.runf("add", "PREF", "UI", "settings", "low", "ui")

    def test_unchanged_baseline(self):
        v = self.runf("snapshot", "LOGIN", "2")
        self.g["quota"]["limit"] = 9
        self.store()
        self.assertEqual(self.runf("snapshot", "LOGIN", "2"), v)
