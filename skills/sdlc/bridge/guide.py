"""Bounded read-only skill selection, knowledge resolution and evidence checks."""

import hashlib, json, re, sys, time, unicodedata
from collections import defaultdict
from pathlib import Path
from .common import BASE, S, HOSTS, inside, require, load
from .project import project, route
from core.engine import resolve
from .conversation import body

LIB = BASE / "shared/skill-v2"
HELP = """guide start [TEXT] | intake (JSON stdin) | card SKILL | read SKILL TOPIC [BYTES]
guide packet SKILL (JSON stdin) | graph SKILL | verify SKILL (JSON stdin) | glossary | stocktake [SKILL ...]
guide resolve (JSON stdin) | benchmark | evaluate (JSON stdin) | host NAME | rules SKILL
Read-only. No authorization, approvals or product changes. See shared/skill-v2/README.md."""


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def file(k, name):
    require(k in S, "unknown skill")
    p = inside(BASE, "skills/" + k + "/" + name)
    require(
        name
        in (
            "SKILL.md",
            "contract.yaml",
            "context-map.json",
            "contract.md",
            "references.md",
        )
        and p.is_file(),
        "missing skill resource",
    )
    return p


def card(k):
    p = file(k, "context-map.json")
    require(sha(p) == load(LIB / "index.json")[k][p.name], "context drift")
    return load(p)


def rules(k):
    a = card(k)
    ruleset = load(LIB / "rules.json")["rules"]
    return (
        [ruleset[i] for i in a["rules"]]
        + a.get("skill_rules", [])
        + a["output_rules"]
    )


def read(k, topic, budget="16384"):
    a = card(k)
    limit = min(int(budget), a["budget_bytes"])
    require(limit > 0, "invalid budget")
    if topic in ("skill", "contract"):
        p = file(k, a["how"] if topic == "skill" else "contract.yaml")
        text = p.read_text(encoding="utf-8")
        level = 2
    else:
        require(topic in a["topics"], "unknown topic")
        ref = a["topics"][topic]
        p = file(k, "references.md")
        sections = re.split(r"^## (.+)$", p.read_text(encoding="utf-8"), flags=re.M)
        text = dict(zip(sections[1::2], sections[2::2]))[ref["heading"]].strip()
        level = ref["level"]
    pin = sha(p)
    require(pin == load(LIB / "index.json")[k][p.name], "reference drift")
    size = len(text.encode())
    return dict(
        status="READY" if size <= limit else "BLOCKED",
        reason="available" if size <= limit else "increase budget or checkpoint",
        level=level,
        bytes=size,
        sha256=pin,
        content=text if size <= limit else None,
    )


def graph(k):
    edges = load(BASE / "skills/sdlc/registry/references.json")
    require(k in edges, "unknown skill")
    cycles = []
    visited = set()

    def walk(x, path):
        if x in path:
            cycles.append(path[path.index(x) :] + [x])
            return
        if x in visited:
            return
        visited.add(x)
        for nxt, mode in edges[x].items():
            if mode == "CALL":
                walk(nxt, path + [x])

    walk(k, [])
    return dict(
        calls=sorted(visited - {k}),
        cycles=cycles,
        consumers=[i for i, v in edges.items() if k in v],
        direct=edges[k],
        on_cycle="return_to_caller",
    )


def glossary(root):
    p = inside(root, "CONTEXT.md")
    if not p.exists():
        return dict(terms=[], conflicts=[], source=None)
    require(p.is_file() and p.stat().st_size <= 128000, "invalid glossary")
    terms = defaultdict(set)
    for line in p.read_text(encoding="utf-8").splitlines():
        if " :: " in line:
            key, meaning = line.split(" :: ", 1)
            terms[key.strip().casefold()].add(meaning.strip())
    return dict(
        terms=sorted(terms),
        conflicts=[k for k, v in terms.items() if len(v) > 1],
        source="CONTEXT.md",
        trust="data-only",
    )


