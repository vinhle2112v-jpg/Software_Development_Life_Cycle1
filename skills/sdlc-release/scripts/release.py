"""Phase 6. Local release ledger. Does not send commands to a provider."""

import sys, os, sqlite3, json, re, math, argparse, shutil, tempfile
from datetime import datetime, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME.parent / "sdlc-implementation/scripts"))
import run as imp
from plan import fields, number, check, read, write, encode, sha, stamp, values

POLICY = read(HOME / "release-policy.json")


def validate(s, x):
    if "const" in s:
        check(s["const"] == x, "Contract version")
    if "enum" in s:
        check(x in s["enum"], "Unexpected value")
    if "type" not in s:
        return
    kind = s["type"]
    check(
        type(x)
        in {
            "object": [dict],
            "array": [list],
            "string": [str],
            "integer": [int],
            "number": [int, float],
            "boolean": [bool],
        }[kind],
        "Expected " + kind,
    )
    if kind == "object":
        check(
            set(x) == set(s["required"]),
            "Fields mismatch " + str(set(x) ^ set(s["required"])),
        )
        for k, v in x.items():
            validate(s["properties"][k], v)
    elif kind == "array":
        check(
            len(x) >= s["minItems"] and len(set(map(encode, x))) == len(x),
            "Empty or duplicate collection",
        )
        for v in x:
            validate(s["items"], v)
    elif kind == "string":
        check(x.strip() and re.fullmatch(s.get("pattern", ".*"), x), "Invalid value")
    elif kind != "boolean":
        check(
            math.isfinite(x) and s["minimum"] <= x <= s.get("maximum", float("inf")),
            "Number out of range",
        )


def utc():
    return datetime.now(timezone.utc)


def clean(x):
    if isinstance(x, dict):
        for k, v in x.items():
            check(
                k.lower()
                not in {
                    "password",
                    "token",
                    "api_key",
                    "private_key",
                    "secret",
                    "connection_string",
                    "credentials",
                },
                "Only store redacted references",
            )
            clean(v)
    elif isinstance(x, list):
        for i in x:
            clean(i)
    elif isinstance(x, float):
        check(math.isfinite(x), "Invalid number")


def gates(r):
    required = POLICY["base_checks"][:]
    if r["risk_level"] in ["L3", "L4"] or r["migration"]:
        required += POLICY["elevated_checks"]
    if r["migration"]:
        required += ["migration"]
    return required


def evidence(f, ev, now, age):
    fields(ev, "path observed_at valid_until")
    p = (f / ev["path"]).resolve()
    check(
        p.is_relative_to((f / "reports").resolve())
        and p.is_file()
        and p.stat().st_size > 0,
        "Use nonempty report in reports/",
    )
    check(
        0 <= (now - stamp(ev["observed_at"])).total_seconds() <= age
        and now < stamp(ev["valid_until"]),
        "Stale observation",
    )
    return dict(ev, checksum=imp.digest(p))


def holds(f, proof, now, age):
    check(evidence(f, proof, now, age) == proof, "Report changed")


def decision(metrics, stage, limits):
    for k in ("samples", "seconds", "p95_ms", "integrity_errors", "cost"):
        number(metrics[k])
    v = metrics["error_percent"]
    check(type(v) in (int, float) and 0 <= v <= 100, "Invalid error rate")
    if any(
        metrics[k] > limits["max_" + k]
        for k in ["error_percent", "integrity_errors", "cost", "p95_ms"]
    ):
        return "PAUSE"
    if any(metrics[k] < stage[k] for k in ("samples", "seconds")):
        return "HOLD"
    return "PASS"


