"""SDLC 6 · Phase 5 local transactional coordinator. Never evaluates input commands."""

import sys, argparse, hashlib, os, json, sqlite3, tempfile, shutil, re
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sdlc-planning/scripts"))
import plan
from plan import check, fields, read, write, encode, sha, index, number


def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(root):
    check(root.is_dir() and root != Path("/"), "Dedicated source directory required")
    result = {}
    for base, dirs, files in os.walk(root, onerror=lambda e: (_ for _ in ()).throw(e)):
        b = Path(base)
        if b == root:
            dirs[:] = [x for x in dirs if x not in [".git", ".spec"]]
        for n in dirs + files:
            p = b / n
            check(not p.is_symlink(), "Use a source snapshot without symlinks")
            if n in files and p != root / ".git":
                check(p.is_file(), "Unexpected node")
                result[p.relative_to(root).as_posix()] = (
                    digest(p) + ":" + oct(p.stat().st_mode & 0o777)
                )
    return result


def changed(a, b):
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def checks(t):
    ids = [v["id"] for v in t["verification"]]
    extra = ["scope", "quality", "regression"]
    if (
        t["risk"].lower() in ("high", "critical")
        or any(k.startswith(("SEC", "PRIV")) for k in t["refs"])
        or any(v["method"] == "authorization" for v in t["verification"])
    ):
        extra += ["security"]
    if t["depends_on"] or t["type"] == "integration":
        extra += ["integration"]
    return ids + ["@" + x for x in extra]


def evidence(folder, required, items, revision):
    check(
        set(required) <= set(items),
        "Missing verification " + str(set(required) - set(items)),
    )
    result = {}
    for k, obj in items.items():
        fields(obj, "report method environment actual expected result")
        check(
            obj["result"]
            in [
                "PASSED",
                "FAILED",
                "NOT_RUN",
                "SKIPPED",
                "BLOCKED",
                "INCONCLUSIVE",
                "FLAKY",
            ],
            "Invalid result",
        )
        p = (folder / obj["report"]).resolve()
        check(
            p.is_relative_to((folder / "reports").resolve())
            and p.is_file()
            and p.stat().st_size,
            "Report required inside reports/",
        )
        check(obj["revision"] == revision, "Stale source")
        result[k] = dict(obj, checksum=digest(p))
    return result


def current(folder, items):
    for obj in items.values():
        check(digest(folder / obj["report"]) == obj["checksum"], "Evidence changed")
        check(obj["result"] == "PASSED", "Verification not passed")


edges = {
    "NEW": ["REPORTED"],
    "REPORTED": ["TRIAGED", "DUPLICATE", "NOT_A_DEFECT"],
    "TRIAGED": ["CONFIRMED", "NOT_A_DEFECT", "DUPLICATE"],
    "CONFIRMED": ["IN_PROGRESS", "DEFERRED"],
    "IN_PROGRESS": ["FIXED", "BLOCKED"],
    "BLOCKED": ["IN_PROGRESS"],
    "DEFERRED": ["IN_PROGRESS"],
    "FIXED": ["VERIFIED", "REOPENED"],
    "VERIFIED": ["CLOSED", "REOPENED"],
    "CLOSED": ["REOPENED"],
    "REOPENED": ["IN_PROGRESS", "TRIAGED"],
}


def unresolved(defects):
    return [
        k
        for k, v in defects.items()
        if v["status"] not in ["CLOSED", "DUPLICATE", "NOT_A_DEFECT", "DEFERRED"]
    ]


