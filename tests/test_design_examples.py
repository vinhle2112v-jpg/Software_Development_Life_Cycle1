"""Design skill examples must run and must match their own templates."""

import json, re, unittest
from html.parser import HTMLParser
from pathlib import Path

from test_api_example import ROOT, node, runs_typescript, skill

SKILLS = {
    "sdlc-architecture": "architecture",
    "sdlc-architecture-decision": "architecture_decisions",
    "sdlc-component-design": "components",
    "sdlc-data-design": "data_model",
    "sdlc-integration-design": "integrations",
    "sdlc-ui-design": "ui_system",
}
UI = ROOT / "skills/sdlc-ui-design/examples"
VOID = {"input", "meta", "link", "br", "img", "hr"}


def luminance(color):
    parts = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one, two):
    low, high = sorted((luminance(one), luminance(two)))
    return (high + 0.05) / (low + 0.05)


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags, self.open, self.wrapped = [], [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if "label" in self.open:
            self.wrapped.append(attrs)
        if tag not in VOID:
            self.open.append(tag)

    def handle_endtag(self, tag):
        assert self.open.pop() == tag, tag


class DesignExamples(unittest.TestCase):
    def test_readable_from_an_installed_project(self):
        for name in SKILLS:
            root = ROOT / "skills" / name
            files = [p for d in ("examples", "references") for p in (root / d).rglob("*")]
            for path in filter(Path.is_file, files):
                relative = path.relative_to(root).as_posix()
                self.assertTrue(skill(name, relative), relative)

    def test_filled_examples_use_the_template(self):
        for name, output in SKILLS.items():
            template = json.loads(skill(name, "templates/output.json"))
            filled = json.loads(skill(name, f"examples/{output}.json"))
            self.assertEqual(list(filled), list(template), name)
            for section, rows in filled.items():
                self.assertTrue(rows, f"{name} {section}")
                for row in rows:
                    self.assertEqual(set(row), set(template[section][0]), section)

    @unittest.skipUnless(runs_typescript(), "Node.js 22.18 or newer is required")
    def test_typescript(self):
        for name in ("sdlc-component-design", "sdlc-integration-design"):
            with self.subTest(name):
                code = ROOT / "skills" / name / "examples/typescript/*.test.ts"
                result = node("--test", code.as_posix())
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn("# pass 0\n", result.stdout)

    @unittest.skipUnless(runs_typescript(), "Node.js 22.18 or newer is required")
    def test_postgres(self):
        """Skips inside Node unless SDLC_TEST_DATABASE_URL names a test database."""
        code = ROOT / "skills/sdlc-data-design/examples/postgres/*.test.ts"
        result = node("--test", code.as_posix())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_token_contrast(self):
        text = (UI / "tokens.css").read_text(encoding="utf-8")
        themes = [
            dict(re.findall(r"--color-([\w-]+): (#[0-9a-f]{6});", part))
            for part in text.split("@media")
        ]
        self.assertEqual(len(themes), 2)
        self.assertEqual(set(themes[0]), set(themes[1]))
        for theme in themes:
            pairs = [("on-action", "action", 4.5)]
            for back in ("surface", "surface-raised"):
                for front in ("text", "text-muted", "danger", "success"):
                    pairs.append((front, back, 4.5))
                pairs += [("border-control", back, 3), ("focus", back, 3)]
            for front, back, least in pairs:
                with self.subTest(front=front, back=back):
                    self.assertGreaterEqual(contrast(theme[front], theme[back]), least)

    def test_form_is_labelled_and_uses_known_tokens(self):
        text = (UI / "leave-form.html").read_text(encoding="utf-8")
        tokens = (UI / "tokens.css").read_text(encoding="utf-8")
        known = set(re.findall(r"^\s*(--[\w-]+):", tokens, re.M))
        self.assertLessEqual(set(re.findall(r"var\((--[\w-]+)\)", text)), known)
        self.assertNotRegex(text.split("</style>")[0], r"#[0-9a-fA-F]{3,8}\b(?=[;\s])")
        page = Page(text)
        self.assertEqual(page.open, [])
        ids = [a["id"] for _, a in page.tags if "id" in a]
        self.assertEqual(len(ids), len(set(ids)))
        labels = {a.get("for") for tag, a in page.tags if tag == "label"}
        for tag, attrs in page.tags:
            if tag in ("input", "select", "textarea"):
                named = attrs.get("id") in labels or attrs in page.wrapped
                self.assertTrue(named, attrs)
            for target in attrs.get("aria-describedby", "").split():
                self.assertIn(target, ids)


if __name__ == "__main__":
    unittest.main()
