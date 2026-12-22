"""End-to-end tests use synthetic receipts and isolated directories only."""
import json
import sys
import tempfile
import unittest
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import test_design

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/sdlc-planning/scripts"))
import plan


class Planning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = test_design.DesignTests("test_flow")
        fixture.setUp()
        cls.addClassCleanup(fixture.doCleanups)
        fixture.approve()
        fixture.gate("seal")
        cls.source = fixture.d.parent

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        directory = Path(tmp.name)
        shutil.copytree(self.source, directory, dirs_exist_ok=True)
        self.p = directory / "plan"
        shutil.copytree(ROOT / "examples/plan-trip", self.p)
        plan.write(self.p/"inputs.json",dict(scope="scope.json",spec="../spec",design="../design"))
        self.src = plan.Sources(self.p)
        self.data = plan.read(self.p/"plan.json")
        self.data["binding"] = self.src.binding.copy()
        plan.write(self.p/"plan.json", self.data)

    def seal(self):
        check = plan.gate(self.p,self.src,"check")
        plan.write(self.p/"review.json",dict(**check,reviewer="reviewer",status="PASS",
                                              findings=[],at="2026-01-10T08:00:00Z"))
        reviewed = plan.gate(self.p,self.src,"review")
        plan.write(self.p/"approval.json",dict(**reviewed,by="demo-owner",status="approved",
            scope_id="TRIP-01",version="1.0.0",confirmation_ref="DEMO-ONLY",at="2026-01-11T08:00:00Z"))
        self.digest = plan.gate(self.p,self.src,"seal")["checksum"]

    def event(self, eid, to, task="T01", actor="dev", **kwargs):
        event=dict(id=eid,task=task,actor=actor,to=to,**kwargs)
        return plan.execution(self.p,self.data,self.digest,"event",event)

    def claim(self):
        return self.event("1","ASSIGNED",profile="backend",readiness_ref="ok")

    def test_seal(self):
        self.seal()
        self.assertEqual(plan.gate(self.p,self.src,"verify")["checksum"],self.digest)
        self.assertEqual(plan.gate(self.p,self.src,"seal")["checksum"],self.digest)
        plan.write(self.p/"baseline/registry.json",{})
        with self.assertRaises(ValueError):
            plan.gate(self.p,self.src,"verify")

    def test_source_or_scope(self):
        self.data["binding"]["revision"]=2
        with self.assertRaises(ValueError):
            plan.validate(self.data,self.src)
        plan.write(self.p/"scope.json",{"scope_id":"wrong"})
        with self.assertRaises(ValueError):
            plan.Sources(self.p)

    def test_graph(self):
        result=plan.graph(self.data)
        self.assertEqual(result["waves"],[["T01","T02"],["T03"]])
        self.assertEqual(result["critical_minutes"],100)
        self.data["tasks"][0]["depends_on"]=["T02"]
        self.data["tasks"][1]["depends_on"]=["T01"]
        with self.assertRaises(ValueError):
            plan.graph(self.data)

    def test_conflict(self):
        self.data["tasks"][0]["write"].append("ui")
        self.assertEqual(len(plan.graph(self.data)["waves"]),3)
        self.seal()
        self.assertNotIn("T02",self.claim()["available"])

    def test_task_contract(self):
        for key,value in [("refs",["ghost"]),("permissions",["deploy"]),("actions",["scope_change"]),
                          ("contract_version","0"),("verification",[]),("write",["../bad"]),
                          ("actions",["new_dependency"]),("estimate_tokens",[1,90000,100000])]:
            with self.subTest(field=key):
                data=json.loads(json.dumps(self.data))
                data["tasks"][0][key]=value
                with self.assertRaises(ValueError):
                    plan.validate(data,self.src)

    def test_context_and_budget(self):
        task=self.data["tasks"][0]
        packet=self.src.package(task)
        self.assertIn("DEC-01",packet["records"])
        self.assertNotIn("AC-03",packet["records"])
        task["budget"]["input"]=1
        with self.assertRaises(ValueError):
            self.src.package(task)
        self.data["token_limit"]=1
        task["budget"]["input"]=9000
        with self.assertRaises(ValueError):
            plan.validate(self.data,self.src)

    def test_authority_routing(self):
        self.assertEqual(plan.authority(["reuse"]), "agent")
        self.assertEqual(plan.authority(["unknown"]), "approval")
        self.assertEqual(plan.authority(["deploy","change_design"]), "phase_3")
        self.assertEqual(plan.authority(["business_rule"]), "phase_2")
        self.assertEqual(plan.authority(["business_rule","scope_change"]), "phase_1")

    def test_scope_event_and_budget(self):
        self.seal()
        self.claim()
        self.event("2","IN_PROGRESS")
        with self.assertRaises(ValueError):
            self.event("3","IMPLEMENTED",actor="another")
        event=dict(id="u",actor="dev",task="T01",usage=dict(tokens=19000,tool_calls=1,basis="measured"))
        state=plan.execution(self.p,self.data,self.digest,"event",event)
        self.assertEqual(state["over_budget"],["T01"])
        with self.assertRaises(ValueError):
            self.event("3","IMPLEMENTED")
        log=plan.execution(self.p,self.data,self.digest,"history")
        self.assertEqual(log[-1]["event"],event)

    def test_changed_after_review(self):
        self.seal()
        self.data["tasks"][0]["title"]="Edited"
        plan.write(self.p/"plan.json",self.data)
        with self.assertRaises(ValueError):
            plan.gate(self.p,self.src,"seal")
        self.assertEqual(self.digest,plan.gate(self.p,self.src,"verify")["checksum"])

    def test_hard_dependency_guard(self):
        self.seal()
        with self.assertRaises(ValueError):
            self.event("1","ASSIGNED",task="T03",profile="qa",readiness_ref="fake")
        with self.assertRaises(ValueError):
            self.event("1","ASSIGNED",profile="qa",readiness_ref="fake")

    def test_impact(self):
        result=plan.impact(self.data,["T02"],self.src)
        self.assertEqual(result["review_tasks"],["T02","T03"])
        self.assertIn("T01",plan.impact(self.data,["FR-01"],self.src)["review_tasks"])

    def test_checkpoint(self):
        self.seal()
        self.claim()
        self.event("2","IN_PROGRESS")
        cp=dict(revision="r",next_action="test",files=["a"],completed=[],remaining=["test"],issues=[],verification=[])
        result=self.event("3","PAUSED",checkpoint=cp,usage=dict(tokens=10,tool_calls=2,basis="measured"))
        self.assertEqual(result["total_tokens"],10)
        self.assertFalse(result["reservations"])
        with self.assertRaises(ValueError):
            self.event("4","READY",workspace_revision="other",files=["a"],reconciliation_ref="demo")
        result=self.event("4","READY",workspace_revision="r",files=["a"],reconciliation_ref="demo")
        self.assertIn("T01",result["available"])
        self.assertEqual(self.digest,plan.gate(self.p,self.src,"verify")["checksum"])

    def test_atomic_claim(self):
        self.seal()
        def reserve(actor):
            try:
                self.event(actor,"ASSIGNED",actor=actor,profile="backend",readiness_ref="ok")
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(reserve,["a","b"])),1)

    def test_retry(self):
        self.seal()
        self.assertEqual(self.claim(),self.claim())
        with self.assertRaises(ValueError):
            self.event("1","IN_PROGRESS")

    def test_completion(self):
        self.seal()
        self.claim()
        self.event("2","IN_PROGRESS")
        with self.assertRaises(ValueError):
            self.event("3","COMPLETED")
        self.event("3","IMPLEMENTED")
        self.event("4","VERIFYING")
        with self.assertRaises(ValueError):
            self.event("5","REVIEWING",scope_check_ref="diff",evidence={"V01":{"result":"SKIPPED"}})
        self.event("5","REVIEWING",scope_check_ref="diff",evidence={"V01":{"result":"PASSED","ref":"test"}})
        with self.assertRaises(ValueError):
            self.event("6","COMPLETED",review_ref="r")
        result=self.event("6","COMPLETED",actor="reviewer",review_ref="r")
        self.assertEqual(result["status"]["T01"],"COMPLETED")
        self.assertNotIn("T03",result["available"])


if __name__=="__main__":
    unittest.main()

