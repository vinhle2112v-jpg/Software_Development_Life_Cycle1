import unittest, json, os, sys, threading, http.client
from pathlib import Path
from unittest.mock import patch
import test_supervisor as fixtures
from bridge.supervisor import main
from bridge.supervisor.web import server
from bridge.supervisor.monitor import poll


class Platform(unittest.TestCase):
    def setUp(self):
        f = fixtures.Supervisor()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.f = f
        self.s = f.w
        self.root = f.root

    def call(self, *args):
        return main(self.root, *args)

    def agent(self, name="A", rank=1):
        self.call("agent", name, "model:1", "100", str(rank), "sdlc-code-review")

    def test_slot(self):
        self.agent()
        self.agent("B")
        for task, agent in [("T1", "A"), ("T2", "A"), ("T3", "B")]:
            self.f.add(self.s, task, agent=agent)
        one = self.f.claim(self.s)
        two = self.f.claim(self.s)
        self.assertEqual((one["id"], two["id"]), ("T1", "T3"))
        self.assertEqual(self.s.tick()["state"], "IDLE")
        self.assertEqual(self.s.account()["reserved"], 200)

    def test_pool(self):
        self.agent()
        self.agent("B")
        self.f.add(self.s, "T1", agent="A")
        self.f.add(self.s, "T2", agent="B")
        self.call("pool", "2")
        self.assertEqual(self.call("status")["completed"], 2)

    def test_assignment(self):
        self.agent("A", 10)
        self.agent("B", 2)
        self.f.add(self.s)
        self.assertEqual(self.call("inspect", "T")["task"]["assignment"]["name"], "B")
        self.call("disable", "B")
        self.s.tick()
        self.assertEqual(self.s.job("T")["state"], "STALE")

    def test_window(self):
        self.call("window", "120", "200", "1", "100")
        self.f.add(self.s, "T1")
        self.f.add(self.s, "T2")
        self.s.tick()
        self.s.tick()
        self.assertEqual(self.s.job("T2")["state"], "WAITING_BUDGET")
        self.f.clock += 120
        self.assertEqual(self.s.tick()["state"], "COMPLETED")

    def test_window_shared(self):
        b = self.f.open(self.f.create("sibling"))
        self.call("window", "90", "180", "2", "200")
        self.f.add(self.s)
        self.f.add(b)
        j = self.f.claim(self.s)
        self.assertIsNone(b.claim())
        self.f.finish(self.s, j, self.f.done)
        self.assertEqual(b.tick()["state"], "COMPLETED")

    def test_memory(self):
        self.call("remember", "RULE", "DECISION", "0", "private note")
        self.assertEqual(len(self.call("memory", "note")), 1)
        self.f.add(self.s, memory=["RULE"])
        self.call("forget", "RULE")
        self.s.tick()
        self.assertEqual(self.s.job("T")["state"], "STALE")

    def test_quality(self):
        self.f.add(self.s, expected=["answer"])
        self.s.tick()
        self.assertEqual(self.s.job("T")["state"], "PAUSED")
        self.assertEqual(self.s.project()["spent"], 10)
        self.assertEqual(self.call("output", "T")[0]["status"], "MISMATCH")

    def test_feedback(self):
        self.f.add(self.s)
        self.s.tick()
        self.call("review", "T", "reject", "missing checks")
        self.assertTrue(self.call("metrics")["recommendations"])
        with self.assertRaises(ValueError):
            self.call("handoff", "T", "OUT")

    def test_handoff(self):
        self.f.add(self.s)
        self.s.tick()
        self.call("review", "T", "accept", "verified")
        self.call("handoff", "T", "OUT")
        self.f.add(self.s, "NEXT", memory=["OUT"])
        self.assertEqual(
            self.call("inspect", "NEXT")["task"]["references"][0]["body"], "T review"
        )

    def test_export(self):
        self.f.add(self.s)
        self.s.tick()
        path = self.f.home / "export.txt"
        checksum = self.call("output", "T")[0]["checksum"]
        with self.assertRaises(ValueError):
            self.call("export", "T", path, checksum)
        self.call("review", "T", "accept", "verified")
        self.call("export", "T", str(path), checksum)
        self.assertEqual(path.read_text(), "T review")
        with self.assertRaises(FileExistsError):
            self.call("export", "T", path, checksum)

    def test_check(self):
        self.f.add(self.s)
        self.s.tick()
        self.assertEqual(self.call("check")["status"], "PASS")
        self.s.db.execute("UPDATE receipts SET output='altered'")
        self.assertEqual(self.call("check")["status"], "BLOCKED")

    def test_restore(self):
        self.f.add(self.s)
        self.f.claim(self.s)
        path = self.f.home / "backup"
        self.call("backup", path)
        with self.assertRaises(ValueError):
            self.call("restore", path)
        with patch.dict(os.environ, SDLC_STATE_DIR=str(self.f.home / "fresh")):
            self.call("restore", path)
            restored = self.call("status")
            self.assertEqual(restored["jobs"][0]["state"], "NEEDS_RECONCILIATION")
            self.assertTrue(restored["project"]["stopped"])

    def test_poll(self):
        self.s.db.execute("UPDATE account SET provider='codex'")
        for mode in ("LIMITED", "AVAILABLE"):
            with patch(
                "subprocess.check_output",
                return_value=json.dumps(dict(status=mode, reset_at=0)).encode(),
            ):
                poll(self.s, True)
                self.assertEqual(self.s.account()["quota"], mode)
                self.assertEqual(poll(self.s)["status"], "DEFERRED")

    def test_web(self):
        srv, url = server(self.root, 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            origin, key = url.split("/#")

            def post(data, auth=key, host=origin):
                c = http.client.HTTPConnection("127.0.0.1", srv.server_port, timeout=3)
                try:
                    c.request(
                        "POST",
                        "/api",
                        json.dumps(data),
                        {"Origin": host, "Authorization": "Bearer " + auth},
                    )
                    response = c.getresponse()
                    response.read()
                    return response.status
                finally:
                    c.close()

            self.assertEqual(post(["status"]), 200)
            self.assertEqual(post(["stop"], "bad"), 403)
            self.assertEqual(post(["stop"], host="https://other.invalid"), 403)
            self.assertEqual(post(["tick"]), 400)
            self.assertEqual(post(["stop"]), 200)
        finally:
            srv.shutdown()
            srv.server_close()