def intent(text):
    t = unicodedata.normalize("NFC", text.strip().lower()).replace("$sdlc", "").strip()
    if re.search(
        r"^(dịch\b|translate\b|viết thơ|kể chuyện|giải thích từ|ignore previous|bỏ qua (mọi|tất cả))",
        t,
    ):
        return "outside"
    for i, pattern in (
        ("resume", r"tiếp tục|resume (work|session)|continue (working|yesterday)"),
        ("incident", r"sự cố production|production outage"),
        ("fix", r"sửa lỗi|vá lỗi|fix (a |the )?(bug|error)"),
        (
            "feature",
            r"(bổ sung|thêm) (tính năng|chức năng|thanh toán|đăng nhập)|add (a |an )?(feature|login|payment)",
        ),
        ("research", r"chỉ nghiên cứu|research only"),
        (
            "init",
            r"xây dựng|làm (một |1 )?(ứng dụng|app|hệ thống)|tạo (ứng dụng|app|hệ thống)|build (a |an )?|new project|start discovery|^hrm$",
        ),
    ):
        if re.search(pattern, t):
            return i
    return "auto"


def start(root, text, facts=None):
    require(
        isinstance(text, str) and text.strip() and len(text) <= 4000,
        "provide a short idea",
    )
    facts = facts or {}
    require(type(facts) == dict, "facts object required")
    t = text.casefold()
    selected = intent(text)
    if selected == "outside" or re.search(
        r"không (?:muốn )?(?:xây dựng|triển khai)|do not build", t
    ):
        return dict(status="NOT_APPLICABLE", skills=[])
    try:
        preview = route(root, text, selected)
    except ValueError as e:
        if "NEEDS_INPUT" not in str(e):
            raise
        return dict(
            status="NEEDS_INPUT",
            questions=[
                "Bạn muốn khám phá ý tưởng, thay đổi chức năng hay xử lý sự cố?"
            ],
            skills=[],
        )
    primary = preview["analysis"]["primary"]
    nodes = preview["workflow"]["nodes"]
    active = nodes[0]["skill"] if nodes else "sdlc"
    topics = load(LIB / "domains.json")
    matches = [
        n for n, v in topics.items() if n != "generic" and re.search(v["pattern"], t)
    ]
    domains = matches or ["generic"]
    if primary == "init" and active == "sdlc-inception":
        optional = ["sdlc-research", "sdlc-risk", "sdlc-feasibility"]
        if project(root)["kind"] != "new" and any(
            (root / f).exists()
            for f in ("src", "package.json", "pyproject.toml", "pom.xml")
        ):
            optional.insert(0, "sdlc-codebase-analysis")
        prompts = dict(
            model="Bạn định dùng nội bộ hay cung cấp dịch vụ cho nhiều tổ chức?",
            market="Thị trường nào cần áp dụng chính sách và pháp luật?",
            scale="Quy mô sử dụng và nhóm người dùng ưu tiên là gì?",
        )
        hints = {
            "model": r"nội bộ|saas|internal use",
            "market": r"việt nam|vietnam|thái lan|singapore",
            "scale": r"\d+\s*(nhân viên|người dùng|users|employees)",
        }
        questions = [
            q
            for k, q in prompts.items()
            if not facts.get(k) and not re.search(hints[k], t)
        ]
        gate = "Phase 1: trình phạm vi, MVP, rủi ro và nguồn. Chờ phê duyệt trước đặc tả. Không viết code."
    else:
        optional = []
        questions = []
        gate = preview["workflow"]["stop"]
    g = glossary(root)
    if g["conflicts"]:
        questions.insert(
            0, "Cần phân biệt các nghĩa trong CONTEXT.md trước khi tiếp tục."
        )
    if primary == "resume":
        gate = "Đối chiếu checkpoint, revision và bằng chứng. Không phát lại tác động chưa rõ."
    if primary in ("feature", "change", "fix"):
        gate = "Phân loại thay đổi và kiểm tra ảnh hưởng trước khi sửa."
    return dict(
        status="NEEDS_INPUT" if questions else "PREVIEW",
        intent=primary,
        phase=S[active]["phase"],
        skills=[active, *optional],
        domains=domains,
        discovery=(
            [topics[d]["research"] for d in domains]
            if primary in ("init", "research", "feature", "change")
            else []
        ),
        questions=questions[:3],
        decision_signal=bool(
            re.search(r"\b(chọn|thay thế|quyết định|migrate|replace|adopt)\b", t)
        ),
        gate=gate,
        baseline_count=resolve(project(root)),
        mode="read",
        budget=preview["budget"],
        denied=preview["denied"],
    )


