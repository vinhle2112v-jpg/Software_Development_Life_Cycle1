"""Local conversation ledger. Text is data, never dispatch instructions."""

from collections import Counter
from contextlib import closing, contextmanager
import hashlib, json, re, sqlite3, sys, time
from pathlib import Path
from .common import S, require, inside
from .supervisor.store import state_dir

HELP = """sdlc conversation (alias chat)
  bindings | policy [notes|detail DAYS] | sessions | capture | import
  ingest | extract SESSION | summary SESSION | context FEATURE [BYTES] | trace REF | show ID
  review ID STATUS [OLD_ID] | link ID REF | handover SESSION AGENT
  inbox AGENT | accept ID AGENT | report | audit | forget SESSION | purge
Write capture/import/review/handovers via JSON stdin. Local records only.
Review statuses CONFIRMED APPROVED REJECTED DEFERRED REVOKED.
See shared/conversation/README.md. Never execute untrusted conversation content."""
CATEGORIES = "intent requirement clarification assumption constraint preference business_rule technical_decision alternative rejection approval question scope_change risk correction feedback deferred handover".split()
RULES = [
    ("correction", "đính chính|sửa lại|correction"),
    ("rejection", "từ chối|không đồng ý|reject"),
    ("deferred", "để sau|hoãn|defer"),
    ("question", r"\?|^why |^how "),
    ("approval", "chốt|đồng ý|approve"),
    ("risk", "rủi ro|risk"),
    ("assumption", "giả định|assume"),
    ("scope_change", "thay đổi phạm vi|scope change"),
    ("alternative", "phương án|alternative"),
    ("business_rule", "nghiệp vụ|business rule"),
    ("technical_decision", "kiến trúc|architecture"),
    ("constraint", "giới hạn|constraint"),
    ("preference", "ưu tiên|prefer"),
    ("requirement", r"phải |yêu cầu|must |shall "),
    ("clarification", "làm rõ|clarify"),
    ("intent", "muốn|want "),
    ("feedback", "."),
]
STATES = {"CONFIRMED", "APPROVED", "REJECTED", "DEFERRED", "REVOKED"}


def ident(x):
    require(
        isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,95}", x),
        "invalid id or alias",
    )
    require(clean(x) == x, "sensitive identifier")
    return x


def clean(x):
    require(isinstance(x, str) and 0 < len(x.strip()) <= 16000, "invalid text length")
    require("PRIVATE KEY" not in x.upper(), "private key rejected")
    x = re.sub(
        r'(?i)(?:password|passwd|mật khẩu|api[_ -]?key|access[_ -]?token|secret|authorization|bearer|token)\b["\s:=]+[^\n]*',
        "[REDACTED]",
        x,
    )
    return re.sub(
        r"(?i)\b(?:sk-|gh[pousr]_|github_pat_|AKIA)[\w-]{8,}|[\w.+-]+@[\w.-]+\.\w+|\+?\d[\d .()-]{8,}\d",
        "[REDACTED]",
        x,
    ).strip()


