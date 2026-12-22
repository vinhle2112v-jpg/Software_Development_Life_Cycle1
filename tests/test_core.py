import unittest, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from examples.demo import seed, example_data, result
from core.engine import *


class CoreTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        seed(t.name)
        self.l = Ledger(t.name, "agent", "TRIP-01")
        self.addCleanup(self.l.db.close)
        self.p, self.q, self.a = [example(n) for n in ["project", "request", "adapter"]]

    def act(self, e):
        return run(
            self.l, self.p, self.q, self.a, example_data(e) if type(e) == str else e
        )["run"]

    def dispatch(self):
        self.act("create")
        return self.act("dispatch")["dispatch"]

    def test_completed(self):
        d = self.dispatch()
        self.assertEqual(self.act(result(self.l, d))["status"], "COMPLETED")
        with self.assertRaises(ValueError):
            self.act("dispatch")

    def test_repeat(self):
        self.dispatch()
        with self.assertRaises(ValueError):
            self.act("dispatch")
        self.assertEqual(status(self.l, "R1")["calls"], 19)

    def test_needs_changes(self):
        d = self.dispatch()
        self.assertEqual(
            self.act(dict(result(self.l, d), domain_status="CHANGES_REQUESTED"))[
                "status"
            ],
            "BLOCKED",
        )

    def test_break_gate(self):
        d = self.dispatch()
        e = result(self.l, d)
        self.l.apply(
            dict(
                op="evidence",
                id="fail",
                target="RES",
                check="spec",
                result="FAIL",
                source="retest",
                digest=sha(b"failed"),
            )
        )
        with self.assertRaises(ValueError):
            self.act(e)

    def test_forecast(self):
        self.q["tokens"] = 300
        self.act("create")
        with self.assertRaises(ValueError):
            self.act("dispatch")
        self.assertEqual(status(self.l, "R1")["calls"], 20)

    def test_drift(self):
        self.dispatch()
        self.act(dict(op="pause", seq=2, external="CLEAR"))
        self.p["revision"] = "r2"
        with self.assertRaises(ValueError):
            self.act(dict(op="resume", seq=3))

    def test_unknown(self):
        self.dispatch()
        cp = self.act(dict(op="pause", seq=2, external="UNKNOWN"))["refs"]["checkpoint"]
        with self.assertRaises(ValueError):
            self.act(dict(op="resume", seq=3))
        self.l.apply(
            dict(
                op="audit", id="REC", action=cp, outcome="RECONCILED", source="external"
            )
        )
        self.assertEqual(
            self.act(dict(op="reconcile", seq=3, receipt="REC"))["status"], "RUNNING"
        )

    def test_links(self):
        for parent, k in [
            (ROOT[5], "release-intake"),
            (ROOT[5], "release-readiness"),
            (ROOT[6], "change-approval"),
        ]:
            target = "sdlc-" + k
            self.assertEqual(references(parent, target, "missing", [], 2), "CALL")
            self.assertEqual(references(parent, target, "invalid", [], 2), "BLOCK")
            self.assertEqual(
                references(parent, target, "missing", [target], 2), "BLOCK"
            )
            self.assertEqual(references(parent, target, "missing", [], 0), "BLOCK")

    def test_examples(self):
        for c in ["request", "project", "context", "adapter", "run", "workflow"]:
            with self.assertRaises(ValueError):
                check(c, dict(example(c), extra=True))

    def test_cases(self):
        t = evaluate(example_data("cases"))
        self.assertEqual(t["passed"], 18)

    def test_producer(self):
        with self.assertRaises(ValueError):
            producer("review")
        self.assertEqual(producer("review", "sdlc-code-review"), "sdlc-code-review")

    def test_legacy(self):
        with tempfile.TemporaryDirectory() as t:
            Path(t, "src").mkdir()
            p = onboard(t, "TRIP-01")
            self.assertEqual(p["kind"], "legacy")
            self.assertFalse(p["baselines"])

    def test_blocked(self):
        self.a["verified"] = False
        with self.assertRaises(ValueError):
            self.act("create")

    def test_permission(self):
        with self.assertRaises(ValueError):
            adapter(self.a, "agent", "release")

    def test_risk(self):
        self.assertEqual(
            profile(dict(self.p, risk_terms=["chuyển tiền"]), "chuyển tiền"),
            "HIGH_ASSURANCE",
        )

    def test_every_skill(self):
        for n, b in B.items():
            if n == "sdlc":
                continue
            w = plan(dict(self.q, intent=n), self.p)
            self.assertEqual(w["nodes"][0]["skill"], n)
            self.assertEqual(b["writes"], S[n]["outputs"])

    def test_graph(self):
        with self.assertRaises(ValueError):
            graph([dict(id="X", skill=ROOT[0], needs=["X"])])

    def test_gaps(self):
        with self.assertRaises(ValueError):
            resolve(dict(self.p, baselines={"2": "MISSING"}))

    def test_handoff(self):
        path = self.l.root
        p = load(path / "policy.json")
        p["actors"]["agent"]["skills"] = p["skills"] = ROOT[:2] + [
            "sdlc",
            "sdlc-handoff",
        ]
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "policy.json").write_bytes(encoded(p))
            l = Ledger(t, "agent", "TRIP-01")
            h = Ledger(t, "owner", "TRIP-01")
            self.addCleanup(l.db.close)
            self.addCleanup(h.db.close)
            self.l = l
            for e in example_data("seed"):
                (h if e["op"] in ("policy", "profile", "constitution") else l).apply(e)
            self.q.update(text="Soạn đặc tả", mode="draft")
            self.a["actions"].append("draft")
            self.act("create")

            def step(i, skill, output, inputs):
                d = self.act(dict(example_data("dispatch"), seq=i, inputs=inputs))[
                    "dispatch"
                ]
                key = "RES" + str(i)
                l.apply(
                    dict(
                        op="artifact",
                        id=key,
                        skill=skill,
                        revision="1",
                        output=output,
                        source="fixture",
                        digest=sha(key.encode()),
                    )
                )
                l.apply(
                    dict(
                        op="evidence",
                        id="EV" + key,
                        target=key,
                        check="spec",
                        result="PASS",
                        source="test",
                        digest=sha(b"passed"),
                    )
                )
                l.apply(
                    dict(op="gate", id="G" + key, target=key, evidence=["EV" + key])
                )
                l.apply(
                    dict(
                        op="link", id="L" + key, target=d, other=key, relation="result"
                    )
                )
                return dict(
                    op="return",
                    dispatch=d,
                    seq=i + 1,
                    inputs=inputs,
                    status="COMPLETED",
                    domain_status="PASS",
                    output=key,
                )

            e = step(1, ROOT[0], "handoff", dict(request="K"))
            h.apply(
                dict(
                    op="approve",
                    id="AP",
                    target="RES1",
                    receipt="simulation",
                    expires=4102444800,
                )
            )
            l.apply(
                dict(
                    op="baseline", id="B1", approval="AP", target="RES1", seal="fixture"
                )
            )
            self.assertEqual(self.act(dict(e, baseline="B1"))["status"], "PLANNED")
            with self.assertRaises(ValueError):
                step(3, ROOT[1], "spec", dict(handoff="K", scope="P"))
            self.assertEqual(
                self.act(step(3, ROOT[1], "spec", dict(handoff="B1", scope="P")))[
                    "status"
                ],
                "COMPLETED",
            )