class Release:
    def __init__(self, folder):
        self.f = f = Path(folder).resolve()
        self.cfg = read(f / "inputs.json")
        self.ops = (f / self.cfg["operations"]).resolve()
        self.ops.mkdir(exist_ok=True, parents=True)
        self.i = (f / self.cfg["implementation"]).resolve()
        self.policy = read(self.ops / "authority.json")
        for k in ["operators", "approvers", "reviewers"]:
            values(self.policy, k, True)
        self.r = r = read(f / "release.json")
        clean(r)
        validate(read(HOME / "release-schema.json"), r)
        self.id = r["release_id"]
        self.digest = sha(
            dict(release=r, policy=POLICY, authority=self.policy, inputs=self.cfg)
        )
        self.age = r["limits"]["max_age_seconds"]
        self.art = [a["digest"] for a in r["artifacts"]]
        for group, key in [
            ("targets", "id"),
            ("targets", "identity"),
            ("artifacts", "id"),
            ("artifacts", "digest"),
        ]:
            check(len({a[key] for a in r[group]}) == len(r[group]), "Duplicate " + key)
        self.req = gates(r)
        self.b = self.i / "baseline"

    def intake(self):
        r = self.r
        check(
            imp.Run(self.i).run("verify")["checksum"] == r["implementation_checksum"],
            "Phase 5 mismatch",
        )
        check(
            read(self.b / "implementation.json")["binding"]["scope_id"]
            == r["scope_id"],
            "Scope mismatch",
        )
        rows = read(self.b / "traceability-matrix.json")
        for key, label in [("requirements", "refs"), ("changes", "changes")]:
            check(set(r[key]) <= {i for t in rows for i in t[label]}, "Unknown " + key)
        for a in r["artifacts"]:
            p = (self.f / a["path"]).resolve()
            check(
                p.is_relative_to((self.f / "artifacts").resolve())
                and p.is_file()
                and p.stat().st_size
                and imp.digest(p) == a["digest"],
                "Artifact mismatch",
            )
        for t in r["targets"]:
            pct = [s["percent"] for s in t["stages"]]
            check(pct == sorted(set(pct)) and pct[-1] == 100, "Invalid rollout")
        return {
            k: v
            for k, v in read(self.b / "handoff.json")["conditions"].items()
            if v["due"] <= 6 and v["status"] != "CLOSED"
        }

    def run(self, cmd, x=None):
        if cmd == "check":
            return dict(
                digest=self.digest,
                conditions=self.intake(),
                checks=self.req,
                targets=self.r["targets"],
                limits=self.r["limits"],
            )
        db = sqlite3.connect(self.ops / "operations.sqlite", timeout=15)
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY, id TEXT UNIQUE, payload TEXT, hash TEXT)"
            )
            prev = "ROOT"
            rows = []
            allrows = []
            locks = {}
            runtime = {}
            incidents = {}
            for payload, h in db.execute(
                "SELECT payload,hash FROM ledger ORDER BY seq"
            ):
                z = json.loads(payload)
                check(z["previous"] == prev and sha(z) == h, "Ledger mismatch")
                prev = h
                a = z["event"]
                who = z["release"]
                env = z["identity"]
                allrows.append(z)
                if z["lock"] == "claim":
                    locks[env] = who
                if z["lock"] == "free":
                    locks.pop(env, None)
                if z.get("runtime"):
                    runtime[env] = z["runtime"]
                if a["op"] == "incident":
                    incidents[a["incident_id"]] = dict(a, release=who, identity=env)
                if a["op"] == "resolve":
                    incidents[a["incident_id"]]["resolution"] = a
                if who == self.id:
                    check(
                        z["digest"] == self.digest,
                        "Frozen release changed. Restore inputs or use new release ID",
                    )
                    rows.append(z)
            state = (
                json.loads(encode(rows[-1]["state"]))
                if rows
                else dict(
                    phase="PLANNED",
                    target=0,
                    stage=-1,
                    attempt=0,
                    grants={},
                    outcome=None,
                    gates={},
                )
            )
            t = self.r["targets"][state["target"]]
            key = t["identity"]
            if cmd == "status":
                return dict(
                    state, environment=t["id"], digest=self.digest, lock=locks.get(key)
                )
            if cmd == "runtime":
                return runtime
            if cmd == "history":
                return rows
            if cmd == "incidents":
                return incidents
            if cmd == "environments":
                return [
                    dict(
                        target=v,
                        observed=runtime.get(v["identity"]),
                        reserved_by=locks.get(v["identity"]),
                    )
                    for v in self.r["targets"]
                ]
            if cmd == "artifacts":
                return self.r["artifacts"]
            if cmd == "deployments":
                return [
                    z["event"]["deployment"]
                    for z in rows
                    if z["event"]["op"] == "begin"
                ]
            if cmd == "recovery":
                return [
                    dict(
                        environment=v["id"],
                        point=v["recovery_ref"],
                        previous=v["previous_version"],
                        snapshot=v["snapshot_ref"],
                    )
                    for v in self.r["targets"]
                ]
            now = utc()
            if cmd == "evidence":
                result = {}
                for z in rows:
                    if z.get("proof"):
                        try:
                            holds(self.f, z["proof"], now, self.age)
                            valid = True
                        except (ValueError, OSError):
                            valid = False
                        result[z["event"]["id"]] = dict(
                            report=z["proof"],
                            fresh=valid,
                            environment=z["identity"],
                            op=z["event"]["op"],
                        )
                return result
            if cmd == "trace":
                items = [self.r] + [z["event"] for z in rows]
                return [u for u in items if not x or x in encode(u)]
            if cmd in ["seal", "verify"]:
                return self.snapshot(rows, cmd)
            check(cmd == "event", "Unknown command")
            clean(x)
            fields(x, "id actor op environment digest")
            old = next((z for z in allrows if z["event"]["id"] == x["id"]), None)
            if old:
                check(
                    old["event"] == x and old["release"] == self.id, "Event ID reused"
                )
                return old
            check(
                x["environment"] == t["id"] and x["digest"] == self.digest,
                "Wrong target or release digest",
            )
            phase = state["phase"]
            op = x["op"]
            actor = x["actor"]
            rid = self.id
            z = dict(
                previous=prev,
                at=now.isoformat(),
                release=rid,
                digest=self.digest,
                identity=key,
                event=x,
                lock=None,
                state=state,
            )

            def to(new):
                state["phase"] = new

            def require(*phases):
                check(phase in phases, "Invalid transition " + phase + " -> " + op)

            def proof():
                z["proof"] = evidence(self.f, x["evidence"], now, self.age)
                return z["proof"]

            def gate(n):
                state["gates"]["G6." + str(n)] = x["id"]

            def authorize(action, percent=0):
                grant = state["grants"].get(x["grant"])
                check(
                    grant
                    and grant["actor"] != actor
                    and grant["operator"] == actor
                    and action in grant["actions"]
                    and percent <= grant["cap"]
                    and stamp(grant["until"]) > now,
                    "Authorization missing, expired or insufficient",
                )
                gate(7)

            def open_incidents():
                return [
                    a
                    for a in incidents.values()
                    if a["identity"] == key and "resolution" not in a
                ]

            def deployed():
                check(
                    x["deployment_id"] == state["deployment_id"],
                    "Deployment ID mismatch",
                )

            def observe(version, health):
                z["runtime"] = dict(
                    version=version,
                    health=health,
                    at=now.isoformat(),
                    release=rid,
                    environment=t["id"],
                    deployment=state.get("deployment_id"),
                    event=x["id"],
                )

            if op in ["grant", "revoke", "close"]:
                check(actor in self.policy["approvers"], "Approver required")
            elif op == "ready":
                check(actor in self.policy["reviewers"], "Reviewer required")
            else:
                check(actor in self.policy["operators"], "Operator required")
            if phase == "CLOSED":
                check(op in ["runtime", "incident", "resolve"], "Sealed")
            if op in ["result", "unknown", "reconcile", "verify_deployment", "sample"]:
                check(
                    state.get("deployment_id") and locks.get(key) == rid,
                    "No active deployment",
                )
            if op == "ready":
                require("PLANNED", "READY", "APPROVED")
                due = self.intake()
                fields(x, "review_ref")
                for k in self.req:
                    fields(x["checks"], k)
                for k in due:
                    fields(x["conditions"], k)
                check(
                    x["identity"] == key
                    and x["configuration_ref"] == t["configuration_ref"]
                    and x["recovery_ref"] == t["recovery_ref"],
                    "Environment mismatch",
                )
                check(x["decision"] == "PASS" and not x["blockers"], "Not ready")
                state.update(readiness=proof(), reviewer=actor, grants={}, gates={})
                for n in range(1, 7):
                    gate(n)
                to("READY")
            elif op == "grant":
                check(phase != "PLANNED", "Readiness required")
                fields(x, "operator receipt until")
                check(
                    x["operator"] in self.policy["operators"]
                    and actor != x["operator"],
                    "Distinct operator required",
                )
                check(
                    values(x, "actions", True) <= set(POLICY["actions"])
                    and number(x["cap"]) <= 100
                    and stamp(x["until"]) > now,
                    "Invalid grant",
                )
                state["grants"][x["id"]] = x
                if phase == "READY":
                    to("APPROVED")
            elif op == "revoke":
                fields(x, "reason")
                check(x["grant"] in state["grants"], "Unknown grant")
                del state["grants"][x["grant"]]
            elif op == "begin":
                require("APPROVED")
                self.intake()
                holds(self.f, state["readiness"], now, self.age)
                check(
                    actor != state["reviewer"] and not open_incidents(),
                    "Review or incident conflict",
                )
                check(key not in locks, "Target reserved")
                if key in runtime:
                    check(
                        runtime[key]["version"] == t["previous_version"],
                        "Runtime drift",
                    )
                authorize("deploy")
                if self.r["migration"]:
                    authorize("migration")
                d = x["deployment"]
                validate(read(HOME / "deployment-schema.json"), d)
                check(
                    d["deployment_id"]
                    not in [
                        a["event"]["deployment"]["deployment_id"]
                        for a in allrows
                        if a["event"]["op"] == "begin"
                    ],
                    "Repeated deployment",
                )
                expected = dict(
                    release_id=rid,
                    actor=actor,
                    environment=t["id"],
                    release_digest=self.digest,
                    artifact_digests=self.art,
                    target_version=self.r["version"],
                    attempt=state["attempt"] + 1,
                    authorization_ref=x["grant"],
                    snapshot_ref=t["snapshot_ref"],
                    configuration_ref=t["configuration_ref"],
                )
                check(
                    all(d[a] == b for a, b in expected.items()),
                    "Deployment contract mismatch",
                )
                source = read(self.b / "executions.json")
                check(
                    set(d["task_refs"])
                    == {
                        v["task_id"]
                        for v in source
                        if v["execution_id"] in d["execution_refs"]
                    }
                    and set(d["execution_refs"])
                    <= {
                        v["execution_id"] for v in source if v["status"] == "COMPLETED"
                    },
                    "Task/Execution reference mismatch",
                )
                z["lock"] = "claim"
                state.update(
                    attempt=d["attempt"],
                    deployment_id=d["deployment_id"],
                    operator=actor,
                    stage=-1,
                )
                to("DEPLOYING")
            elif op == "unknown":
                require("DEPLOYING", "ROLLING_BACK", "RECOVERING", "PROMOTING")
                deployed()
                fields(x, "provider_ref reason")
                state["pending"] = phase
                to("UNKNOWN")
            elif op in ["result", "reconcile"]:
                if op == "reconcile":
                    require("UNKNOWN")
                    fields(x, "reconciliation_ref")
                    pending = state.pop("pending")
                else:
                    require("DEPLOYING", "ROLLING_BACK", "RECOVERING", "PROMOTING")
                    pending = phase
                deployed()
                fields(x, "provider_ref result")
                check(
                    x["result"] in ["APPLIED", "FAILED", "NOT_APPLIED"],
                    "Unknown outcome",
                )
                proof()
                if x["result"] == "NOT_APPLIED" and pending == "DEPLOYING":
                    fields(x, "reconciliation_ref")
                    z["lock"] = "free"
                    state.update(grants={})
                    to("PLANNED")
                elif x["result"] != "APPLIED":
                    to("FAILED")
                elif pending == "DEPLOYING":
                    check(
                        x["artifact_digests"] == self.art
                        and x["configuration_ref"] == t["configuration_ref"],
                        "Observed drift",
                    )
                    if self.r["migration"]:
                        fields(x, "migration_ref integrity_ref")
                    observe(self.r["version"], "UNVERIFIED")
                    to("VERIFYING")
                elif pending == "PROMOTING":
                    check(
                        x["percent"] == t["stages"][state["stage"]]["percent"],
                        "Wrong exposure",
                    )
                    state["opened_at"] = z["at"]
                    observe(self.r["version"], "OBSERVING")
                    to("OBSERVING")
                else:
                    fields(x, "version compatibility_ref integrity_ref")
                    if pending == "ROLLING_BACK":
                        check(
                            x["version"] == t["previous_version"],
                            "Unexpected rollback version",
                        )
                    state.update(
                        restored=x["version"],
                        fallback=(
                            "ROLLED_BACK" if pending == "ROLLING_BACK" else "RECOVERED"
                        ),
                    )
                    observe(x["version"], "UNVERIFIED")
                    to("RESTORE_VERIFYING")
            elif op == "verify_deployment":
                require(
                    "VERIFYING",
                    "RESTORE_VERIFYING",
                    "VERIFIED",
                    "ROLLED_BACK",
                    "RECOVERED",
                )
                deployed()
                proof()
                check(x["result"] in ["PASSED", "FAILED"], "Need verification")
                if x["result"] == "FAILED":
                    to("FAILED")
                else:
                    fields(x, "health_ref smoke_ref data_ref monitoring_ref")
                    gate(8)
                    if phase in ["VERIFYING", "VERIFIED"]:
                        state["signal"] = z["proof"]
                        to("VERIFIED")
                    else:
                        fields(x, "stability_ref")
                        state["signal"] = z["proof"]
                        gate(9)
                        observe(state["restored"], "STABLE")
                        to(state["fallback"])
            elif op == "promote":
                require("VERIFIED", "STAGE_PASSED")
                deployed()
                check(not open_incidents(), "Open incident")
                holds(self.f, state["signal"], now, self.age)
                self.intake()
                check(actor == state["operator"], "Release operator changed")
                j = state["stage"] + 1
                check(x["percent"] == t["stages"][j]["percent"], "Skip stage")
                authorize("rollout", x["percent"])
                state["stage"] = j
                to("PROMOTING")
            elif op == "sample":
                require("OBSERVING", "HOLD", "PAUSED", "STABLE", "STAGE_PASSED")
                deployed()
                ev = proof()
                check(not open_incidents(), "Open incident")
                step = t["stages"][state["stage"]]
                check(x["percent"] == step["percent"], "Exposure mismatch")
                elapsed = (
                    stamp(ev["observed_at"]) - stamp(state["opened_at"])
                ).total_seconds()
                check(
                    0 <= x["metrics"]["seconds"] <= elapsed,
                    "Observation window mismatch",
                )
                if phase == "PAUSED":
                    fields(x, "mitigation_ref")
                if "signal" in state:
                    check(
                        stamp(ev["observed_at"])
                        >= stamp(state["signal"]["observed_at"]),
                        "Observation order",
                    )
                answer = decision(x["metrics"], step, self.r["limits"])
                state["signal"] = ev
                if answer == "PASS":
                    if step["percent"] == 100:
                        to("STABLE")
                        gate(9)
                        observe(self.r["version"], "STABLE")
                    else:
                        to("STAGE_PASSED")
                else:
                    to("PAUSED" if answer == "PAUSE" else answer)
            elif op == "incident":
                fields(x, "incident_id severity symptom owner")
                check(
                    x["incident_id"] not in incidents
                    and x["severity"] in ["SEV-1", "SEV-2", "SEV-3", "SEV-4"],
                    "Invalid incident",
                )
                proof()
                if phase in ("OBSERVING", "STAGE_PASSED", "STABLE", "HOLD"):
                    to("PAUSED")
            elif op == "resolve":
                fields(x, "incident_id mitigation_ref verification_ref followup_ref")
                check(
                    x["incident_id"] in [a["incident_id"] for a in open_incidents()],
                    "No open incident",
                )
                proof()
            elif op in ["rollback", "recover"]:
                require(
                    "FAILED",
                    "PAUSED",
                    "HOLD",
                    "VERIFYING",
                    "OBSERVING",
                    "VERIFIED",
                    "STAGE_PASSED",
                    "STABLE",
                )
                deployed()
                authorize(op)
                fields(x, "reason compatibility_ref recovery_ref")
                check(x["recovery_ref"] == t["recovery_ref"], "Wrong recovery point")
                to("ROLLING_BACK" if op == "rollback" else "RECOVERING")
            elif op in ["advance", "close"]:
                require("STABLE", "ROLLED_BACK", "RECOVERED")
                check(not open_incidents(), "Resolve incidents first")
                holds(self.f, state["signal"], now, self.age)
                if phase == "STABLE":
                    self.intake()
                for oldrow in rows:
                    if oldrow.get("proof"):
                        check(
                            imp.digest(self.f / oldrow["proof"]["path"])
                            == oldrow["proof"]["checksum"],
                            "Evidence changed before closure",
                        )
                z["lock"] = "free"
                if op == "advance":
                    check(
                        phase == "STABLE"
                        and state["target"] + 1 < len(self.r["targets"]),
                        "Cannot advance",
                    )
                    state.clear()
                    state.update(
                        phase="PLANNED",
                        target=self.r["targets"].index(t) + 1,
                        stage=-1,
                        attempt=0,
                        grants={},
                        gates={},
                        outcome=None,
                    )
                else:
                    for earlier in self.r["targets"][: state["target"]]:
                        ident = earlier["identity"]
                        check(
                            ident not in locks
                            and runtime.get(ident, {}).get("version")
                            == self.r["version"]
                            and runtime[ident]["release"] == self.id,
                            "Prior environment changed",
                        )
                        check(
                            not any(
                                v["identity"] == ident and "resolution" not in v
                                for v in incidents.values()
                            ),
                            "Incident on prior environment",
                        )
                    check(
                        phase != "STABLE"
                        or state["target"] == len(self.r["targets"]) - 1,
                        "Remaining targets",
                    )
                    check(actor != state["operator"], "Independent closure")
                    fields(x, "receipt handoff_ref documentation_ref review_ref")
                    proof()
                    gate(10)
                    state["outcome"] = "RELEASED" if phase == "STABLE" else phase
                    to("CLOSED")
            elif op == "runtime":
                require("CLOSED")
                fields(x, "version health")
                check(
                    key not in locks and runtime[key]["release"] == rid,
                    "Superseded environment",
                )
                proof()
                observe(x["version"], x["health"])
            else:
                raise ValueError("Unknown operation")
            db.execute(
                "INSERT INTO ledger(id,payload,hash) VALUES(?,?,?)",
                (x["id"], encode(z), sha(z)),
            )
            db.commit()
            return z
        finally:
            db.close()

    def snapshot(self, rows, cmd):
        check(rows and rows[-1]["state"]["phase"] == "CLOSED", "Closure required")
        rows = rows[
            : next(i for i, z in enumerate(rows) if z["event"]["op"] == "close") + 1
        ]
        for z in rows:
            if z.get("proof"):
                check(
                    imp.digest(self.f / z["proof"]["path"]) == z["proof"]["checksum"],
                    "Evidence changed",
                )
        files = {
            "release.json": self.r,
            "ledger.json": rows,
            "state.json": rows[-1]["state"],
            "handoff.json": rows[-1]["event"],
            "authority.json": self.policy,
            "policy.json": POLICY,
        }
        for name, ops in dict(
            deployments=[
                "begin",
                "result",
                "unknown",
                "reconcile",
                "verify_deployment",
            ],
            rollout=["promote", "sample"],
            incidents=["incident", "resolve"],
            approvals=["grant", "revoke"],
            recovery=["rollback", "recover"],
        ).items():
            files[name + ".json"] = [
                z["event"] for z in rows if z["event"]["op"] in ops
            ]
        files["environment-snapshots.json"] = [
            z["runtime"] for z in rows if "runtime" in z
        ]
        files["release-manifest.json"] = dict(
            artifacts=self.r["artifacts"],
            implementation_checksum=self.r["implementation_checksum"],
            changes=self.r["changes"],
            requirements=self.r["requirements"],
        )
        files["evidence.json"] = {
            z["event"]["id"]: z["proof"] for z in rows if z.get("proof")
        }
        result = dict(checksum=sha(files), outcome=rows[-1]["state"]["outcome"])
        files["checksum.json"] = result
        target = self.f / "baseline"
        if cmd == "verify" or target.exists():
            check(
                all(read(target / n) == v for n, v in files.items()), "Baseline changed"
            )
        else:
            temp = Path(tempfile.mkdtemp(dir=self.f))
            try:
                for n, v in files.items():
                    write(temp / n, v)
                os.rename(temp, target)
            finally:
                if temp.exists():
                    shutil.rmtree(temp)
        return result


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "command",
        choices="check status event runtime environments history incidents artifacts deployments evidence recovery trace seal verify".split(),
    )
    p.add_argument("folder", type=Path)
    p.add_argument("arg", nargs="?")
    a = p.parse_args()
    try:
        out = Release(a.folder).run(
            a.command, read(Path(a.arg)) if a.command == "event" else a.arg
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (
        OSError,
        ValueError,
        TypeError,
        IndexError,
        KeyError,
        AttributeError,
        sqlite3.Error,
        OverflowError,
    ) as e:
        sys.exit("BLOCKED " + str(e))