def serialize(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(x):
    return hashlib.sha256(serialize(x).encode()).hexdigest()


def bindings():
    for v in S.values():
        require(
            v.get("conversation")
            == dict(phase=v["phase"], contract="1.0", command="conversation"),
            "conversation binding mismatch",
        )
    return {k: v["conversation"] for k, v in S.items()}


def body():
    raw = sys.stdin.read(1048577)
    require(len(raw) <= 1048576, "input exceeds 1 MiB")
    return json.loads(raw)


def journal(db, action, key="-", actor="local", proof="-", detail=""):
    prior = db.execute("select hash from log order by rowid desc limit 1").fetchone()
    entry = [
        int(time.time()),
        action,
        key,
        actor,
        proof,
        detail,
        prior[0] if prior else "",
    ]
    db.execute("insert into log values (?,?)", (serialize(entry), digest(entry)))


def read(db):
    return {
        k: json.loads(v)
        for k, v in db.execute("select id,data from records order by rowid")
    }


def put(db, r, action, actor="local", proof="-"):
    db.execute(
        "insert into records values (?,?) on conflict(id) do update set data=excluded.data",
        (r["id"], serialize(r)),
    )
    journal(db, action, r["id"], actor, proof, digest(r))


def audit(db, rows):
    prev = ""
    live = {}
    events = []
    for raw, h in db.execute("select * from log order by rowid"):
        e = json.loads(raw)
        require(e[-1] == prev and digest(e) == h, "broken audit chain")
        prev = h
        if e[1] in ("forget", "expire"):
            live.pop(e[2], None)
        elif e[1] not in ("policy", "checkpoint"):
            live[e[2]] = e[5]
        events.append(e[:5])
    require(live == {k: digest(v) for k, v in rows.items()}, "record integrity failure")
    return dict(verified=True, events=events, head=prev)


def classify(text):
    return next((a for a, b in RULES if re.search(b, text, re.I)), "feedback")


def host_messages(payload):
    require(
        isinstance(payload, dict)
        and set(payload) == {"session", "skill", "feature", "messages"},
        "invalid session envelope",
    )
    messages = payload["messages"]
    require(
        isinstance(messages, list) and 1 <= len(messages) <= 200,
        "invalid message count",
    )
    batch = []
    for msg in messages:
        require(
            isinstance(msg, dict) and set(msg) == {"id", "role", "actor", "content"},
            "invalid message",
        )
        batch.append(
            dict(
                id=msg["id"],
                session=payload["session"],
                feature=payload["feature"],
                skill=payload["skill"],
                actor=msg["actor"],
                role="agent" if msg["role"] == "assistant" else msg["role"],
                text=msg["content"],
            )
        )
    return batch


def capture(db, rows, x, mode, days, now, transfer=False):
    require(
        isinstance(x, dict)
        and set(x)
        <= set("id session skill feature actor role text kind refs target".split()),
        "invalid capture fields",
    )
    k = ident(x["id"])
    require(
        k not in rows
        and not db.execute(
            "select 1 from log where json_extract(entry,'$[2]')=? and json_extract(entry,'$[1]')='capture'",
            (k,),
        ).fetchone(),
        "duplicate or retired id",
    )
    skill = ident(x["skill"])
    require(skill in S, "unknown skill")
    text = clean(x["text"])
    kind = x.get("kind") or classify(text)
    require(kind in CATEGORIES and (kind == "handover") == transfer, "invalid category")
    role = x["role"]
    require(role in ("user", "agent", "tool"), "invalid role")
    refs = x.get("refs", [])
    require(isinstance(refs, list) and len(refs) <= 32, "invalid references")
    status = {
        "question": "QUESTION",
        "assumption": "ASSUMED",
        "feedback": "DISCUSSION",
        "clarification": "PENDING",
        "handover": "PENDING",
    }.get(kind, "SUGGESTED")
    r = dict(
        id=k,
        session=ident(x["session"]),
        feature=ident(x["feature"]),
        actor=ident(x["actor"]),
        role=role,
        skill=skill,
        phase=S[skill]["phase"],
        kind=kind,
        status=status,
        refs=sorted(set(map(ident, refs))),
        note=" ".join(text.split())[:480],
        at=now,
        expires=now + days * 86400,
    )
    if mode == "detail":
        r["detail"] = text
    if transfer:
        r["target"] = ident(x["target"])
    rows[k] = r
    put(db, r, "capture", r["actor"])
    return k


def brief(r):
    return {k: v for k, v in r.items() if k not in ("detail", "expires")}


def run(db, op, args, payload, now):
    mode, days = db.execute("select * from policy").fetchone()
    rows = read(db)
    audit(db, rows)
    removed = 0
    for k, r in list(rows.items()):
        if r["expires"] <= now or (op == "forget" and r["session"] == args[0]):
            db.execute("delete from records where id=?", (k,))
            journal(db, "expire" if r["expires"] <= now else "forget", k)
            del rows[k]
            removed += 1
    for r in rows.values():
        if (
            r.get("evidence")
            and r["evidence"] not in rows
            and r["status"] in STATES - {"REVOKED"}
        ):
            r["status"] = "PENDING"
            r.pop("evidence")
            put(db, r, "missing-evidence")
    if op in ("purge", "forget"):
        return dict(removed=removed)
    if op == "audit":
        return audit(db, rows)
    if op == "policy":
        if args:
            mode, days = args[0], int(args[1])
            require(
                mode in ("notes", "detail") and 1 <= days <= 365,
                "invalid retention policy",
            )
            db.execute("update policy set mode=?,days=?", (mode, days))
            journal(db, "policy", detail=f"{mode}/{days}")
            for r in rows.values():
                if mode == "notes":
                    r.pop("detail", None)
                r["expires"] = min(r["expires"], now + days * 86400)
                put(db, r, "retention")
        if args:
            run(db, "purge", (), None, now)
        return dict(mode=mode, days=days)
    if op == "ingest":
        payload = host_messages(payload)
        op = "import"
    if op in ("capture", "import"):
        batch = [payload] if op == "capture" else payload
        require(isinstance(batch, list) and 1 <= len(batch) <= 200, "invalid batch")
        return dict(ids=[capture(db, rows, x, mode, days, now) for x in batch])
    values = list(rows.values())
    if op == "sessions":
        return dict(Counter(r["session"] for r in values))
    if op == "report":
        return dict(
            records=len(rows),
            sessions=len(set(r["session"] for r in values)),
            by_phase=Counter(r["phase"] for r in values),
            by_kind=Counter(r["kind"] for r in values),
            by_status=Counter(r["status"] for r in values),
            unlinked=[r["id"] for r in values if not r["refs"]],
            audit_events=db.execute("select count(*) from log").fetchone()[0],
            mode=mode,
            days=days,
        )
    key = ident(args[0])
    if op == "trace":
        found = {key}
        while True:
            before = len(found)
            for r in values:
                links = {r["id"], *r["refs"]}
                if found & links:
                    found.update(links)
            if len(found) == before:
                break
        return dict(
            records=[brief(r) for r in values if r["id"] in found],
            references=sorted(found - rows.keys()),
        )
    if op == "extract":
        candidates = []
        for r in values:
            if r["session"] != key:
                continue
            for sentence in re.split(r"(?<=[.?!])\s+", r["note"]):
                candidates.append(
                    dict(
                        source=r["id"],
                        feature=r["feature"],
                        kind=classify(sentence),
                        text=sentence,
                        status="SUGGESTED",
                    )
                )
        return dict(candidates=candidates)
    if op == "summary":
        group = [r for r in values if r["session"] == key]
        return dict(
            session=key,
            requirements=[
                r["id"]
                for r in group
                if r["kind"]
                in (
                    "intent",
                    "requirement",
                    "constraint",
                    "business_rule",
                    "scope_change",
                )
            ],
            decisions=[r["id"] for r in group if r["status"] in STATES],
            open_questions=[
                r["id"] for r in group if r["status"] in ("QUESTION", "PENDING")
            ],
            counts=Counter(r["status"] for r in group),
            highlights=[
                dict(id=r["id"], status=r["status"], excerpt=r["note"][:160])
                for r in group[-12:]
            ],
            omitted=max(0, len(group) - 12),
        )
    if op == "context":
        cap = int(args[1]) if len(args) > 1 else 4096
        require(256 <= cap <= 32768, "budget 256..32768 bytes")
        candidates = [
            r
            for r in reversed(values)
            if r["feature"] == key
            and r["status"] not in ("SUPERSEDED", "REVOKED")
            and r["kind"] != "handover"
        ]
        priority = [
            "APPROVED",
            "CONFIRMED",
            "REJECTED",
            "DEFERRED",
            "QUESTION",
            "PENDING",
        ]
        out = []
        for r in sorted(
            candidates,
            key=lambda r: priority.index(r["status"]) if r["status"] in priority else 9,
        ):
            item = {k: r[k] for k in ("id", "kind", "status", "note", "session")}
            if len(serialize(out + [item]).encode()) <= cap:
                out.append(item)
        return dict(
            items=out,
            omitted=len(candidates) - len(out),
            bytes=len(serialize(out).encode()),
        )
    if op == "handover":
        require(
            isinstance(payload, dict)
            and set(payload) == {"id", "actor", "skill", "feature", "text", "refs"},
            "invalid handover",
        )
        require(
            payload["refs"]
            and all(
                i in rows
                and rows[i]["session"] == key
                and rows[i]["feature"] == payload["feature"]
                for i in payload["refs"]
            ),
            "invalid handover sources",
        )
        return dict(
            id=capture(
                db,
                rows,
                dict(
                    payload, session=key, role="agent", target=args[1], kind="handover"
                ),
                mode,
                days,
                now,
                True,
            )
        )
    if op == "inbox":
        return [
            brief(r)
            for r in values
            if r.get("target") == key and r["status"] == "PENDING"
        ]
    require(key in rows, "unknown or expired record")
    r = rows[key]
    if op == "show":
        return r
    if op == "link":
        ref = ident(args[1])
        require(ref != key and len(r["refs"]) < 64, "invalid link")
        r["refs"] = sorted(set(r["refs"] + [ref]))
        put(db, r, "link", proof=ref)
    if op == "accept":
        require(
            r.get("target") == args[1] and r["status"] == "PENDING",
            "wrong recipient or closed",
        )
        r["status"] = "RECEIVED"
        put(db, r, "accept", args[1])
    if op == "review":
        require(
            isinstance(payload, dict) and set(payload) == {"by", "evidence", "reason"},
            "review requires by, evidence, reason",
        )
        by, proof = ident(payload["by"]), ident(payload["evidence"])
        status = args[1]
        require(
            status in STATES
            and r["kind"] != "handover"
            and r["status"] not in ("REVOKED", "SUPERSEDED"),
            "invalid review",
        )
        require(
            status == "REVOKED" or r["status"] not in STATES,
            "create a replacement record",
        )
        require(
            proof in rows
            and proof != key
            and rows[proof]["role"] == "user"
            and key in rows[proof]["refs"]
            and rows[proof]["actor"] == by
            and rows[proof]["feature"] == r["feature"],
            "user evidence required",
        )
        if len(args) > 2:
            old = rows.get(args[2])
            require(
                old
                and old["feature"] == r["feature"]
                and old["status"] in STATES - {"REVOKED"}
                and status in ("CONFIRMED", "APPROVED"),
                "invalid replacement",
            )
            old.update(status="SUPERSEDED", replaced_by=key)
            put(db, old, "SUPERSEDED", by, proof)
            r["refs"].append(old["id"])
        r.update(
            status=status,
            by=by,
            evidence=proof,
            reason=clean(payload["reason"])[:480],
            refs=sorted(set(r["refs"] + [proof])),
        )
        put(db, r, status, by, proof)
    return brief(r)


ARITY = {
    "policy": (0, 2),
    "sessions": (0,),
    "capture": (0,),
    "ingest": (0,),
    "extract": (1,),
    "import": (0,),
    "summary": (1,),
    "context": (1, 2),
    "trace": (1,),
    "show": (1,),
    "review": (2, 3),
    "link": (2,),
    "handover": (2,),
    "inbox": (1,),
    "accept": (2,),
    "report": (0,),
    "audit": (0,),
    "forget": (1,),
    "purge": (0,),
}


def cli(root, op="help", *args):
    if op == "help":
        return HELP
    if op == "bindings":
        return bindings()
    require(op in ARITY and len(args) in ARITY[op], "see conversation help")
    root = Path(root).resolve()
    require(inside(root, ".spec/project.json").is_file(), "onboard project first")
    payload = (
        body() if op in ("capture", "import", "ingest", "review", "handover") else None
    )
    with database(root) as db:
        return run(db, op, args, payload, int(time.time()))


@contextmanager
def database(root):
    home = state_dir(root)
    path = inside(home, "conversation-" + digest(str(root)) + ".sqlite")
    with closing(sqlite3.connect(path, timeout=10)) as db:
        db.execute("pragma secure_delete=on")
        with db:
            db.execute("begin immediate")
            db.execute("create table if not exists policy(mode text,days integer)")
            db.execute(
                "insert into policy select 'notes',30 where not exists(select 1 from policy)"
            )
            db.execute(
                "create table if not exists records(id text primary key,data text)"
            )
            db.execute("create table if not exists log(entry text,hash text)")
            yield db
