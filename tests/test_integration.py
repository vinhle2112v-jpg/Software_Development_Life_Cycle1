from pathlib import Path
import sys, json, tempfile, subprocess, unittest, shutil
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.cli import dispatch
from bridge.project import *
from bridge import mcp
from examples.demo import seed, example_data, result
from core.engine import example


class Integration(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name).resolve()

    def cmd(self, *argv):
        return dispatch(self.root, *argv)

    def test_doctor(self):
        d = self.cmd("doctor")
        self.assertEqual((d["integrations"], d["integration_contracts"]), (30, 10))

    def test_contracts(self):
        for file in (I / "contracts").glob("*.schema.json"):
            name = file.name.split(".")[0]
            with self.assertRaises(ValueError):
                contract(name, dict(examples(name), untrusted=True))

    def test_idempotent(self):
        self.cmd("install", "--agent", "codex")
        self.assertFalse(self.cmd("install")["write"])
        self.assertEqual(self.cmd("agent", "detect"), "codex")

    def test_hosts(self):
        for host in HOSTS:
            self.cmd("install", "--agent", host)
            self.assertTrue((self.root / HOSTS[host][0] / "sdlc/SKILL.md").exists())
            self.cmd("uninstall")

    def test_modes(self):
        self.cmd("install", "--agent", "claude-code")
        for kind, count in [("minimal", 1), ("standard", 8), ("full", 121)]:
            self.cmd("update", "--mode", kind)
            self.assertEqual(
                len(list(self.root.glob(".claude/skills/*/SKILL.md"))), count
            )

    def test_manual(self):
        path = self.root / ".agents/skills/sdlc/SKILL.md"
        write(path, b"personal")
        with self.assertRaises(ValueError):
            self.cmd("install", "--agent", "codex")
        self.assertEqual(path.read_bytes(), b"personal")

    def test_edited(self):
        self.cmd("install", "--agent", "codex")
        write(self.root / ".agents/skills/sdlc/SKILL.md", b"custom")
        self.assertEqual(self.cmd("doctor")["health"], "ATTENTION")
        with self.assertRaises(ValueError):
            self.cmd("uninstall")

    def test_dry(self):
        self.cmd("install", "--dry-run")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_instructions(self):
        path = self.root / "AGENTS.md"
        path.write_bytes(b"initial\r\n")
        self.cmd("install", "--agent", "codex", "--instructions")
        self.cmd("init", "F")
        self.cmd("uninstall")
        self.assertEqual(path.read_bytes(), b"initial\r\n")
        self.assertTrue((self.root / ".spec/project.json").is_file())
        self.cmd("rollback")
        self.assertTrue(state(self.root))

    def test_rollback(self):
        self.cmd("install", "--agent", "codex")
        self.cmd("update", "--mode", "standard")
        self.cmd("rollback")
        self.assertEqual(state(self.root)["mode"], "minimal")

    def test_before_write(self):
        self.cmd("install", "--agent", "codex")
        with self.assertRaises(ValueError):
            self.cmd("migrate", "--plan")

    def test_symlink(self):
        try:
            (self.root / ".agents").symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("links unavailable")
        with self.assertRaises(ValueError):
            self.cmd("install", "--agent", "codex")

    def test_onboard(self):
        (self.root / "src").mkdir()
        p = self.cmd("onboard", "APP")
        self.assertEqual(p["revision"], "UNVERIFIED")
        self.assertEqual(p["kind"], "legacy")
        self.assertFalse(p["baselines"])

    def test_workspace(self):
        for name in ("web", "api"):
            (self.root / name).mkdir()
        f = self.root / "map.json"
        save(f, dict(web="web", api="api"))
        self.assertEqual(set(self.cmd("workspace", f)), {"web", "api"})

    def test_pack(self):
        f = I / "extensions/organization.json"
        self.cmd("extension", "install", f)
        self.cmd("extension", "enable", "sample-organization")
        self.assertIn("release", self.cmd("config")["denied"])
        self.cmd("extension", "disable", "sample-organization")
        self.cmd("extension", "remove", "sample-organization")
        self.assertEqual(self.cmd("extension", "list"), {})

    def test_policy(self):
        save(
            self.root / ".sdlc/config/organization.json",
            dict(denied=["write"], limits=dict(calls=2)),
        )
        save(
            self.root / ".sdlc/config/project.json",
            dict(denied=[], limits=dict(calls=10)),
        )
        self.assertEqual(self.cmd("config")["limits"]["calls"], 2)
        self.assertIn("write", self.cmd("config")["denied"])

    def test_negative(self):
        with self.assertRaises(ValueError):
            self.cmd("skill", "sdlc", "../sdlc-coding/SKILL.md")

    def test_ask(self):
        x = self.cmd("ask", "Chỉ nghiên cứu thuật toán")
        self.assertEqual(x["workflow"]["nodes"][0]["action"], "read")
        self.assertFalse(list(self.root.iterdir()))

    def test_integration(self):
        for k in S:
            self.assertIn("integration:", self.cmd("skill", k, "contract.yaml"))

    def test_hooks(self):
        for k in load(I / "hooks.json"):
            self.assertEqual(self.cmd("hook", k)["name"], k)

    def test_native(self):
        for name in ["../outside", "./.spec/file", "./.git/config"]:
            response = native_hook(
                self.root,
                dict(
                    hook_event_name="PreToolUse",
                    tool_name="Edit",
                    tool_input=dict(file_path=name),
                ),
            )
            self.assertEqual(
                response["hookSpecificOutput"]["permissionDecision"], "deny"
            )

    def test_undeclared(self):
        a = dict(
            examples("adapter"),
            session="session",
            verified=True,
            identity="dev",
            capabilities=["file_read"],
            actions=["read", "write"],
        )
        with self.assertRaises(ValueError):
            enforce(
                self.root, dict(actor="dev", skill="sdlc", adapter=a, action="write")
            )

    def test_guarded(self):
        a = dict(
            examples("adapter"),
            session="session",
            verified=True,
            identity="dev",
            capabilities=["file_read", "file_write"],
            actions=["read", "write"],
        )
        p = dict(
            actor="dev",
            skill="sdlc",
            adapter=a,
            action="write",
            files=["src/f"],
            granted_files=["src/f"],
        )
        self.assertTrue(enforce(self.root, p))
        with self.assertRaises(ValueError):
            enforce(self.root, dict(p, files=["src/new"]))

    def test_mcp(self):
        self.assertEqual(len(mcp.tools), 22)
        with self.assertRaises(ValueError):
            mcp.call(self.root, None, "sdlc_get_status", dict(run="R1"))
        with self.assertRaises(ValueError):
            mcp.call(self.root, None, "sdlc_accept", {})
        self.assertIn(
            "SDLC", mcp.call(self.root, None, "sdlc_get_skill", dict(skill="sdlc"))
        )

    def test_git(self):
        if not shutil.which("git"):
            self.skipTest("no Git")
        subprocess.run(["git", "init", "-q", self.root], check=True)
        self.assertTrue(self.cmd("git", "status"))
        self.assertIn(
            "SDLC-Run: r",
            self.cmd("git", "trailers", "f", "t", "req", "rule", "v1", "r"),
        )

    def test_handoff(self):
        seed(self.root)
        p = example("project")
        q = example("request")
        a = dict(
            examples("adapter"),
            name="codex",
            session="session",
            verified=True,
            identity="agent",
            capabilities=["file_read"],
            actions=["read"],
        )
        files = [self.root / (name + ".json") for name in ["p", "q", "a", "e"]]
        for path, obj in zip(files, [p, q, a]):
            save(path, obj)
        for event in [
            example_data("create"),
            example_data("dispatch"),
            dict(seq=2, op="pause", external="CLEAR"),
        ]:
            save(files[-1], event)
            r = self.cmd("event", self.root, *files)
        self.assertEqual(r["run"]["status"], "PAUSED")
        save(files[2], dict(a, name="claude-code", session="new"))
        argv = [self.root, files[0], q["id"], files[2]]
        x = self.cmd("handoff", *argv)
        save(files[-1], x)
        self.assertFalse(
            self.cmd("verify-handoff", *argv, files[-1])["authority_transferred"]
        )
        save(files[-1], dict(x, cursor=55))
        with self.assertRaises(ValueError):
            self.cmd("verify-handoff", *argv, files[-1])
        self.assertEqual(
            self.cmd("progress", self.root, "agent", q["scope"], q["id"])["state"],
            "PAUSED",
        )

    def test_mcp_bridge(self):
        cfg = example_data("policy")
        cfg["actors"]["agent"]["capabilities"] = ["mcp_bridge"]
        save(self.root / "policy.json", cfg)
        q = example("request")
        p = example("project")
        a = dict(
            examples("adapter"),
            name="codex",
            identity="agent",
            verified=True,
            session="test",
            actions=["read"],
            capabilities=["file_read", "mcp_bridge"],
        )
        for actor in ["owner", "agent"]:
            l = Ledger(self.root, actor, p["scope"])
            with closing(l.db):
                for x in example_data("seed"):
                    if (x["op"] in ["constitution", "profile", "policy"]) == (
                        actor == "owner"
                    ):
                        l.apply(x)
        paths = [
            self.root / k for k in [".spec/project.json", "q.json", "a.json", "e.json"]
        ]
        for f, x in zip(paths, [p, q, a]):
            save(f, x)
        for op in ["create", "dispatch"]:
            save(paths[3], example_data(op))
            self.cmd("event", self.root, *paths)
        import io, contextlib

        lines = "\n".join(
            json.dumps(dict(jsonrpc="2.0", id=i + 1, method=method, params=params))
            for i, (method, params) in enumerate(
                [
                    ("tools/list", {}),
                    (
                        "tools/call",
                        dict(name="sdlc_check_permission", arguments={"payload": "{}"}),
                    ),
                    (
                        "tools/call",
                        dict(
                            name="sdlc_request_approval",
                            arguments={
                                "payload": json.dumps(dict(id="req1", source="test"))
                            },
                        ),
                    ),
                    (
                        "tools/call",
                        dict(
                            name="sdlc_create_checkpoint",
                            arguments={"payload": json.dumps(dict(external="CLEAR"))},
                        ),
                    ),
                ]
            )
        )
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(lines)), contextlib.redirect_stdout(output):
            self.cmd("mcp", self.root, "agent", "--bridge", paths[1], paths[2])
        rows = [json.loads(x)["result"] for x in output.getvalue().splitlines()]
        self.assertEqual(len(rows[0]["tools"]), 22)
        for row in rows[1:]:
            self.assertFalse(row["isError"], row)
