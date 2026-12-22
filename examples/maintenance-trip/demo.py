"""TRIP-01 simulation in an isolated temporary directory."""

import sys, tempfile, json, copy, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/sdlc-maintenance/scripts"))
import maintenance as m

CFG = dict(
    project_id="TRIP-APP",
    scope_id="TRIP-01",
    operators=["maintainer"],
    reviewers=["qa"],
    approvers=["owner"],
    category_approvers={"BUSINESS_RULE_CHANGE": ["owner"]},
    simulation=True,
)
CHANGE = dict(
    contract_version="1.0",
    change_id="CR-001",
    project_id="TRIP-APP",
    scope_id="TRIP-01",
    title="Điều chỉnh quyền sửa khoản chi",
    origin_ref="FB-002",
    current="Chỉ người tạo sửa được",
    desired="Trưởng nhóm sửa số tiền và mô tả, bắt buộc nêu lý do và ghi lịch sử",
    reason="Điều chỉnh sai sót trong nhóm",
    owner="product",
    include=["Phân quyền", "Lịch sử chỉnh sửa"],
    exclude=["Xóa khoản chi", "Sửa khoản đã khóa hoặc nhóm đã đóng"],
    criteria=["AC-04", "AC-07"],
    seeds=["BRL-01"],
    category="BUSINESS_RULE_CHANGE",
    maintenance_type="PERFECTIVE",
    level="L3",
    baseline_before=dict(
        scope="1",
        specification="1.0.0",
        design="1.0.0",
        plan="1.0.0",
        implementation="1.0.0",
        release="1.2.1",
    ),
    release_required=True,
    additional_phases=[],
)
PLAN = dict(
    contract_version="1.0",
    maintenance_id="MNT-001",
    project_id="TRIP-APP",
    owner="ops",
    target_version="1.3.0",
    strategy="BATCH",
    change_refs=[dict(change_id="CR-001", cycle=1)],
    task_refs=["T04", "T05"],
    environments=["staging", "production"],
    recovery_ref="REC-01",
    window_start="2026-02-01T00:00:00Z",
    window_end="2026-02-28T00:00:00Z",
    budget=dict(effort_minutes=120, token_limit=20000),
)


class Trip:
    def __init__(self, root, config=None):
        self.f = Path(root)
        m.write(self.f / "project.json", config or CFG)
        self.cli = m.Maintenance(self.f)
        self.i = 0
        self.cycle = 1
        self.c = copy.deepcopy(CHANGE)

    def query(self, cmd="check"):
        return self.cli.run(cmd, "CR-001")

    def send(self, op, **kw):
        self.i += 1
        x = dict(
            id="M" + str(self.i),
            op=op,
            actor={
                "approve": "owner",
                "reopen": "owner",
                "close": "owner",
                "evaluate": "qa",
            }.get(op, "maintainer"),
        )
        if op not in m.RECORDS and op not in ["import-release", "plan"]:
            x.update(change_id="CR-001", cycle=self.cycle)
        if op in ["evaluate", "phase"]:
            x["report"] = "reports/" + x["id"] + ".json"
            m.write(self.f / x["report"], dict(demo=True, step=op, details=kw))
        x.update(kw)
        return self.cli.run("event", x)

    def setup(self):
        self.send(
            "feedback",
            record=dict(
                id="FB-002",
                source="demo",
                version="1.2.1",
                summary="Trưởng nhóm muốn điều chỉnh chi phí",
                expected="Sửa có lưu vết",
                actual="Bị từ chối",
            ),
        )
        self.send(
            "issues",
            record=dict(
                id="ISSUE-01",
                source_ref="FB-002",
                classification="FEATURE_REQUEST",
                severity="LOW",
                priority="P1",
                confidence="high",
                destination="CR-001",
            ),
        )
        for i, (src, dst) in enumerate(
            [
                ("BRL-01", "AC-02"),
                ("AC-02", "SEC-D-01"),
                ("SEC-D-01", "T01"),
                ("T01", "EV-01"),
                ("EV-01", "REL-OLD"),
            ]
        ):
            self.send(
                "links",
                record=dict(
                    id="LINK-" + str(i),
                    source=src,
                    target=dst,
                    relation="HARD",
                    reason="Demo trace",
                ),
            )
        self.send("create", contract=self.c)

    def analyze(self):
        self.send("triage", issue_id="ISSUE-01")
        self.send(
            "analyze",
            assessment_ref="four-states",
            coverage_ref="reviewed-graph",
            rationale="Quyền và lịch sử thay đổi",
            route=self.query("route"),
        )

    def approve(self, decision="APPROVED"):
        return self.send(
            "approve",
            digest=self.query()["digest"],
            receipt="DEMO",
            reason="Decision",
            decision=decision,
        )

    def start(self, plan=None):
        self.send("plan", contract=plan or PLAN)
        self.send("start", authority_ref="DEMO", maintenance_id="MNT-001")

    def phase(self, n, **kw):
        args = dict(
            phase=n,
            receipt="DEMO-" + str(n),
            revision="1.3.0" if n == 6 else "1.1.0",
            usage=dict(tokens=100, minutes=10),
        )
        args.update(kw)
        return self.send("phase", **args)

    def complete(self):
        self.setup()
        self.analyze()
        self.approve()
        self.start()
        for n in self.query("route")["phases"]:
            self.phase(n)

    def evaluate(self, outcome="EFFECTIVE", verdict="PASS", **kw):
        args = dict(
            outcome=outcome,
            results={
                "AC-04": dict(
                    before="Từ chối",
                    after="Cho phép đúng trường",
                    verdict="PASS",
                    evidence_ref="EV-04",
                ),
                "AC-07": dict(
                    before="Không ghi",
                    after="Đối chiếu lịch sử",
                    verdict=verdict,
                    evidence_ref="EV-07",
                ),
            },
        )
        args.update(kw)
        return self.send("evaluate", **args)

    def learn(self):
        self.send(
            "knowledge",
            record=dict(
                id="KN-002",
                topic="Quyền sửa",
                summary="Điều kiện của trưởng nhóm theo bản đã duyệt",
                source_ref="CR-001",
                version="1.3.0",
                review_due="2099-01-01T00:00:00Z",
            ),
        )
        self.send("learn", knowledge_id="KN-002")

    def close(self, outcome="SUCCESSFUL", **kw):
        self.send(
            "close",
            digest=self.query()["digest"],
            reason="demo",
            receipt="DEMO",
            outcome=outcome,
            **kw
        )
        return self.query("seal")

    def reopen(self):
        before = self.query("changes")["after"]
        self.c["baseline_before"] = before
        self.c["current"] = self.c["desired"]
        self.c["desired"] = "Xác minh lại lịch sử khi chuyển trưởng nhóm"
        row = self.send(
            "reopen",
            contract=self.c,
            previous_checksum=self.query("verify")["checksum"],
            receipt="DEMO",
            reason="Mở lại theo phản hồi mới",
        )
        self.cycle += 1
        return row


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        trip = Trip(folder)
        trip.complete()
        trip.evaluate()
        trip.learn()
        print("SIMULATION", trip.query("delta"))
        print(trip.close())
        print(trip.reopen())
        print("Original closure", trip.cli.run("verify", "CR-001", 1))
