"""Skills with their own guidance must stay specific, consistent and runnable."""

import json, os, re, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/sdlc"))
from bridge.cli import dispatch
from bridge import guide as g

OWN = [
    "sdlc-acceptance",
    "sdlc-api-design",
    "sdlc-architecture",
    "sdlc-architecture-decision",
    "sdlc-business-rules",
    "sdlc-clarification",
    "sdlc-code-review",
    "sdlc-component-design",
    "sdlc-data-design",
    "sdlc-integration-design",
    "sdlc-task-definition",
    "sdlc-ui-design",
]


def document(name, file):
    return (ROOT / "skills" / name / file).read_text(encoding="utf-8")


class SkillGuidance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "app"
        self.root.mkdir()
        env = patch.dict(os.environ, SDLC_STATE_DIR=str(self.root.parent / "private"))
        env.start()
        self.addCleanup(env.stop)

    def test_guidance_is_not_shared(self):
        cards = {k: g.card(k) for k in g.S}
        own = {k: c for k, c in cards.items() if "skill_rules" in c}
        self.assertLessEqual(set(OWN), set(own))
        for name, card in own.items():
            self.assertNotEqual(card["what"], card["when"], name)
            for field in ("why", "when", "when_not", "pattern", "anti_pattern"):
                same = [k for k, c in cards.items() if c[field] == card[field]]
                self.assertEqual(same, [name], field)
            self.assertLessEqual(set(card["which"]), set(g.S) - {name}, name)
        rules = [r for c in own.values() for r in c["skill_rules"]]
        for field in ("id", "field", "what", "why", "how"):
            values = [r[field] for r in rules]
            self.assertEqual(len(values), len(set(values)), field)

    def test_reference_usage_is_specific(self):
        seen = {}
        for name in OWN:
            parts = re.split(r"^## .+$", document(name, "references.md"), flags=re.M)
            self.assertEqual(len(parts), 10, name)
            for part in parts[1:]:
                for label in ("Khi nào", "Lấy gì", "Dùng ở"):
                    self.assertIn("- **" + label + ":**", part, name)
                usage = re.search(r"- \*\*Dùng ở:\*\* (.+)", part)[1]
                self.assertNotIn(usage, seen, (name, seen.get(usage)))
                seen[usage] = name

    def test_card_matches_document(self):
        for name in OWN:
            with self.subTest(name):
                card, text = g.card(name), document(name, "SKILL.md")
                ids = [r["id"] for r in card["skill_rules"]]
                self.assertEqual(
                    re.findall(r"^- \*\*([A-Z]{3}-\d+)\*\*", text, re.M), ids
                )
                self.assertLessEqual(set(ids), {r["id"] for r in g.guard(name)})
                for other in card["which"]:
                    self.assertIn("](../" + other + "/SKILL.md)", text)
                for title in ("Các bước", "Ví dụ minh họa", "Khi nào xong"):
                    self.assertIn("\n## " + title + "\n", text)
                self.assertEqual(g.packet(name, {})["status"], "READY")

    def test_rules_need_evidence(self):
        proof = self.root / "record"
        proof.write_text("fixture", encoding="utf-8")
        item = dict(path="record", sha256=g.sha(proof))
        for name in OWN:
            with self.subTest(name):
                card = g.card(name)
                data = dict(
                    inputs=dict.fromkeys(card["inputs"], item),
                    outputs=dict.fromkeys(card["outputs"], item),
                    proofs={r["field"]: item for r in g.rules(name)},
                )
                result = g.verify(self.root, name, data)
                self.assertEqual(result["status"], "READY_FOR_REVIEW")
                rule = card["skill_rules"][3]
                del data["proofs"][rule["field"]]
                result = g.verify(self.root, name, data)
                self.assertEqual(result["failed"], [rule["id"]])

    def test_question_groups(self):
        text = document("sdlc-clarification", "references/questions.md")
        rows = re.findall(r"^\| (\d+) \|", text, re.M)
        self.assertEqual(rows, [str(i) for i in range(1, 11)])

    def test_templates(self):
        for name in OWN:
            self.assertTrue(json.loads(document(name, "templates/output.json")), name)

    def test_lookup_commands_run(self):
        """Every command in references.md works after its documented preparation."""
        dispatch(self.root, "init", "DEMO")
        dispatch(self.root, "feature", "init")
        dispatch(self.root, "feature", "add", "LEAVE", "HR", "leave", "standard")
        dispatch(self.root, "engineering", "init")
        setup = ("init ", "feature init", "feature add ", "engineering init")
        for name in OWN:
            text = document(name, "references.md")
            commands = set(re.findall(r"`sdlc ([^`]+)`", text))
            lookups = [c for c in sorted(commands) if not c.startswith(setup)]
            self.assertIn("feature context ID " + name, lookups)
            self.assertIn("engineering context ID " + name, lookups)
            if "feature trace ID" in lookups:
                # Trace needs a complete dossier, which the document must say.
                lookups.remove("feature trace ID")
                self.assertIn("incomplete draft", text)
                with self.assertRaisesRegex(ValueError, "incomplete draft"):
                    dispatch(self.root, "feature", "trace", "LEAVE")
            for command in lookups:
                args = ["LEAVE" if a == "ID" else a for a in command.split()]
                with self.subTest(skill=name, command=command):
                    self.assertIsNotNone(dispatch(self.root, *args))

    def test_trace_on_complete_dossier(self):
        spec = self.root / ".spec"
        spec.mkdir()
        example = json.loads(
            (ROOT / "examples/feature/registry.json").read_text(encoding="utf-8")
        )
        dispatch(self.root, "init", example["scope"])
        project = json.loads((spec / "project.json").read_text(encoding="utf-8"))
        example.update(project=project["id"], environment=project["environment"])
        (spec / "features.json").write_text(json.dumps(example), encoding="utf-8")
        self.assertTrue(dispatch(self.root, "feature", "trace", "LOGIN"))


if __name__ == "__main__":
    unittest.main()
