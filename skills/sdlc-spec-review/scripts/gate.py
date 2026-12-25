"""Check a dossier, bind review to its content, and snapshot confirmed approval."""
import argparse
import sys
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

GROUPS = "sources domain requirements decisions rules scenarios nfr acceptance risks conditions assumptions questions history".split()
FILES = ["dossier.json", "spec.md", "review.json", "approval.json"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, names):
    for key in names.split():
        value = obj.get(key)
        require(isinstance(value, str) and value.strip(), f"{obj.get('id', 'record')} thiếu {key}")


def timestamp(value):
    result = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.tzinfo, "Thiếu múi giờ")
    return result


def digest(data, names):
    hasher = hashlib.sha256()
    for name in names:
        hasher.update(name.encode())
        hasher.update(hashlib.sha256(data[name]).digest())
    return hasher.hexdigest()


def validate(data):
    obj = json.loads(data["dossier.json"])
    spec = data["spec.md"].decode()
    meta = obj["metadata"]
    fields(meta, "scope_id version handoff_ref level")
    fields(obj, "scope")
    require(meta["handoff_state"] == "HANDOFF_READY" and meta["revision"] and
            meta["revision"] == meta["confirmed_revision"], "Bàn giao chưa hợp lệ")
    require(meta["version"] in spec and meta["scope_id"] in spec, "Sai phiên bản hoặc phạm vi")
    require(isinstance(meta["approvers"], list) and meta["approvers"], "Thiếu người có quyền duyệt")
    ids = {}
    for group in GROUPS:
        require(isinstance(obj[group], list), f"Sai kiểu dữ liệu {group}")
        for row in obj[group]:
            fields(row, "id text")
            key = row["id"]
            require(key not in ids, f"Trùng ID {key}")
            ids[key] = row
    require(obj["sources"] and obj["requirements"] and obj["acceptance"], "Thiếu nguồn, yêu cầu hoặc AC")
    for key, row in ids.items():
        require(isinstance(row.get("refs", []), list), f"Sai refs {key}")
        for ref in row.get("refs", []):
            require(ref in ids and ref != key, f"{key} → {ref} không hợp lệ")
        if row.get("supersedes"):
            require(row["supersedes"] in ids and row["supersedes"] != key, f"Sai supersedes {key}")
    for row in obj["sources"]:
        fields(row, "locator")
        require(row["status"] == "verified", f"Nguồn cần kiểm tra {row['id']}")
    for row in obj["decisions"]:
        if row["status"] == "superseded":
            require(any(d.get("supersedes") == row["id"] for d in obj["decisions"]), "Thiếu quyết định thay thế")
            continue
        fields(row, "by at confirmation_ref")
        timestamp(row["at"])
        require(row["status"] == "approved", f"Quyết định chưa duyệt {row['id']}")
    for row in obj["assumptions"] + obj["questions"]:
        if row["status"] in ("resolved", "confirmed"):
            require(row.get("refs"), f"Thiếu căn cứ đóng {row['id']}")
        else:
            require(row["priority"] in ("P2", "P3") and row["status"] == "deferred", f"Còn mở {row['id']}")
            fields(row, "owner due")
    for row in obj["conditions"]:
        if row["status"] == "closed":
            fields(row, "evidence")
        else:
            require(row["status"] == "open" and row["due_phase"] in [3, 4, 5, 6, 7], f"Điều kiện đến hạn {row['id']}")
            fields(row, "owner due pass_if fallback")
    for row in obj["risks"]:
        fields(row, "owner treatment")
        require(row["level"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL"), "Cần đánh giá mức rủi ro")
        require(row.get("blocking") is False, f"Rủi ro chặn {row['id']}")
        if row["level"] in ("HIGH", "CRITICAL"):
            fields(row, "disposition_ref")
    anchors = {row["id"] for row in obj["sources"] + obj["decisions"]
               if row["status"] in ("verified", "approved")}
    trace_groups = ("requirements", "rules", "nfr", "domain", "scenarios", "risks", "conditions")
    trace_nodes = {row["id"] for group in trace_groups for row in obj[group]}
    linked = set(anchors)
    while True:
        new = {key for key, row in ids.items() if key in trace_nodes and linked.intersection(row.get("refs", []))
               and row.get("status") != "superseded"}
        if new <= linked:
            break
        linked.update(new)
    required = set()
    targets = set()
    for group in ["requirements", "rules", "nfr", "scenarios", "domain"]:
        for row in obj[group]:
            key = row["id"]
            require(key in linked, f"Không truy được nguồn {key}")
            if group in ("requirements", "nfr", "rules"):
                require(row["status"] == "confirmed", f"Chưa chốt {key}")
                require(key in spec, f"Spec thiếu {key}")
                targets.add(key)
                if group != "rules":
                    require(row["priority"] in ("must", "should", "could"), f"Sai ưu tiên {key}")
                if group == "rules" or row["priority"] == "must":
                    required.add(key)
            if group == "nfr":
                fields(row, "context metric threshold method")
    covered = set()
    for row in obj["acceptance"]:
        fields(row, "given when then method")
        require(row["id"] in spec and targets.intersection(row["refs"]), f"AC mồ côi {row['id']}")
        covered.update(row["refs"])
    require(required <= covered, f"Thiếu AC cho {sorted(required - covered)}")
    return meta


def run(command, path):
    if command == "verify":
        path = path / "baseline"
    names = FILES[:2] if command == "check" else FILES[:3] if command == "review" else FILES
    data = {name: (path / name).read_bytes() for name in names}
    meta = validate(data)
    content = digest(data, FILES[:2])
    print("digest", content)
    if command == "check":
        return
    review = json.loads(data["review.json"])
    fields(review, "reviewer at")
    checked = timestamp(review["at"])
    require(review["digest"] == content and review["status"] == "PASS", "Cần review lại")
    require(isinstance(review["findings"], list), "Sai findings")
    for finding in review["findings"]:
        if finding["status"] != "closed":
            require(finding["severity"] in ("MINOR", "INFO"), "Còn lỗi lớn")
    reviewed = digest(data, FILES[:3])
    print("review_digest", reviewed)
    if command == "review":
        return
    approval = json.loads(data["approval.json"])
    fields(approval, "by at confirmation_ref")
    require(approval["status"] == "approved" and approval["by"] in meta["approvers"], "Thiếu xác nhận hợp lệ")
    require(timestamp(approval["at"]) >= checked, "Phê duyệt trước review")
    for key in ("scope_id", "revision", "version"):
        require(approval[key] == meta[key], f"Sai {key}")
    require(approval["digest"] == content and approval["review_digest"] == reviewed, "Cần duyệt lại")
    checksum = digest(data, FILES)
    if command == "verify":
        require((path / "checksum").read_text(encoding="utf-8").strip() == checksum, "Baseline đã thay đổi")
        print("VERIFIED", checksum)
        return
    target = path / "baseline"
    if target.exists():
        require((target / "checksum").read_text(encoding="utf-8").strip() == checksum, "Đã có baseline khác. Tạo version mới.")
        run("verify", path)
        return
    tmp = Path(tempfile.mkdtemp(dir=path))
    try:
        for name, raw in data.items():
            (tmp / name).write_bytes(raw)
        (tmp / "checksum").write_text(checksum, encoding="utf-8")
        require(all((path / name).read_bytes() == raw for name, raw in data.items()), "Tệp vừa thay đổi")
        os.rename(tmp, target)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    print("BASELINED", checksum)


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["check", "review", "seal", "verify"])
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        run(args.command, args.directory)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as error:
        parser.exit(1, f"BLOCKED: {error}\n")