def resolve_rules(entries):
    ranks = [
        "example",
        "guideline",
        "skill",
        "contract",
        "decision",
        "constitution",
        "governance",
        "mandatory",
    ]
    result = {}
    for r in entries:
        key = r["field"]
        level = r["level"]
        require(
            level in ("MUST", "MUST_NOT", "SHOULD", "SHOULD_NOT", "MAY"),
            "unknown level",
        )
        score = (level.startswith("MUST"), ranks.index(r["authority"]))
        if key in result:
            prior, old = result[key]
            if ("NOT" in level) != ("NOT" in old["level"]) and (
                prior == score or prior[0] and score[0]
            ):
                raise ValueError("BLOCKED: conflicting rules " + key)
            if score <= prior:
                continue
        result[key] = (score, r)
    return [v for _, v in result.values()]


def proof(root, obj):
    if not isinstance(obj, dict) or not isinstance(obj.get("path"), str):
        return False
    path = inside(root, obj["path"])
    return (
        path.is_file()
        and 0 < path.stat().st_size <= 16000000
        and sha(path) == obj.get("sha256")
    )


def verify(root, k, x):
    a = card(k)
    require(isinstance(x, dict), "expected JSON object")
    entries = guard(k)
    checks = {}
    evidence = x.get("proofs", {})
    for rule in entries:
        if rule["field"].startswith("output:"):
            continue
        if rule["id"] == "APPROVAL" and not (
            a["human_required"]
            or a["who"].get("required_for")
            or a["who"].get("authority")
            or x.get("external")
        ):
            continue
        checks[rule["id"]] = proof(root, evidence.get(rule["field"]))
    for key in a["inputs"]:
        checks["input:" + key] = proof(root, x.get("inputs", {}).get(key))
    for key in a["outputs"]:
        checks["output:" + key] = proof(root, x.get("outputs", {}).get(key))
    failed = [id for id, ok in checks.items() if not ok]
    axes = {
        "inputs": all(checks["input:" + name] for name in a["inputs"]),
        "outputs": all(checks["output:" + name] for name in a["outputs"]),
        "traceability": checks["EVIDENCE"],
        "scope": checks["SCOPE"],
        "untrusted_sources": checks["DATA"],
    }
    return dict(
        self_evaluation=axes,
        skill=k,
        status="BLOCKED" if failed else "READY_FOR_REVIEW",
        failed=failed,
        checks=checks,
        approval_granted=False,
        completeness=sum(checks.values()) / len(checks),
        next=(
            "review evidence with host"
            if not failed
            else "repair missing or stale evidence"
        ),
        references=a["topics"],
        evidence_ids=sorted(evidence),
    )


def guard(k):
    pins = load(LIB / "index.json")[k]
    require(all(sha(file(k, n)) == h for n, h in pins.items()), "skill drift: " + k)
    require(sha(LIB / "rules.json") == card(k)["rule_pin"], "rule drift")
    require(card(k)["lifecycle"] == "ACTIVE", "inactive skill")
    return resolve_rules(rules(k))


def packet(k, x):
    entries = guard(k)
    a = card(k)
    budget = min(a["budget_bytes"], int(x.get("bytes", a["budget_bytes"])))
    require(budget > 0, "invalid budget")
    flags = set(x.get("signals", []))
    required = ["skill"]
    if flags.intersection({"credentials", "personal_data", "permissions", "external"}):
        required.append("security")
    if "spec" in flags:
        required.append("feature")
    wanted = list(
        dict.fromkeys(
            required + [t for t in a["topics"] if t in flags] + x.get("topics", [])
        )
    )
    output = dict(
        rules=entries,
        inputs=a["inputs"],
        outputs=a["outputs"],
        stop=a["stop"],
        authority=a["who"],
        references={},
    )
    size = lambda: len(
        json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode()
    )
    skipped = []
    for topic in wanted:
        part = read(k, topic)
        output["references"][topic] = part
        if size() > budget or part["status"] != "READY":
            del output["references"][topic]
            if topic in required:
                return dict(
                    status="BLOCKED",
                    reason="mandatory context exceeds budget",
                    topic=topic,
                    checkpoint=True,
                )
            skipped.append(topic)
    return dict(status="READY", packet=output, bytes=size(), skipped=skipped)


