import runpy, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdlc"))
from bridge.engineering import *
from bridge.cli import dispatch
from core.reporting import knowledge_sections

demo = runpy.run_path(str(BASE / "examples/database/demo.py"))


class Database(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        save(self.root / REG, load(BASE / "examples/feature/registry.json"))

    def cmd(self, *args):
        return dispatch(self.root, "database", *args)

    def test_release(self):
        db, info, doc = demo["setup"](self.root)
        p = dict(
            id=db["project"],
            environment=db["environment"],
            scope=db["scope"],
            revision="build1",
        )
        r = compute(db)["LOGIN"]
        q = dict(
            feature="LOGIN",
            feature_digest=r["digests"]["3"],
            engineering_digest=info["decision_digest"],
            mode="release",
        )
        n = dict(skill="sdlc-deployment", action="release")
        f = self.root / "evidence"
        f.write_text("SIMULATION")
        save(
            self.root / ".spec/observations/LOGIN.json",
            dict(
                feature="LOGIN",
                digest=q["feature_digest"],
                revision="build1",
                observations={
                    k: dict(
                        value=v,
                        file=f.name,
                        sha256=sha(f.read_bytes()),
                        task="T",
                        test="T" + str(i % 3 + 1),
                    )
                    for i, (k, v) in enumerate(flat(r).items())
                },
            ),
        )
        l = Ledger(self.root, "agent", db["scope"])
        l.feature_root = self.root
        with closing(l.db):
            protect(self.root, l, p, q, n)
            out = []
            blocks = []
            (self.root / "db-06.txt").write_text("changed")
            knowledge_sections(
                l, "RUN", l.engineering, lambda i, **kw: out.append((i, kw)), blocks
            )
            self.assertIn("STALE_DATABASE", str(blocks))
            self.assertTrue(any(i == 10 and x.get("group") == "db-06" for i, x in out))
            with self.assertRaisesRegex(ValueError, "database checks"):
                protect(self.root, l, p, q, n)

    def test_catalog(self):
        self.assertEqual(
            database.assess_pack(INDEX), dict(database_groups=30, data_contracts=16)
        )
        for k, c in self.cmd("catalog").items():
            self.assertIn(c["title"], self.cmd("guide", k))
            self.assertEqual(c["fields"], get_record(k, {})["practice"]["inputs"])
            self.assertIn(k, LINK[c["owner"]]["database"])
            self.assertEqual(
                self.cmd("contract", c["contract"]),
                database.CONTRACTS[c["contract"]]["items"],
            )

    def test_scope(self):
        self.assertFalse(database.selection(["web"], {"api": {}}))
        self.assertEqual(
            len(
                database.selection(
                    "database scale analytics orm distributed transaction credentials".split(),
                    {"api": {}},
                )
            ),
            30,
        )
        self.assertIn("db-29", database.selection(["cdc"], {}))

    def test_opt_in(self):
        self.assertFalse(self.cmd("plan", "LOGIN")["required"])
        p = dispatch(self.root, "engineering", "init")
        save(self.root / PROFILE, dict(p, database_review=True))
        self.assertEqual(self.cmd("plan", "LOGIN")["status"], "BLOCKED")

    def test_maps(self):
        e = BASE / "examples/database"
        self.assertEqual(
            self.cmd("compare", e / "entities.json", e / "maps.json")["status"],
            "MATCHED",
        )
        issue = self.cmd("compare", e / "entities.json", e / "mismatch.json")["issues"][
            0
        ]
        self.assertEqual((issue["expected"], issue["actual"]), (100, 50))

    def test_properties(self):
        e = BASE / "examples/database"
        for prop, value in [
            ("type", "integer"),
            ("unit", "bytes"),
            ("nullable", True),
            ("format", "email"),
            ("normalization", "none"),
        ]:
            maps = load(e / "maps.json")
            maps["backend"]["User.email"][prop] = value
            self.assertEqual(
                database.cross(load(e / "entities.json"), maps)["issues"][0][
                    "property"
                ],
                prop,
            )

    def test_missing_extra(self):
        e = BASE / "examples/database"
        maps = load(e / "maps.json")
        del maps["frontend"]
        self.assertEqual(
            database.cross(load(e / "entities.json"), maps)["status"], "BLOCKED"
        )
        maps["backend"]["Other.key"] = {"type": "uuid", "nullable": True}
        self.assertIn(
            "Other.key", str(database.cross(load(e / "entities.json"), maps)["issues"])
        )

    def test_invalid(self):
        e = BASE / "examples/database"
        for p, v in [("scale", 4), ("nullable", 1), ("maxLength", 0), ("typo", False)]:
            ents = load(e / "entities.json")
            ents["User.email"]["rules"][p] = v
            with self.assertRaises(ValueError):
                database.cross(ents, load(e / "maps.json"))

    def test_three_reviews(self):
        _, d = demo["prepare"](self.root)
        save(
            self.root / PROFILE,
            dict(load(self.root / PROFILE), backend_review=True, frontend_review=True),
        )
        plan = route(self.root, "LOGIN")[0]
        for name in ["backend", "frontend"]:
            d[name] = load(BASE / f"examples/{name}/login-review.json")
        d["basis"] = plan["basis"]
        self.assertEqual(check_decision(plan, d)["source"], digest(d))
        del d["database"]
        with self.assertRaises(ValueError):
            check_decision(plan, d)

    def test_contracts(self):
        _, d = demo["prepare"](self.root)
        plan = route(self.root, "LOGIN")[0]
        for name, items in d["database"]["contracts"].items():
            for key in list(items[0]):
                v = items[0].pop(key)
                with self.assertRaises(ValueError):
                    check_decision(plan, d)
                items[0][key] = v

    def test_coverage(self):
        _, d = demo["prepare"](self.root)
        plan = route(self.root, "LOGIN")[0]
        for r in d["database"]["groups"].values():
            test = r["test"]
            r["test"] = ""
            with self.assertRaises(ValueError):
                check_decision(plan, d)
            r["test"] = test
        d["database"]["contracts"]["field"][0]["name"] = "User.other"
        with self.assertRaises(ValueError):
            check_decision(plan, d)

    def test_contract_values(self):
        _, d = demo["prepare"](self.root)
        plan = route(self.root, "LOGIN")[0]
        for name, key, bad in [
            ("recovery", "rpoSeconds", -1),
            ("database", "engine", "Other"),
            ("entity", "id", "DC-field"),
            ("query", "p95Ms", 0),
            ("field", "version", "2.0"),
        ]:
            item = d["database"]["contracts"][name][0]
            prev = item[key]
            item[key] = bad
            with self.assertRaises(ValueError):
                check_decision(plan, d)
            item[key] = prev

    def test_drift(self):
        _, info, doc = demo["setup"](self.root)
        target = self.root / ".spec/data-maps/LOGIN/database.json"
        save(target, load(BASE / "examples/database/mismatch.json")["database"])
        self.assertEqual(self.cmd("plan", "LOGIN")["status"], "BLOCKED")
        with self.assertRaises(ValueError):
            assess(self.root, "LOGIN")
        target.unlink()
        with self.assertRaises(ValueError):
            assess(self.root, "LOGIN")

    def test_evidence(self):
        _, info, doc = demo["setup"](self.root)
        with self.assertRaises(ValueError):
            database.results(self.root, info, doc, "old")
        for k, v in [("result", "FAIL"), ("test", "wrong"), ("sha256", "other")]:
            row = doc["results"]["db-01"]
            old = row[k]
            row[k] = v
            self.assertEqual(
                database.results(self.root, info, doc, "build1")["status"], "BLOCKED"
            )
            row[k] = old
        del doc["results"]["db-01"]
        self.assertEqual(
            database.results(self.root, info, doc, "build1")["checks"]["db-01"],
            "MISSING",
        )

    def test_sqlite(self):
        self.assertTrue(
            runpy.run_path(str(BASE / "examples/database/sqlite_lab.py"))["exercise"]()[
                "restore"
            ]
        )
