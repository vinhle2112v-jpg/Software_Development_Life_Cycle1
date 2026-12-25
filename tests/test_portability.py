"""Hook, path and encoding regressions that must hold on Windows and Linux."""

import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path, PureWindowsPath
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/sdlc-design/scripts"))
import design


class Portability(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def launch(self, *args, stdin=None):
        """Run the real CLI. Any text I/O relying on the locale encoding is an error."""
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("PYTHONUTF8", "PYTHONIOENCODING")
        }
        flags = ["-B", "-X", "warn_default_encoding", "-W", "error::EncodingWarning"]
        return subprocess.run(
            [sys.executable, *flags, str(ROOT / "launch.py"), *args],
            cwd=self.root,
            env=env,
            input=(stdin or "").encode("utf-8"),
            capture_output=True,
        )

    def hook(self, path):
        event = dict(
            hook_event_name="PreToolUse",
            tool_name="Write",
            tool_input=dict(file_path=path),
        )
        r = self.launch("host-hook", stdin=json.dumps(event, ensure_ascii=False))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_hook_allows_project_file(self):
        self.assertEqual(self.hook("src/tài liệu.py"), {})

    def test_hook_denies_control_data(self):
        for path in (".spec/project.json", ".git/config", "../outside.py"):
            out = self.hook(path)["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "deny", path)

    def test_encoding(self):
        r = self.launch("doctor")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["health"], "OK")
        r = self.launch("guide", "start", stdin="Tôi muốn xây dựng HRM.")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Phê duyệt".lower(), r.stdout.decode("utf-8").lower())
        self.assertEqual(json.loads(r.stdout)["skills"][0], "sdlc-inception")

    def test_windows_path(self):
        data = (ROOT / "examples/design-trip/registry.json").read_bytes()
        with patch.object(design, "Path", PureWindowsPath):
            design.graph(json.loads(data))
            for bad in ("artifacts\\SYS-01.json", "artifacts/../x.json", "/x.json"):
                registry = json.loads(data)
                registry["artifacts"][0]["path"] = bad
                with self.assertRaisesRegex(ValueError, "path"):
                    design.graph(registry)


if __name__ == "__main__":
    unittest.main()
