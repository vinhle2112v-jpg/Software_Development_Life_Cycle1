import os, sys, tempfile, unittest, json, runpy
from pathlib import Path
from unittest.mock import patch, MagicMock
from contextlib import closing

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "skills/sdlc"))
from bridge.cli import dispatch
from bridge.supervisor import main, connect, Worker
from bridge.supervisor.store import snapshot


class Supervisor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.clock = 10000
        env = patch.dict(os.environ, SDLC_STATE_DIR=str(self.home / "data"))
        env.start()
        self.addCleanup(env.stop)
        self.adapter = self.home / "agent"
        self.adapter.write_text("""#!/usr/bin/env python3
import sys,json
q=json.load(sys.stdin)
print(json.dumps(dict(status='DONE',tokens=10,micro_usd=2,output=q['task']+' '+q['instruction'])))
""")
        self.adapter.chmod(0o700)
        self.cfg = self.home / "cfg.json"
        self.cfg.write_text(
            json.dumps(
                dict(
                    account="ACC",
                    provider="local",
                    model="demo:1",
                    tokens=50000,
                    micro_usd=5000,
                    adapter=str(self.adapter),
                )
            )
        )
        self.root = self.create("app")
        self.w = self.open(self.root)
        self.done = dict(status="DONE", tokens=10, micro_usd=2, output="proposal")
        self.limit = dict(
            status="QUOTA",
            not_started=True,
            tokens=0,
            micro_usd=0,
            reset_at=self.clock + 90,
        )

    def open(self, root):
        db = connect(root)
        self.addCleanup(db.close)
        return Worker(root, db, lambda: self.clock)

    def create(self, name):
        root = self.home / name
        root.mkdir()
        dispatch(root, "onboard", "LOCAL")
        (root / "source").write_text("abc")
        dispatch(root, "ai", "init", str(self.cfg), "50000")
        return root

    def add(self, w, jid="T", **opts):
        spec = dict(
            id=jid,
            skill="sdlc-code-review",
            steps=["review"],
            files=["source"],
            depends=[],
            tokens=100,
            micro_usd=10,
            priority=0,
        )
        spec.update(opts)
        with w.tx():
            pin = w.add(spec)["basis"]
            w.control("approve", jid, pin)

    def claim(self, w):
        with w.tx():
            return w.claim()[0]

    def finish(self, w, j, r):
        with w.tx():
            return w.finish(j, r)

    def test_hundred(self):
        w = self.w
        for i in range(1, 101):
            self.add(w, "T" + str(i), depends=["T" + str(i - 1)] if i > 1 else [])
        for i in range(1, 37):
            j = self.claim(w)
            self.assertEqual(j["id"], "T" + str(i))
            self.finish(w, j, self.done)
        self.finish(w, self.claim(w), self.limit)
        w.db.close()
        w = self.open(self.root)
        self.assertEqual(w.tick()["state"], "IDLE")
        (self.root / "source").write_text("updated")
        self.clock += 100
        self.assertEqual(w.tick()["state"], "IDLE")
        self.assertEqual(w.job("T37")["state"], "STALE")
        self.assertEqual(w.project()["spent"], 360)
        (self.root / "source").write_text("abc")
        with w.tx():
            w.control("approve", "T37", w.job("T37")["basis"])
        for i in range(37, 101):
            j = self.claim(w)
            self.assertEqual(j["id"], "T" + str(i))
            self.finish(w, j, self.done)
        self.assertEqual(main(self.root, "status")["completed"], 100)
        self.assertEqual(w.project()["spent"], 1000)

    def test_reset_and_session(self):
        self.add(self.w, steps=["a", "b"])
        j = self.claim(self.w)
        self.finish(self.w, j, self.done)
        self.finish(self.w, self.claim(self.w), self.limit)
        self.clock += 91
        self.assertEqual(self.open(self.root).tick()["state"], "COMPLETED")
        self.assertEqual(main(self.root, "output", "T")[-1]["output"], "T b")

    def test_uncertain(self):
        self.add(self.w)
        j = self.claim(self.w)
        self.clock += 140
        self.w.tick()
        self.assertEqual(self.w.project()["reserved"], 100)
        main(self.root, "reconcile", "T", "5", "1")
        with self.assertRaises(ValueError):
            self.finish(self.w, j, self.done)
        self.assertEqual(self.w.project()["spent"], 5)
        self.assertEqual(self.w.job("T")["state"], "PAUSED")

    def test_shared_account(self):
        b = self.open(self.create("other"))
        self.add(b)
        self.add(self.w)
        main(self.root, "budget", "500", "120", "100")
        j = self.claim(self.w)
        self.assertEqual(b.tick()["state"], "IDLE")
        self.finish(self.w, j, self.limit)
        self.assertEqual(b.tick()["state"], "IDLE")
        self.clock += 99
        self.assertEqual(b.tick()["state"], "COMPLETED")

    def test_worker(self):
        self.add(self.w)
        j = self.claim(self.w)
        self.assertEqual(self.open(self.root).tick()["state"], "IDLE")
        self.finish(self.w, j, self.done)
        with self.assertRaises(ValueError):
            self.finish(self.w, j, self.done)

    def test_unknown(self):
        self.add(self.w)
        self.finish(self.w, self.claim(self.w), dict(self.limit, reset_at=0))
        self.clock += 1000000
        self.assertEqual(self.w.tick()["state"], "IDLE")
        main(self.root, "quota", "available")
        self.assertEqual(self.w.tick()["state"], "COMPLETED")

    def test_guard(self):
        self.add(self.w)
        main(self.root, "stop")
        self.assertEqual(self.w.tick()["state"], "IDLE")
        main(self.root, "start")
        self.adapter.write_text("changed")
        self.assertEqual(self.w.tick()["state"], "IDLE")
        self.assertEqual(self.w.job("T")["state"], "STALE")

    def test_sensitive(self):
        for name in [".env", "../cfg.json", "id_rsa"]:
            with self.assertRaises(ValueError):
                self.add(self.w, files=[name])

    def test_malformed(self):
        self.add(self.w)
        with patch.object(self.w, "invoke", return_value={}):
            self.assertEqual(self.w.tick()["state"], "NEEDS_RECONCILIATION")
        self.assertEqual(self.w.account()["reserved"], 100)

    def test_provider(self):
        execute = runpy.run_path(str(BASE / "examples/supervisor/ollama.py"))["execute"]
        req = dict(
            provider="ollama",
            version=1,
            model="test",
            tokens=32000,
            skill="read",
            files={},
            instruction="review",
            previous=[],
        )
        with patch("http.client.HTTPConnection") as conn:
            res = conn.return_value.getresponse.return_value
            res.status = 429
            res.getheader.return_value = "60"
            self.assertEqual(execute(req)["status"], "QUOTA")
            res.status = 200
            res.read.return_value = b'{"done":true,"response":"result","prompt_eval_count":15,"eval_count":10}'
            self.assertEqual(execute(req)["tokens"], 25)

    def test_codex_windows(self):
        adapter = runpy.run_path(str(BASE / "examples/supervisor/codex_adapter.py"))
        windows = dict(
            primary=dict(usedPercent=100, resetsAt=2000000000),
            secondary=dict(usedPercent=100, resetsAt=2100000000),
        )
        with patch("time.time", return_value=1900000000):
            self.assertEqual(
                adapter["limits"](dict(rateLimits=windows))["reset_at"], 2100000000
            )
        windows["primary"]["resetsAt"] = None
        self.assertEqual(adapter["limits"](dict(rateLimits=windows))["reset_at"], 0)
        self.assertEqual(adapter["limits"](dict(rateLimits={}))["status"], "UNKNOWN")

    def test_unknown_provider(self):
        self.add(self.w)
        self.finish(self.w, self.claim(self.w), dict(self.limit, status="UNKNOWN"))
        self.assertEqual(self.w.account()["quota"], "UNKNOWN")
        self.assertTrue(self.w.account()["stopped"])
        self.assertEqual(self.w.job("T")["state"], "PAUSED")

    def test_retry_limit(self):
        self.add(self.w)
        for n in range(3):
            self.finish(self.w, self.claim(self.w), dict(self.limit, status="RETRY"))
            self.clock += 300
        self.assertEqual(self.w.job("T")["state"], "PAUSED")

    def test_budget_overrun(self):
        self.add(self.w)
        self.finish(self.w, self.claim(self.w), dict(self.done, tokens=101))
        self.assertEqual(self.w.account()["spent"], 101)
        self.assertTrue(self.w.account()["stopped"])

    def test_approval_required(self):
        obj = json.loads((BASE / "examples/supervisor/task.json").read_text(encoding="utf-8"))
        obj["files"] = ["source"]
        with self.w.tx():
            pin = self.w.add(obj)["basis"]
        self.assertEqual(self.w.tick()["state"], "IDLE")
        (self.root / "source").write_text("drift")
        with self.assertRaises(ValueError):
            main(self.root, "approve", obj["id"], pin)

    def test_global_stop(self):
        other = self.open(self.create("other"))
        self.add(other)
        self.add(self.w)
        view = main(self.root, "stop-all")
        self.assertEqual(len(view["projects"]), 2)
        self.assertTrue(all(p["stopped"] for p in view["projects"]))
        self.assertEqual(other.tick()["state"], "IDLE")
        self.assertEqual(self.w.tick()["state"], "IDLE")
