import sys, unittest, tempfile, time, re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from examples.demo import seed, example_data, result
from core.engine import *


class Resources(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        seed(folder.name)
        self.l = Ledger(folder.name, "agent", "TRIP-01")
        self.addCleanup(self.l.db.close)
        self.p, self.q, self.a = [example(k) for k in ["project", "request", "adapter"]]

    def act(self, e):
        return run(
            self.l, self.p, self.q, self.a, example_data(e) if isinstance(e, str) else e
        )

    def dispatch(self):
        self.act("create")
        return self.act("dispatch")["run"]["dispatch"]

    def test_domain(self):
        for text in [
            "chuyển tiền",
            "thanh toán",
            "trưởng nhóm",
            "robot",
            "tìm kiếm bệnh án",
        ]:
            self.assertEqual(profile(self.p, text), "STANDARD")
            self.assertEqual(
                profile(dict(self.p, risk_terms=[text]), text), "HIGH_ASSURANCE"
            )

    def test_independence(self):
        for base in [D.parent, D.parents[1] / "shared"]:
            for p in base.rglob("*"):
                if "examples" not in p.parts and p.suffix in [
                    ".json",
                    ".yaml",
                    ".py",
                    ".md",
                ]:
                    t = re.sub(r"\]\(.*?\)", "]", p.read_text(encoding="utf-8"))
                    if p.name == "README.md":
                        t = re.sub(r"\x60\x60\x60[\s\S]*?\x60\x60\x60", "", t)
                    self.assertNotRegex(
                        t.lower(),
                        r"khoản chi|trưởng nhóm|expense(service|form|\.cs)|chia tiền|trip-01|trip-app|tất toán|chuyển tiền",
                        str(p),
                    )

    def test_transfer(self):
        for text in [
            "Nghiên cứu định dạng CAD",
            "Nghiên cứu mô phỏng vật lý",
            "Nghiên cứu dữ liệu y tế",
            "Nghiên cứu gói SDK",
            "Nghiên cứu lịch vận tải",
        ]:
            self.assertEqual(
                plan(dict(self.q, text=text), self.p)["nodes"][0]["skill"],
                "sdlc-research",
            )

    def test_risk_floor(self):
        self.q["process"] = dict(complexity=1)
        self.p["risk"] = "REGULATED"
        step = self.act("create")["policy"]["slices"][0]
        self.assertEqual(step["depth"], "D4")

    def test_rebalance(self):
        self.q.update(text="soạn đặc tả", intent="specify")
        w = plan(self.q, self.p)
        self.assertEqual(opt.split(self.q, w)["slices"][0]["target_tokens"], 675)
        self.assertEqual(
            opt.split(self.q, w, dict(cursor=1, tokens=900, calls=19))["slices"][0][
                "target_tokens"
            ],
            750,
        )

    def test_questions(self):
        x = opt.questions(example_data("bounded"), example_data("questions"))
        self.assertEqual(x["ask"], ["B", "C"])
        self.assertEqual(x["lookup"], ["D"])

    def test_scope(self):
        self.act("create")
        with self.assertRaisesRegex(ValueError, "SCOPE_BOUNDARY"):
            self.act(dict(example_data("dispatch"), targets=["extra"]))

    def test_context(self):
        x = opt.compress(example_data("content"))
        self.assertEqual(x["omitted"], ["B"])
        self.assertEqual(len(x["sections"]), 1)
        with self.assertRaisesRegex(ValueError, "CONTEXT_LIMIT"):
            opt.compress(dict(example_data("content"), budget=1))

    def test_context_lazy(self):
        self.act("create")
        self.assertEqual(self.act("dispatch")["context"]["memory"], [])

    def test_delta(self):
        d = opt.delta(example_data("before"), example_data("after"))
        self.assertEqual(
            d,
            dict(
                added=["review"],
                removed=["test"],
                modified=["spec"],
                unchanged=["task"],
            ),
        )

    def test_stop(self):
        self.assertEqual(
            opt.terminate(dict(input=True, objective=True, verified=True))["status"],
            "WAITING_INPUT",
        )
        self.assertEqual(opt.terminate(dict(scope=True))["status"], "BLOCKED")
        self.assertEqual(opt.terminate(dict(budget=True))["status"], "PAUSED")

    def test_reserve(self):
        self.q["tokens"] = 650
        self.act("create")
        with self.assertRaisesRegex(ValueError, "BUDGET_EXHAUSTED"):
            self.act("dispatch")
        self.assertEqual(status(self.l, "R1")["tokens"], 650)

    def test_counter(self):
        self.act("create")
        for field, n in dict(
            reviews=4,
            replans=3,
            alternatives=4,
            depth=6,
            parallel=2,
            tools=41,
            expansions=2,
            sources=6,
            research_rounds=3,
            questions=4,
        ).items():
            with self.assertRaises(ValueError, msg=field):
                self.act(dict(example_data("dispatch"), **{field: n}))
        self.assertEqual(status(self.l, "R1")["calls"], 20)

    def test_reuse(self):
        d = self.dispatch()
        self.act(result(self.l, d))
        self.q["id"] = "R2"
        self.act("create")
        e = dict(
            op="reuse",
            seq=1,
            prior="R1",
            output="RES",
            inputs=example_data("dispatch")["inputs"],
        )
        self.assertEqual(self.act(e)["depth"], "D0")
        self.q.update(id="R3", text="Nghiên cứu thay đổi")
        self.act("create")
        with self.assertRaisesRegex(ValueError, "stale reuse"):
            self.act(e)

    def test_no_progress(self):
        d = self.dispatch()
        self.act(dict(result(self.l, d), domain_status="CHANGES_REQUESTED"))
        self.l.apply(
            dict(
                id="RESOLVED",
                op="audit",
                action="R1",
                outcome="RESOLVED",
                source="answer",
            )
        )
        e = dict(example_data("dispatch"), seq=3, resolution="RESOLVED")
        with self.assertRaisesRegex(ValueError, "NO_PROGRESS"):
            self.act(e)
        self.l.apply(
            dict(
                id="K2",
                op="knowledge",
                source="answer",
                finding="new decision",
                expires=4102444800,
            )
        )
        self.assertEqual(
            self.act(dict(e, new_evidence=["K2"]))["run"]["status"], "RUNNING"
        )

    def test_mandatory(self):
        self.q.update(process=dict(mandatory=["extra"]))
        d = self.dispatch()
        with self.assertRaisesRegex(ValueError, "mandatory"):
            self.act(result(self.l, d))

    def test_cost(self):
        d = self.dispatch()
        self.act(dict(result(self.l, d), measured=dict(tokens=310, cost=3, calls=1)))
        rep = opt.report(self.l.query("history"))
        self.assertEqual(rep["estimated"]["tokens"], 600)
        self.assertEqual(rep["measured"]["tokens"], 310)

    def test_change(self):
        with self.assertRaisesRegex(ValueError, "CHANGED_INPUT"):
            plan(
                dict(self.q, text="thiết kế", process=dict(changed=["spec"])),
                dict(self.p, baselines={"1": "BL"}),
            )

    def test_profile_schema(self):
        with self.assertRaises(ValueError):
            check("request", dict(self.q, process=dict(limits=dict(calls=50))))

    def test_docs(self):
        for i in range(5):
            v = opt.doc("DOC-" + str(i), ["A"], ["consent"])
            self.assertEqual(v["mode"], "delta")
            self.assertIn("consent", v["sections"])

    def test_project_identity(self):
        self.act("create")
        self.q.update(id="R2")
        self.p["id"] = "SECOND"
        with self.assertRaisesRegex(ValueError, "environment mismatch"):
            self.act("create")

    def test_timeout(self):
        from unittest.mock import patch

        self.act("create")
        with patch("time.time", return_value=time.time() + 4000):
            with self.assertRaisesRegex(ValueError, "TIME_LIMIT"):
                self.act("dispatch")

    def test_minimal(self):
        self.q["process"] = dict(complexity=1)
        self.assertEqual(self.act("create")["policy"]["slices"][0]["depth"], "D1")