def trace(src, t, log):
    rows = [r for r in log if r["task"] == t["id"]]
    return dict(
        task=t["id"],
        refs=t["refs"],
        artifacts=t["artifacts"],
        conditions=t["conditions"],
        dependencies=t["depends_on"],
        cases={
            v["id"]: dict(
                case=v["case"], acceptance=src.cases[v["case"]]["acceptance_ids"]
            )
            for v in t["verification"]
        },
        changes={r["id"]: r["files"] for r in rows if "files" in r},
        executions=[r["id"] for r in rows if r["op"] == "start"],
        evidence={
            r["id"]: {k: o["result"] for k, o in r["evidence"].items()}
            for r in rows
            if "evidence" in r
        },
        reviews=[r["id"] for r in rows if r["op"] == "review"],
        defects=sorted({r["input"]["defect"] for r in rows if "defect" in r["input"]}),
    )


class Run:
    def __init__(self, folder):
        self.f = Path(folder).resolve()
        self.config = read(self.f / "inputs.json")
        self.p = (self.f / self.config["plan"]).resolve()
        self.src = plan.Sources(self.p)
        self.dig = plan.gate(self.p, self.src, "verify")["checksum"]
        self.data = read(self.p / "baseline/plan.json")
        self.tasks = index(self.data["tasks"])
        self.db = self.p / "execution/state.sqlite"
        self.db.parent.mkdir(exist_ok=True)
        plan.values(self.config, "approvers", True)
        self.source = (self.f / self.config["source"]).resolve()
        for folder in (self.p, self.f):
            check(
                not folder.is_relative_to(self.source)
                or folder.is_relative_to(self.source / ".spec"),
                "Keep state outside source or in .spec",
            )

    def run(self, cmd, x=None):
        db = sqlite3.connect(self.db, timeout=15)
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, id TEXT UNIQUE, digest TEXT, at TEXT, payload TEXT)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS implementation (seq INTEGER PRIMARY KEY, id TEXT UNIQUE, payload TEXT)"
            )
            events = []
            for d, payload in db.execute(
                "SELECT digest,payload FROM events ORDER BY seq"
            ):
                check(d == self.dig, "Wrong plan")
                events.append(json.loads(payload))
            log = []
            defects = {}
            prev = self.dig
            bound = []
            for (row,) in db.execute("SELECT payload FROM implementation ORDER BY seq"):
                r = json.loads(row)
                check(
                    r["previous"] == prev and r["config"] == sha(self.config),
                    "Ledger or configuration mismatch",
                )
                prev = sha(r)
                log.append(r)
                bound.extend(r["events"])
                if r["op"] == "defect":
                    defects[r["input"]["defect"]] = r["input"]
            check(
                events == bound,
                "Unlinked Phase 4 events. Reconcile with a new plan version",
            )
            state = plan.snapshot(self.data, events)
            if cmd == "evidence":
                rev = sha(manifest(self.source))
                registry = {}
                for row in log:
                    if row["op"] in ["start", "reopen"]:
                        for item in registry.values():
                            if item["task"] == row["task"]:
                                item["state"] = "SUPERSEDED"
                    for vid, report in row.get("evidence", {}).items():
                        p = self.f / report["report"]
                        validity = (
                            "CURRENT"
                            if p.is_file()
                            and digest(p) == report["checksum"]
                            and report["revision"] == rev
                            else "STALE"
                        )
                        registry[row["id"] + "/" + vid] = dict(
                            task=row["task"],
                            execution_id=row["execution_id"],
                            state=validity,
                            report=report,
                        )
                return registry
            if cmd == "history":
                return log
            if cmd == "status":
                return dict(
                    state,
                    plan_checksum=self.dig,
                    head=prev,
                    defects=defects,
                    checks={k: checks(t) for k, t in self.tasks.items()},
                )
            if cmd == "trace":
                rows = [trace(self.src, t, log) for t in self.tasks.values()]
                return [r for r in rows if not x or x in encode(r)]
            if cmd == "executions":
                return self.executions(log)
            if cmd in ["check", "review", "seal", "verify"]:
                return self.finish(cmd, log, state, defects, prev)
            check(cmd == "event", "Unknown operation")
            fields(x, "id task actor op")
            old = index(log).get(x["id"])
            if old:
                check(old["input"] == x, "Conflicting event id")
                return old
            check(not (self.f / "baseline").exists(), "Sealed. Start another version")
            op = x["op"]
            k = x["task"]
            t = self.tasks[k]
            actor = x["actor"]
            check(re.fullmatch("[A-Za-z0-9_.-]+", x["id"]), "Invalid ID")
            r = dict(
                id=x["id"],
                previous=prev,
                config=sha(self.config),
                task=k,
                op=op,
                input=x,
                at=datetime.now(timezone.utc).isoformat(),
                events=[],
            )

            def move(to, **kwargs):
                e = dict(
                    id=r["id"] + ":" + str(len(r["events"])),
                    actor=actor,
                    task=k,
                    to=to,
                    **kwargs
                )
                if not r["events"] and "usage" in x:
                    e["usage"] = x["usage"]
                plan.transition(self.data, events, e)
                events.append(e)
                r["events"].append(e)
                db.execute(
                    "INSERT INTO events(id,digest,at,payload) VALUES(?,?,?,?)",
                    (e["id"], self.dig, r["at"], encode(e)),
                )

            own = [z for z in log if z["task"] == k]
            attempts = [z for z in own if z["op"] == "start"]
            last = attempts[-1] if attempts else None
            if last:
                r["execution_id"] = last["id"]

            def latest(name):
                rows = [
                    z
                    for z in own
                    if z["op"] == name and z.get("execution_id") == last["id"]
                ]
                check(rows, "Missing " + name)
                return rows[-1]

            status = state["status"][k]
            if "usage" in x:
                check(
                    op
                    in (
                        "usage",
                        "start",
                        "implement",
                        "verify",
                        "fail",
                        "pause",
                        "block",
                        "review",
                    ),
                    "Submit usage separately",
                )
            if op == "defect":
                fields(x, "defect status reason severity evidence_ref")
                old = defects.get(x["defect"], {})
                check(
                    x["status"] in edges.get(old.get("status", "NEW"), []),
                    "Invalid defect transition",
                )
                check(
                    not old or (old["task"] == k and old["severity"] == x["severity"]),
                    "Defect mismatch",
                )
                check(
                    x["severity"]
                    in ["BLOCKER", "CRITICAL", "MAJOR", "MINOR", "SUGGESTION"],
                    "Severity",
                )
                if x["status"] in ["DEFERRED", "DUPLICATE", "NOT_A_DEFECT"]:
                    fields(x, "authority_ref owner")
                    if x["status"] == "DEFERRED":
                        check(x["severity"] in ["MINOR", "SUGGESTION"], "Cannot defer")
                if x["status"] == "FIXED":
                    fields(x, "change_id")
                    last_open = next(
                        z
                        for z in reversed(own)
                        if z["op"] == "defect" and z["input"]["defect"] == x["defect"]
                    )
                    check(
                        x["change_id"]
                        in [z["id"] for z in own[own.index(last_open) + 1 :]],
                        "Stale fix",
                    )
                    fix = index(own)[x["change_id"]]
                    check(
                        fix.get("files") and fix["input"].get("defect") == x["defect"],
                        "Missing linked fix",
                    )
                if x["status"] in ["VERIFIED", "CLOSED"]:
                    check(
                        status == "COMPLETED" and actor != last["input"]["actor"],
                        "Independent confirmation required",
                    )
                    current(self.f, latest("verify")["evidence"])
                    fields(x, "regression_ref")
            elif op == "ready":
                fields(x, "reason")
                if status in ["BLOCKED", "PAUSED"]:
                    fields(x, "reconciliation_ref")
                    cp = state["checkpoints"][k]
                    check(
                        sha(manifest(Path(last["workspace"]))) == cp["revision"],
                        "Workspace changed. Reconcile first",
                    )
                    move(
                        "READY",
                        workspace_revision=cp["revision"],
                        files=cp["files"],
                        reconciliation_ref=x["reconciliation_ref"],
                    )
                else:
                    move("READY", reason=x["reason"])
            elif op == "reopen":
                fields(x, "reason impact_ref")
                move("REOPENED", reason=x["reason"])
            elif op == "start":
                fields(x, "readiness_ref workspace base_ref")
                w = (self.f / x["workspace"]).resolve()
                check(
                    x["base_ref"] == self.data["workspace_revision"]
                    or x.get("reconciliation_ref"),
                    "Base revision mismatch",
                )
                if attempts:
                    fields(x, "new_evidence")
                    check(
                        x["new_evidence"]
                        not in [a["input"].get("new_evidence") for a in attempts],
                        "Repeated retry",
                    )
                for other in state["reservations"]:
                    a = next(
                        z
                        for z in reversed(log)
                        if z["task"] == other and z["op"] == "start"
                    )
                    otherpath = Path(a["workspace"])
                    check(
                        not w.is_relative_to(otherpath)
                        and not otherpath.is_relative_to(w),
                        "Workspace busy",
                    )
                for folder in (self.p, self.f):
                    check(
                        not folder.is_relative_to(w)
                        or folder.is_relative_to(w / ".spec"),
                        "State inside workspace",
                    )
                before = manifest(w)
                if (
                    own
                    and own[-1]["op"] == "ready"
                    and "reconciliation_ref" in own[-1]["input"]
                ):
                    check(
                        sha(before) == state["checkpoints"][k]["revision"],
                        "Resume mismatch",
                    )
                r.update(
                    workspace=str(w),
                    before=before,
                    execution_id=r["id"],
                    attempt=len(attempts) + 1,
                )
                move("ASSIGNED", profile=x["profile"], readiness_ref=x["readiness_ref"])
                move("IN_PROGRESS")
            elif op in ("implement", "change", "pause", "block"):
                check(
                    status == "IN_PROGRESS" and actor == last["input"]["actor"],
                    "Need active owner",
                )
                fields(x, "reason")
                after = manifest(Path(last["workspace"]))
                prevfiles = next(
                    (
                        z["after"]
                        for z in reversed(own)
                        if z.get("execution_id") == last["id"] and "after" in z
                    ),
                    last["before"],
                )
                diff = changed(last["before"], after)
                r.update(
                    files=changed(prevfiles, after), after=after, revision=sha(after)
                )
                if op in ("pause", "block"):
                    cp = dict(x["checkpoint"], revision=r["revision"], files=diff)
                    move("PAUSED" if op == "pause" else "BLOCKED", checkpoint=cp)
                else:
                    fields(x, "diff_ref kind")
                    if "defect" in x:
                        check(
                            defects[x["defect"]]["task"] == k, "Different defect task"
                        )
                        check(
                            defects[x["defect"]]["status"] == "IN_PROGRESS",
                            "Defect not active",
                        )
                    for name in set(diff + r["files"]):
                        check(
                            any(
                                name == a or name.startswith(a + "/")
                                for a in t["write"]
                            ),
                            "Outside scope " + name,
                        )
                    if op == "implement":
                        fields(x, "scope_check_ref documentation_ref")
                        check(
                            all(
                                a in after or any(n.startswith(a + "/") for n in after)
                                for a in t["outputs"]
                            ),
                            "Missing outputs",
                        )
                        move("IMPLEMENTED")
                        move("VERIFYING")
            elif op == "verify":
                check(status == "VERIFYING", "Not verifying")
                impl = latest("implement")
                rev = sha(manifest(Path(last["workspace"])))
                check(rev == impl["revision"], "Source changed. Use fail")
                r["evidence"] = evidence(self.f, checks(t), x["reports"], rev)
                for v in t["verification"]:
                    check(
                        r["evidence"][v["id"]]["expected"] == v["expected"],
                        "Expected result mismatch",
                    )
                if all(e["result"] == "PASSED" for e in r["evidence"].values()):
                    move(
                        "REVIEWING",
                        scope_check_ref=impl["input"]["scope_check_ref"],
                        evidence={
                            a: dict(result="PASSED", ref=r["id"] + "/" + a)
                            for a in checks(t)
                        },
                    )
                else:
                    move("VERIFICATION_FAILED", reason="Required verification failed")
            elif op == "fail":
                fields(x, "reason")
                move("VERIFICATION_FAILED", reason=x["reason"])
            elif op == "review":
                fields(x, "review_ref decision")
                check(
                    status == "REVIEWING"
                    and actor not in [a["input"]["actor"] for a in attempts],
                    "Independent reviewer required",
                )
                if x["decision"] == "CHANGES_REQUESTED":
                    fields(x, "reason")
                    move(
                        "CHANGES_REQUESTED",
                        reason=x["reason"],
                        review_ref=x["review_ref"],
                    )
                else:
                    check(
                        x["decision"] == "APPROVED" and x["done"] is True,
                        "Review not approved",
                    )
                    check(
                        x["revision"]
                        == sha(manifest(Path(last["workspace"])))
                        == latest("implement")["revision"],
                        "Stale review",
                    )
                    check(
                        not any(
                            defects[d]["task"] == k
                            and defects[d]["status"] not in ["FIXED", "VERIFIED"]
                            for d in unresolved(defects)
                        ),
                        "Open defect",
                    )
                    current(self.f, latest("verify")["evidence"])
                    move("COMPLETED", review_ref=x["review_ref"])
            elif op == "usage":
                e = dict(id=r["id"] + ":0", actor=actor, task=k, usage=x["usage"])
                plan.transition(self.data, events, e)
                r["events"].append(e)
                db.execute(
                    "INSERT INTO events(id,digest,at,payload) VALUES(?,?,?,?)",
                    (e["id"], self.dig, r["at"], encode(e)),
                )
            else:
                raise ValueError("Unknown op")
            db.execute(
                "INSERT INTO implementation(id,payload) VALUES(?,?)",
                (r["id"], encode(r)),
            )
            db.commit()
            return r
        finally:
            db.close()

    def executions(self, log):
        out = {}
        for r in log:
            x = r["input"]
            k = r["task"]
            eid = r.get("execution_id")
            if r["op"] == "start":
                out[eid] = dict(
                    contract_version="1.0",
                    execution_id=eid,
                    scope_id=self.src.binding["scope_id"],
                    plan_version=self.data["version"],
                    plan_checksum=self.dig,
                    task_id=k,
                    attempt=r["attempt"],
                    actor=x["actor"],
                    profile=x["profile"],
                    workspace=r["workspace"],
                    before=sha(r["before"]),
                    after=None,
                    changes=[],
                    evidence=[],
                    usage=[],
                    event_refs=[],
                    status="IN_PROGRESS",
                )
            if not eid:
                continue
            row = out[eid]
            row["event_refs"].append(r["id"])
            if "revision" in r:
                row["after"] = r["revision"]
                row["changes"].append(r["id"])
            if "evidence" in r:
                row["evidence"].append(r["id"])
            for e in r["events"]:
                if "usage" in e:
                    row["usage"].append(e["usage"])
                if e.get("to") not in [None, "READY", "REOPENED"]:
                    row["status"] = e["to"]
        return list(out.values())

    def finish(self, cmd, log, state, defects, prev):
        check(
            set(state["status"].values()) == {"COMPLETED"} and not state["over_budget"],
            "Incomplete tasks",
        )
        check(not unresolved(defects), "Open defects")
        target = self.f / "baseline"
        folder = target if cmd == "verify" else self.f
        release = read(folder / "release.json")
        fields(
            release,
            "version build_ref rollback_ref scope_check_ref handoff_ref integrated_review_ref",
        )
        source = manifest(self.source)
        revision = sha(source)
        check(revision == release["revision"], "Stale release")
        trace_rows = []
        required = ["@build", "@compliance"]
        obligations = {}
        expected = {}
        for k, t in self.tasks.items():
            own = [r for r in log if r["task"] == k]
            impl = next(r for r in reversed(own) if r["op"] == "implement")
            for p in t["outputs"]:
                subset = lambda m: {
                    a: b for a, b in m.items() if a == p or a.startswith(p + "/")
                }
                check(
                    subset(source) == subset(impl["after"]),
                    "Integrated output differs " + p,
                )
            ver = next(r for r in reversed(own) if r["op"] == "verify")
            current(self.f, ver["evidence"])
            trace_rows.append(trace(self.src, t, log))
            required.extend(checks(t))
            expected.update({v["id"]: v["expected"] for v in t["verification"]})
            for cid in t["conditions"]:
                c = self.src.rows[cid]
                fields(release["conditions"][cid], "owner evidence_ref")
                if c["due_phase"] <= 5:
                    check(
                        release["conditions"][cid]["status"] == "CLOSED",
                        "Condition due",
                    )
                obligations[cid] = dict(
                    due=c["due_phase"], **release["conditions"][cid]
                )
        reports = evidence(self.f, required, release["reports"], revision)
        current(self.f, reports)
        for key, value in expected.items():
            check(reports[key]["expected"] == value, "Integrated expectation changed")
        files = {
            "release.json": release,
            "source-manifest.json": source,
            "traceability-matrix.json": trace_rows,
            "evidence.json": reports,
            "implementation.json": dict(
                version=release["version"],
                binding=self.src.binding,
                plan_checksum=self.dig,
                head=prev,
                revision=revision,
            ),
            "executions.json": self.executions(log),
            "task-summary.json": state,
            "defect-summary.json": defects,
            "change-manifest.json": log,
            "handoff.json": dict(
                conditions=obligations,
                limitations=release["limitations"],
                handoff=release["handoff_ref"],
                rollback=release["rollback_ref"],
                build=release["build_ref"],
            ),
        }
        result = dict(digest=sha(files))
        if cmd == "check":
            return result
        rv = read(folder / "review.json")
        fields(rv, "reviewer at review_ref")
        plan.stamp(rv["at"])
        for item in index(rv["findings"]).values():
            fields(item, "severity status owner evidence")
            check(
                item["status"] == "closed"
                or item["severity"] in ["MINOR", "SUGGESTION"],
                "Open finding",
            )
        check(
            rv["status"] == "PASS"
            and rv["digest"] == result["digest"]
            and rv["reviewer"] not in [a["actor"] for a in files["executions.json"]],
            "Review required",
        )
        files["review.json"] = rv
        result["review_digest"] = sha(files)
        if cmd == "review":
            return result
        ap = read(folder / "approval.json")
        fields(ap, "by at confirmation_ref")
        check(
            ap["by"] in self.config["approvers"]
            and ap["status"] == "approved"
            and plan.stamp(ap["at"]) >= plan.stamp(rv["at"])
            and all(ap[k] == v for k, v in result.items()),
            "Approval mismatch",
        )
        files["approval.json"] = ap
        result["checksum"] = sha(files)
        files["checksum.json"] = result
        if cmd == "verify" or target.exists():
            check(
                all(read(target / name) == obj for name, obj in files.items()),
                "Baseline mismatch",
            )
            return result
        tmp = Path(tempfile.mkdtemp(dir=self.f))
        try:
            for name, obj in files.items():
                write(tmp / name, obj)
            check(source == manifest(self.source), "Changed during seal")
            os.rename(tmp, target)
        finally:
            if tmp.exists():
                shutil.rmtree(tmp)
        return result


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices="manifest status event history evidence trace executions check review seal verify".split(),
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument("arg", nargs="?")
    args = parser.parse_args()
    try:
        if args.command == "manifest":
            result = sha(manifest(args.folder.resolve()))
        else:
            result = Run(args.folder).run(
                args.command,
                read(Path(args.arg)) if args.command == "event" else args.arg,
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        sqlite3.Error,
        AttributeError,
    ) as err:
        sys.exit("BLOCKED " + str(err))
