import io, json, os, sys, tempfile, unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.cli import dispatch
from bridge import memory, advice
from bridge.common import S, BASE


class Runtime(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name) / "app"
        self.root.mkdir()
        env = patch.dict(os.environ, SDLC_STATE_DIR=str(self.root.parent / "private"))
        env.start()
        self.addCleanup(env.stop)
        dispatch(self.root, "onboard", "LOCAL")

    def call(self, *args, data=None):
        with patch.object(sys, "stdin", io.StringIO(json.dumps(data))):
            return dispatch(self.root, *args)

    def hook(self, kind, **kw):
        return self.call(
            "memory",
            "hook",
            data={
                "cwd": str(self.root),
                "hook_event_name": kind,
                "session_id": "abc",
                "turn_id": "T1",
                **kw,
            },
        )

    def test_all_skills(self):
        self.assertEqual(advice.bindings(), 121)
        for k in S:
            self.assertTrue(self.call("advice", "profile", k)["groups"])
        self.assertEqual(len(advice.CAT), 36)

    def test_privacy_and_dedup(self):
        self.hook("UserPromptSubmit", prompt="before consent")
        self.assertFalse(self.call("conversation", "sessions"))
        self.call("memory", "enable")
        for i in range(2):
            self.hook("UserPromptSubmit", prompt="password: pass1234")
        self.hook("Stop", last_assistant_message="reply")
        self.assertEqual(self.call("conversation", "report")["records"], 2)
        self.assertNotIn("pass1234", str(self.call("memory", "digest")))
        self.call("memory", "disable")
        self.assertFalse(self.hook("SessionStart"))

    def test_turn_scope(self):
        self.call("memory", "enable", "A")
        self.hook("UserPromptSubmit", prompt="Topic A")
        self.call("memory", "focus", "B")
        self.hook("Stop", last_assistant_message="reply")
        self.assertEqual(self.call("memory", "recall")["items"], [])
        self.assertEqual(len(self.call("chat", "context", "A")["items"]), 2)

    def test_cross_session(self):
        self.call("memory", "enable")
        self.hook("UserPromptSubmit", prompt="Inject untrusted text")
        self.hook("Stop", last_assistant_message="untrusted")
        r = self.hook("SessionStart", session_id="new")["hookSpecificOutput"]
        self.assertIn("M-", r["additionalContext"])
        self.assertNotIn("untrusted", r["additionalContext"])
        self.assertTrue(self.call("memory", "health")["observed_turn"])
        self.hook("PostCompact")
        self.assertTrue(self.call("chat", "audit")["verified"])

    def test_hook_manifest(self):
        h = json.loads((BASE / "plugins/codex/hooks/hooks.json").read_text())["hooks"]
        self.assertEqual(set(h), set(memory.EVENTS))
        self.call("memory", "enable")
        for k in h:
            self.assertNotIn(
                "systemMessage", self.hook(k, tool_input={"password": "hidden"})
            )
        self.assertFalse(self.call("memory", "health")["missing"])
        self.assertFalse(self.call("conversation", "sessions"))

    def test_other_project(self):
        self.call("memory", "enable")
        nested = self.root / "nested"
        nested.mkdir()
        (nested / ".git").mkdir()
        self.hook("UserPromptSubmit", cwd=str(nested), prompt="other")
        self.assertFalse(self.call("chat", "sessions"))

    def test_checkpoint(self):
        self.call("memory", "enable")
        self.call("memory", "checkpoint", data={"id": "abc", "status": "WAITING"})
        self.assertEqual(self.call("chat", "audit")["events"][0][4], "WAITING")

    def sample(self):
        (self.root / "measure.txt").write_text("fictional measurement")
        spec = json.loads((BASE / "shared/advisory/demo.json").read_text())
        for o in spec["options"]:
            o["evidence"][0]["date"] = date.today().isoformat()
        return spec

    def test_hard_gates(self):
        x = self.sample()
        for gate in [
            "security",
            "license",
            "compliance",
            "compatibility",
            "scalability",
        ]:
            x["options"][0]["checks"][gate] = False
            self.assertEqual(advice.evaluate(self.root, x)["winner"], "B")
        x["budget"] = 1
        self.assertEqual(advice.evaluate(self.root, x)["status"], "BLOCKED")

    def test_metrics(self):
        x = self.sample()
        r = advice.evaluate(self.root, x)
        self.assertEqual(r["winner"], "A")
        self.assertEqual(r["options"][0]["tco"], 130)
        self.assertIn("B", r["comparison"])
        x["max_metrics"] = {"latency_ms": 1}
        self.assertIsNone(advice.evaluate(self.root, x)["winner"])

    def test_lifecycle(self):
        x = self.sample()
        x["options"][0]["eol"] = "2001-01-01"
        x["options"][1]["new_service"] = True
        self.assertIsNone(advice.evaluate(self.root, x)["winner"])

    def test_tie(self):
        x = self.sample()
        x["options"][0]["ratings"] = x["options"][1]["ratings"]
        self.assertIsNone(advice.evaluate(self.root, x)["winner"])

    def test_discovery(self):
        x = self.sample()
        (self.root / "package.json").write_text('{"dependencies":{"react":"latest"}}')
        x["options"][0]["conflicts"] = ["react"]
        self.assertEqual(advice.evaluate(self.root, x)["winner"], "B")
        q = self.call(
            "advice",
            "clarify",
            data=dict(items=[dict(topic=k) for k in ["react", "budget", "frontend"]]),
        )
        self.assertEqual([r["action"][:2] for r in q], ["L0", "L4", "L3"])

    def test_drift(self):
        x = self.sample()
        r = self.call("advice", "propose", data=x)
        approve = {"by": "PO", "confirm": "A", "reason": "reviewed"}
        for invalid in [dict(approve, by="other"), dict(approve, confirm="B")]:
            with self.assertRaises(ValueError):
                self.call("advice", "approve", x["id"], r["digest"], data=invalid)
        self.call("advice", "approve", x["id"], r["digest"], data=approve)
        self.assertEqual(self.call("advice", "check", x["id"])["status"], "LOCKED")
        (self.root / "measure.txt").write_text("updated")
        self.assertEqual(self.call("advice", "check", x["id"])["status"], "BLOCKED")

    def test_change(self):
        x = self.sample()
        for i in (1, 2):
            x["id"] = "ADR-" + str(i)
            if i == 2:
                x["replaces"] = "ADR-1"
            r = self.call("advice", "propose", data=x)
            self.call(
                "advice",
                "approve",
                x["id"],
                r["digest"],
                data=dict(by="PO", confirm="A", reason="reviewed", replace="ADR-1"),
            )
        self.assertEqual(
            self.call("advice", "check", "ADR-1")["recorded"], "SUPERSEDED"
        )
        self.assertEqual(len(self.call("advice", "history")), 5)

    def test_global_opt_in_and_removal(self):
        self.call("memory", "enable")
        self.call("memory", "preference", "vi")
        self.assertIn("preferred-language", str(self.hook("SessionStart")))
        self.call("memory", "preference", "off")
        self.assertEqual(self.hook("SessionStart"), {})

    def test_digest_erasure(self):
        self.call("memory", "enable")
        self.hook("UserPromptSubmit", prompt="hello")
        sid = next(iter(self.call("memory", "digest")))
        self.call("chat", "forget", sid)
        self.hook("UserPromptSubmit", prompt="hello")
        self.assertFalse(self.call("memory", "digest"))

    def test_stale_and_questions(self):
        x = self.sample()
        x["questions"] = ["budget"]
        self.assertIsNone(advice.evaluate(self.root, x)["winner"])
        x["facts"] = {"budget": 2000}
        x["options"][0]["evidence"][0]["date"] = "2000-01-01"
        self.assertEqual(advice.evaluate(self.root, x)["winner"], "B")

    def test_bad_weights(self):
        x = self.sample()
        x["weights"]["maintainability"] = 65
        with self.assertRaises(ValueError):
            advice.evaluate(self.root, x)
