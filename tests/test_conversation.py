import io, json, os, sqlite3, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import closing

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.cli import dispatch
from bridge.conversation import S, serialize


class Conversation(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name) / "product"
        self.root.mkdir()
        self.home = Path(t.name) / "state"
        p = patch.dict(os.environ, SDLC_STATE_DIR=str(self.home))
        p.start()
        self.addCleanup(p.stop)
        dispatch(self.root, "onboard", "LOCAL")
        self.proposal = dict(
            id="P",
            feature="F",
            session="S",
            skill="sdlc-clarification",
            role="agent",
            actor="agent1",
            text="Hệ thống phải hỗ trợ x.",
        )
        self.reply = dict(
            self.proposal,
            id="E",
            role="user",
            actor="PO",
            refs=["P"],
            text="Đồng ý",
            session="S2",
        )
        self.review = dict(by="PO", evidence="E", reason="accepted")

    def call(self, *args, data=None):
        with patch.object(sys, "stdin", io.StringIO(json.dumps(data))):
            return dispatch(self.root, "conversation", *args)

    def approve(self):
        self.call("import", data=[self.proposal, self.reply])
        return self.call("review", "P", "APPROVED", data=self.review)

    def test_bindings_all(self):
        a = self.call("bindings")
        self.assertEqual(len(a), 121)
        self.assertEqual({v["phase"] for v in a.values()}, set(range(8)))
        self.call(
            "import",
            data=[
                dict(self.proposal, id="M" + str(i), skill=k) for i, k in enumerate(S)
            ],
        )
        self.assertEqual(self.call("report")["records"], 121)
        self.assertEqual(self.call("summary", "S")["omitted"], 109)
        ctx = self.call("context", "F", "512")
        self.assertLessEqual(len(serialize(ctx["items"]).encode()), 512)
        self.assertTrue(ctx["omitted"])

    def test_review(self):
        self.call("import", data=[self.proposal, self.reply])
        self.assertEqual(self.call("show", "E")["status"], "SUGGESTED")
        for review in [dict(self.review, by="other"), dict(self.review, evidence="P")]:
            with self.assertRaises(ValueError):
                self.call("review", "P", "APPROVED", data=review)
        self.assertEqual(self.call("summary", "S")["requirements"], ["P"])

    def test_trace(self):
        self.approve()
        for ref in ["REQ-1", "CODE-2", "TEST-3"]:
            self.call("link", "P", ref)
        trace = self.call("trace", "TEST-3")
        self.assertEqual({r["id"] for r in trace["records"]}, {"P", "E"})
        self.assertIn("CODE-2", trace["references"])
        self.assertEqual(self.call("context", "F")["items"][0]["status"], "APPROVED")
        self.call("forget", "S2")
        self.assertEqual(self.call("show", "P")["status"], "PENDING")

    def test_replace(self):
        self.approve()
        self.call(
            "import",
            data=[dict(self.proposal, id="N"), dict(self.reply, id="E2", refs=["N"])],
        )
        self.call(
            "review", "N", "CONFIRMED", "P", data=dict(self.review, evidence="E2")
        )
        self.assertEqual(self.call("show", "P")["status"], "SUPERSEDED")
        self.assertNotIn("P", [r["id"] for r in self.call("context", "F")["items"]])

    def test_import_atomic(self):
        for b in [
            self.proposal,
            dict(self.reply, status="APPROVED"),
            dict(self.reply, skill="wrong"),
        ]:
            with self.assertRaises(ValueError):
                self.call("import", data=[self.proposal, b])
        self.assertEqual(self.call("sessions"), {})

    def test_transfer(self):
        self.approve()
        self.call(
            "handover",
            "S",
            "agent2",
            data=dict(
                id="H",
                skill="sdlc",
                feature="F",
                actor="agent1",
                refs=["P"],
                text="Check test coverage",
            ),
        )
        self.assertEqual(len(self.call("inbox", "agent2")), 1)
        with self.assertRaises(ValueError):
            self.call("accept", "H", "other")
        self.call("accept", "H", "agent2")
        self.assertFalse(self.call("inbox", "agent2"))

    def test_redaction_retention(self):
        self.call("policy", "detail", "1")
        with patch("bridge.conversation.time.time", return_value=100):
            self.call(
                "capture",
                data=dict(self.proposal, text="a@b.com password: example-value"),
            )
            self.assertIn("detail", self.call("show", "P"))
            self.call("policy", "notes", "2")
            self.assertNotIn("detail", self.call("show", "P"))
        self.assertEqual(self.call("purge")["removed"], 1)
        self.assertNotIn(
            b"example-value", next(self.home.glob("*.sqlite")).read_bytes()
        )
        self.assertTrue(self.call("audit")["verified"])

    def test_isolation(self):
        self.approve()
        other = self.root.parent / "other"
        other.mkdir()
        dispatch(other, "onboard", "OTHER")
        self.assertEqual(dispatch(other, "chat", "sessions"), {})
        self.assertFalse(list(self.root.rglob("*.sqlite")))

    def test_tamper(self):
        self.approve()
        with closing(sqlite3.connect(next(self.home.glob("*.sqlite")))) as db:
            db.execute("delete from records")
            db.commit()
        with self.assertRaises(ValueError):
            self.call("audit")

    def test_host_extraction(self):
        self.call(
            "ingest",
            data=dict(
                session="S",
                feature="F",
                skill="sdlc",
                messages=[
                    dict(
                        role="assistant",
                        actor="agent",
                        id="M",
                        content="Hệ thống phải cho phép tìm kiếm. Có cần bộ lọc?",
                    )
                ],
            ),
        )
        parts = self.call("extract", "S")["candidates"]
        self.assertEqual([i["kind"] for i in parts], ["requirement", "question"])
        self.assertEqual(self.call("show", "M")["role"], "agent")
        self.assertEqual(self.call("summary", "S")["decisions"], [])
