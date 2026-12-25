import sys, unittest, os, tempfile, io, json
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.cli import dispatch
from bridge import guide as g


class Guide(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "app"
        self.root.mkdir()
        env = patch.dict(os.environ, SDLC_STATE_DIR=str(self.root.parent / "private"))
        env.start()
        self.addCleanup(env.stop)

    def test_contract_knowledge(self):
        for path in (g.BASE / "skills").glob("*/contract.yaml"):
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines.count("knowledge:"), 1, path)
            self.assertIn("  strategy: progressive", lines, path)
            self.assertIn("  context_map: context-map.json", lines, path)

    def test_minimal(self):
        a = g.benchmark(self.root)
        self.assertEqual(a["status"], "PASS", a)
        self.assertFalse(list(self.root.iterdir()))

    def test_scope(self):
        a = g.start(
            self.root, "Tôi muốn xây dựng HRM nội bộ ở Việt Nam", {"scale": "500"}
        )
        self.assertEqual(a["questions"], [])
        self.assertEqual(a["phase"], 1)
        self.assertEqual(a["mode"], "read")
        self.assertEqual(a["domains"], ["hrm"])
        self.assertEqual(
            g.start(self.root, "Tôi không muốn xây dựng HRM")["skills"], []
        )

    def test_unknown_domain(self):
        a = g.start(self.root, "Build an astronomy tracker")
        self.assertEqual(a["domains"], ["generic"])
        self.assertLessEqual(len(a["questions"]), 3)
        self.assertTrue(a["discovery"])

    def test_glossary(self):
        (self.root / "CONTEXT.md").write_text(
            "Payroll.Employee :: Person\nPayroll.Employee :: Contract\nOther.Employee :: Role"
        )
        self.assertEqual(g.glossary(self.root)["conflicts"], ["payroll.employee"])

    def test_packages(self):
        for k in g.S:
            a = g.packet(k, {})
            self.assertEqual(a["status"], "READY", k)
            self.assertEqual(set(a["packet"]["references"]), {"skill"})
            self.assertEqual(g.card(k)["contract"], "2.0")

    def test_context(self):
        k = "sdlc-api-design"
        a = g.packet(k, dict(signals=["credentials", "backend"]))
        self.assertEqual(
            set(a["packet"]["references"]), {"skill", "security", "backend"}
        )
        self.assertEqual(
            g.packet(k, dict(signals=["credentials"], bytes=100))["status"], "BLOCKED"
        )
        self.assertIsNone(g.read(k, "backend", "10")["content"])
        with self.assertRaises(ValueError):
            g.read(k, "../contract.md")

    def test_conflict(self):
        x = dict(field="scope", authority="skill", level="MUST")
        y = dict(x, level="MUST_NOT", authority="constitution")
        with self.assertRaises(ValueError):
            g.resolve_rules([x, y])
        self.assertEqual(g.resolve_rules([dict(x, level="SHOULD"), y]), [y])

    def test_evidence(self):
        k = "sdlc-research"
        a = g.card(k)
        p = self.root / "record"
        p.write_text("fixture")
        item = dict(path="record", sha256=g.sha(p))
        data = dict(
            inputs=dict.fromkeys(a["inputs"], item),
            outputs=dict.fromkeys(a["outputs"], item),
            proofs={r["field"]: item for r in g.rules(k)},
        )
        result = g.verify(self.root, k, data)
        self.assertFalse(result["approval_granted"])
        self.assertEqual(result["status"], "READY_FOR_REVIEW")
        p.write_text("different")
        self.assertEqual(g.verify(self.root, k, data)["status"], "BLOCKED")
        with self.assertRaises(ValueError):
            g.proof(self.root, dict(item, path="../record"))

    def test_invalid_evidence(self):
        self.assertEqual(g.verify(self.root, "sdlc-release", {})["status"], "BLOCKED")

    def test_graph(self):
        a = g.graph("sdlc-api-design")
        self.assertIn("sdlc-research", a["direct"])
        self.assertEqual(a["on_cycle"], "return_to_caller")

    def test_events(self):
        events = ["select", "inspect", "research", "review", "stop"]
        self.assertEqual(g.evaluate(dict(events=events))["status"], "PASS")
        for failed in (events[:-1], events + ["push"], events[::-1]):
            self.assertEqual(g.evaluate(dict(events=failed))["status"], "BLOCKED")

    def test_hook(self):
        dispatch(self.root, "onboard", "TEST")

        def hook(text):
            data = dict(
                session_id="s",
                turn_id="test",
                cwd=str(self.root),
                hook_event_name="UserPromptSubmit",
                prompt=text,
            )
            with patch.object(sys, "stdin", io.StringIO(json.dumps(data))):
                return dispatch(self.root, "memory", "hook")

        self.assertFalse(hook("Tôi muốn xây dựng HRM"))
        dispatch(self.root, "memory", "enable")
        self.assertIn(
            "guide start",
            hook("Tôi muốn xây dựng HRM")["hookSpecificOutput"]["additionalContext"],
        )

    def test_host(self):
        for host in g.HOSTS:
            self.assertTrue(g.cli(self.root, "host", host)["requires_host_check"])

    def test_stocktake(self):
        result = g.stocktake([])
        self.assertEqual(result["skills"], 121)
        self.assertEqual(result["status"], "PASS", result["errors"])

    def test_corrupt(self):
        with patch.object(g, "sha", return_value="bad"):
            self.assertEqual(g.stocktake(["sdlc"])["status"], "BLOCKED")

    def test_native_patch_guard(self):
        dispatch(self.root, "onboard", "TEST")
        dispatch(self.root, "memory", "enable")

        def event(kind, turn="T", session="S"):
            e = dict(
                session_id=session,
                turn_id=turn,
                cwd=str(self.root),
                hook_event_name=kind,
                tool_name="apply_patch",
                prompt="Tôi muốn xây dựng ứng dụng HRM",
            )
            with patch.object(sys, "stdin", io.StringIO(json.dumps(e))):
                return dispatch(self.root, "memory", "hook")

        event("UserPromptSubmit")
        self.assertEqual(
            event("PreToolUse")["hookSpecificOutput"]["permissionDecision"], "deny"
        )
        self.assertFalse(event("PreToolUse", "other"))
        self.assertFalse(event("PreToolUse", session="other"))