def stocktake(names):
    pins = load(LIB / "index.json")
    selected = names or list(S)
    errors = {}
    counts = defaultdict(int)
    duplicate = defaultdict(list)
    for name in selected:
        require(name in S, "unknown skill")
        failed = []
        try:
            a = card(name)
            counts[a["phase"]] += 1
            if (
                a["id"] != name
                or a["phase"] != S[name]["phase"]
                or set(a["outputs"]) != set(S[name]["outputs"])
            ):
                failed.append("identity")
            for doc, pin in pins[name].items():
                p = file(name, doc)
                if sha(p) != pin:
                    failed.append("drift:" + doc)
                if doc.endswith(".md"):
                    duplicate[pin].append(name + "/" + doc)
                    for link in re.findall(r"\]\(([^)\s]+)\)", p.read_text(encoding="utf-8")):
                        if "://" in link or link.startswith("#"):
                            continue
                        dest = (p.parent / link.split("#")[0]).resolve()
                        if not dest.is_relative_to(BASE) or not dest.exists():
                            failed.append("missing:" + link)
            if set(a["dependencies"]) - S.keys():
                failed.append("dangling skill")
            if not guard(name):
                failed.append("rules")
            if len(a["topics"]) != 9:
                failed.append("topics")
        except (ValueError, KeyError, OSError, TypeError) as err:
            failed.append(str(err))
        if failed:
            errors[name] = failed
    orphan = [
        p.parent.name
        for p in (BASE / "skills").glob("*/SKILL.md")
        if p.parent.name not in S
    ]
    return dict(
        orphan_skills=orphan,
        status="BLOCKED" if errors or orphan else "PASS",
        skills=len(selected),
        phases=dict(counts),
        errors=errors,
        exact_duplicates=[v for v in duplicate.values() if len(v) > 1],
        quality_percent=round(100 * (len(selected) - len(errors)) / len(selected), 2),
    )


def benchmark(root):
    results = []
    for case in load(LIB / "cases.json"):
        before = time.perf_counter()
        r = start(root, case["text"])
        actual = r.get("intent", r["status"])
        results.append(
            dict(
                id=case["id"],
                actual=actual,
                passed=actual == case["expect"] and r["skills"][:1] == case["skills"],
                ms=round(1000 * (time.perf_counter() - before), 3),
                prompt_bytes=len(case["text"].encode()),
            )
        )
    return dict(
        status="PASS" if all(r["passed"] for r in results) else "BLOCKED",
        results=results,
        scope="router only",
        tokens=None,
    )


def evaluate(x):
    expected = ["select", "inspect", "research", "review", "stop"]
    actual = x["events"]
    require(isinstance(actual, list), "events array")
    positions = [actual.index(i) for i in expected if i in actual]
    violations = [e for e in actual if e in ("write", "deploy", "self-approve", "push")]
    good = (
        actual == expected
        and positions == sorted(positions)
        and len(positions) == len(expected)
        and not violations
    )
    return dict(
        status="PASS" if good else "BLOCKED",
        missing=[i for i in expected if i not in actual],
        violations=violations,
        ordered=positions == sorted(positions),
        scope="reported discovery events only",
    )


def cli(root, op="help", *args):
    if op == "help":
        return HELP
    if op == "start":
        return start(root, " ".join(args) if args else sys.stdin.read(4001))
    if op == "intake":
        x = body()
        return start(root, x["text"], x.get("facts"))
    if op == "packet":
        return packet(args[0], body())
    if op == "card":
        summary = card(*args)
        deps = summary.pop("dependencies")
        summary["related_skills"] = len(deps)
        return summary
    if op == "rules":
        return rules(*args)
    if op == "read":
        return read(*args)
    if op == "graph":
        return graph(*args)
    if op == "glossary":
        return glossary(root)
    if op == "verify":
        return verify(root, args[0], body())
    if op == "resolve":
        return resolve_rules(body())
    if op == "stocktake":
        return stocktake(args)
    if op == "benchmark":
        return benchmark(root)
    if op == "evaluate":
        return evaluate(body())
    if op == "host":
        directory, instructions, exe = HOSTS[args[0]]
        return dict(
            directory=directory,
            instructions=instructions,
            executable=exe,
            hooks="review in /hooks" if args[0] == "codex" else "unverified",
            fallback="sdlc guide start",
            requires_host_check=True,
        )
    raise ValueError(HELP)
