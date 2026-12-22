import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from automation import sdlc_code as c

OK = dict(status="AVAILABLE")
LIMIT = dict(status="LIMITED", reset_at=2000)
THREAD = "12345678-1234-1234-1234-123456789abc"


class Coding(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        p = patch.object(c, "STATE", base / "state")
        p.start()
        self.addCleanup(p.stop)
        c.STATE.mkdir()
        self.root = base / "git"
        self.root.mkdir()
        c.git(self.root, "init", "-q")
        c.git(
            self.root,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "test",
            "--allow-empty",
        )
        self.job = dict(
            status="WAITING",
            next=0,
            root=str(self.root),
            checkpoint=c.snapshot(self.root),
            calls=0,
            thread=None,
            prompt="private task",
        )

    def test_restart_and_resume(self):
        def run(root, thread, prompt):
            if thread:
                self.assertEqual(thread, THREAD)
                self.assertEqual((root / "file").read_text(), "partial")
                return thread, "done"
            (root / "file").write_text("partial")
            return THREAD, "limit"

        with (
            patch.object(c, "invoke", side_effect=run) as call,
            patch.object(c, "read_quota", side_effect=[OK, LIMIT, OK]),
            patch.object(c.time, "time", return_value=1000) as clock,
        ):
            c.tick(self.job)
            job = json.loads((c.STATE / "job.json").read_text())
            c.tick(job)
            self.assertEqual(call.call_count, 1)
            clock.return_value = 2001
            c.tick(job)
            c.tick(job)
            self.assertEqual(call.call_count, 2)
            self.assertEqual(job["status"], "DONE")
            self.assertNotIn("private task", (c.STATE / "history.jsonl").read_text())

    def test_unknown(self):
        with (
            patch.object(c, "read_quota", return_value=dict(status="UNKNOWN")),
            patch.object(c, "invoke") as call,
        ):
            c.tick(self.job)
            call.assert_not_called()
            self.assertEqual(self.job["status"], "PAUSED")

    def test_change(self):
        (self.root / "new").write_text("manual")
        c.tick(self.job)
        self.assertEqual(self.job["status"], "PAUSED")

    def test_interrupted(self):
        self.job["status"] = "RUNNING"
        c.tick(self.job)
        self.assertEqual(self.job["status"], "PAUSED")

    def test_preflight(self):
        with patch.object(c, "read_quota", return_value=LIMIT):
            c.tick(self.job)
            self.assertEqual(self.job["calls"], 0)
            self.assertEqual(self.job["next"], 2000)

    def test_cli(self):
        exe = self.root / "codex"
        exe.write_text("""#!/bin/sh
echo '{"type":"thread.started","thread_id":"%s"}'
case "$*" in
    *"resume %s -"*) echo '{"type":"turn.completed"}';;
    *) echo '{"type":"turn.failed","error":{"message":"You hit your usage limit"}}'; exit 1;;
esac
""" % (THREAD, THREAD))
        exe.chmod(0o700)
        with patch.dict(os.environ, PATH=str(self.root) + ":" + os.environ["PATH"]):
            self.assertEqual(c.invoke(self.root, None, "test"), (THREAD, "limit"))
            self.assertEqual(c.invoke(self.root, THREAD, "test"), (THREAD, "done"))

    def test_limit_cap(self):
        self.job["calls"] = 3
        with (
            patch.object(c, "invoke", return_value=(THREAD, "limit")),
            patch.object(c, "read_quota", return_value=OK),
        ):
            c.tick(self.job)
            self.assertEqual(self.job["status"], "PAUSED")
