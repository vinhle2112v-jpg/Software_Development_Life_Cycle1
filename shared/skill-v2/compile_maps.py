"""Recompile reviewed skill metadata. Run from source after edits, not during a user request."""

import hashlib, json, re, sys
from pathlib import Path
import yaml

BASE = Path(__file__).resolve().parents[2]
HERE = BASE / "shared/skill-v2"
PHASE = [
    (
        "Điều phối đúng phạm vi",
        "Chưa rõ ý định thì hỏi, không khởi chạy thao tác ghi",
        "Phân loại một yêu cầu ngắn",
        "Tự cấp quyền sửa mã",
        "SCOPE",
    ),
    (
        "Giảm bất định trước khi chốt phạm vi",
        "Đừng coi giả định là yêu cầu đã duyệt",
        "Đối chiếu giả định với nguồn và liệt kê khoảng trống",
        "Sao chép phạm vi sản phẩm khác",
        "SOURCE",
    ),
    (
        "Định nghĩa hành vi có thể kiểm thử",
        "Không chọn công nghệ thay cho yêu cầu nghiệp vụ",
        "Gắn từng yêu cầu với tình huống biên",
        "Bỏ qua trường hợp từ chối",
        "ACCEPTANCE",
    ),
    (
        "Giữ thiết kế nhất quán với yêu cầu",
        "Không đổi baseline để hợp thức hóa thiết kế",
        "So sánh phương án và kiểm tra tương thích",
        "Chọn công nghệ chỉ vì quen thuộc",
        "COMPAT",
    ),
    (
        "Chia việc để có thể kiểm chứng độc lập",
        "Không giao việc thiếu đầu vào hoặc điều kiện hoàn thành",
        "Tách phần phụ thuộc trước khi giao việc",
        "Lập lịch với phụ thuộc vòng",
        "PLAN",
    ),
    (
        "Xác minh thay đổi theo task đã duyệt",
        "Không báo hoàn thành nếu chưa kiểm tra hành vi",
        "Chạy kiểm thử hồi quy theo phạm vi",
        "Dùng số test thay cho bằng chứng đúng đặc tả",
        "TEST",
    ),
    (
        "Kiểm soát tác động phát hành",
        "Không phát hành khi chưa có quyền đúng môi trường",
        "Diễn tập phục hồi trước khi phát hành",
        "Tự chạy lại một deployment chưa rõ kết quả",
        "RELEASE",
    ),
    (
        "Bảo toàn lịch sử và đánh giá ảnh hưởng",
        "Không sửa trực tiếp baseline để bỏ qua truy vết",
        "So sánh trạng thái trước và sau thay đổi",
        "Đóng lỗi khi chưa tái kiểm tra",
        "IMPACT",
    ),
]
TOPICS = [
    "feature",
    "engineering",
    "backend",
    "frontend",
    "database",
    "security",
    "specialty",
    "conversation",
    "advice",
]
WHEN = [
    "Có đặc tả tính năng",
    "Có quyết định kỹ thuật",
    "Xử lý máy chủ",
    "Có giao diện",
    "Có lưu trữ",
    "Có quyền, dữ liệu hoặc rủi ro",
    "Có pack chuyên môn phù hợp",
    "Cần truy vết hoặc bàn giao",
    "Cần chọn công nghệ hoặc lấy lại ngữ cảnh",
]


def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def compile_maps():
    registry = json.loads((BASE / "skills/sdlc/registry/skills.json").read_text(encoding="utf-8"))
    index = {}
    for name, meta in registry.items():
        d = BASE / "skills" / name
        doc = yaml.safe_load((d / "contract.yaml").read_text(encoding="utf-8"))
        assert (
            doc["contract_version"] == "2.0"
            and doc["id"] == name
            and doc["phase"] == meta["phase"]
        )
        phase = doc["phase"]
        why, avoid, example, bad, rule = PHASE[phase]
        # Skill-specific guidance replaces the phase defaults field by field.
        guide = doc.get("guide", {})
        why = guide.get("why", why)
        own = guide.get("outputs", {})
        assert set(own) <= set(doc["outputs"]), (name, "unknown guide output")
        if (d / "contract.yaml").read_text(encoding="utf-8").splitlines().count("knowledge:") != 1:
            raise ValueError(f"{name}: expected a single knowledge mapping")
        refs = d / "references.md"
        parts = re.findall("^## (.+)$", refs.read_text(encoding="utf-8"), re.M)
        assert len(parts) == len(TOPICS), (name, parts)
        topics = {
            k: dict(
                heading=h,
                when=w,
                level=3 if k in ("feature", "security", "conversation") else 4,
            )
            for k, h, w in zip(TOPICS, parts, WHEN)
        }
        deps = {
            k: dict(mode=doc["reference_modes"][k], when=v)
            for k, v in doc["calls"].items()
        }
        inputs = doc["inputs"]["required"]
        outputs = doc["outputs"]
        card = dict(
            human_required=doc.get("requires_human_approval", False),
            reference_version="1.0",
            reference_policy=dict(
                trust="data_only",
                freshness="match_digest_and_check_baseline",
                on_stale="BLOCKED",
                source="references.md",
            ),
            output_rules=[
                dict(
                    id=name + "." + o,
                    field="output:"+o,
                    level="MUST",
                    authority="contract",
                    what="Xác minh " + o,
                    why=own.get(o, {}).get("why", why),
                    how=own.get(o, {}).get("how", meta["feature"]["action"]),
                    verify="output+sha256",
                    failure="BLOCKED",
                )
                for o in outputs
            ],
            rule_pin=hashfile(HERE / "rules.json"),
            contract="2.0",
            id=name,
            phase=phase,
            what=meta["trigger"],
            why=why,
            when=guide.get("when", doc["activation"]),
            when_not=guide.get("when_not", avoid),
            where=meta["role"],
            who=doc["approval"],
            for_whom="Điều phối và bên dùng " + ", ".join(outputs),
            inputs=inputs,
            outputs=outputs,
            how="SKILL.md",
            budget_bytes=16384,
            depth="L0-L5",
            dependencies=deps,
            alternatives=doc.get("reuse_when"),
            what_if=doc["recovery"],
            verify=doc["verification"],
            stop=doc["quality_gates"],
            next="return_to_caller",
            revisit=doc["invalidated_by"],
            pattern=guide.get("pattern", example),
            anti_pattern=guide.get("anti_pattern", bad),
            rules=list(dict.fromkeys(["SCOPE", "DATA", "EVIDENCE", rule, "APPROVAL"])),
            topics=topics,
            lifecycle=doc["knowledge"]["status"],
        )
        for key in ("which", "missing_input", "done"):
            if key in guide:
                card[key] = guide[key]
        if "rules" in guide:
            card["skill_rules"] = [
                dict(r, authority="skill", verify="file+sha256", failure="BLOCKED")
                for r in guide["rules"]
            ]
        save(d / "context-map.json", card)
        names = [
            "SKILL.md",
            "references.md",
            "context-map.json",
            "contract.yaml",
            "contract.md",
        ]
        index[name] = {n: hashfile(d / n) for n in names}
    save(HERE / "index.json", index)


if __name__ == "__main__":
    compile_maps()
