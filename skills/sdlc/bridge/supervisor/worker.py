"""Only trusted proposal generators. No shell or action from model output."""

import json, os, subprocess, tempfile, hashlib, uuid
from pathlib import Path
from .store import State, snapshot, fingerprint, inside, require, number, digest


from .control import allowed, active


class Worker(State):
    def claim(self):
        self.recover()
        p, a = self.project(), self.account()
        if p["stopped"] or a["stopped"]:
            return None
        if a["quota"] == "LIMITED" and (not a["reset"] or self.now() < a["reset"]):
            return None
        busy = {
            r[0]
            for r in self.db.execute(
                """SELECT coalesce(json_extract(spec,'$.assignment.name'),'') FROM job WHERE root=? AND state IN ('RUNNING','NEEDS_RECONCILIATION')""",
                (self.key,),
            )
        }
        jobs = self.db.execute(
            """SELECT * FROM job WHERE root=? AND state IN ('READY','WAITING_QUOTA','WAITING_BUDGET') AND wake<=?
            ORDER BY json_extract(spec,'$.priority') DESC,rowid""",
            (self.key, self.now()),
        ).fetchall()
        for row in jobs:
            j = dict(row)
            spec = json.loads(j["spec"])
            if spec.get("assignment", {}).get("name", "") in busy:
                continue
            if any(self.job(k)["state"] != "COMPLETED" for k in spec["depends"]):
                continue
            try:
                require(active(self, spec), "agent or context changed")
                require(snapshot(self.root, spec) == j["basis"], "changed files")
                require(
                    fingerprint(Path(a["adapter"])) == a["fingerprint"],
                    "changed adapter",
                )
            except (ValueError, OSError):
                self.event(j, "STALE", "input or adapter changed")
                continue
            if (
                any(
                    x["spent"] + x["reserved"] + spec["tokens"] > x["cap"]
                    for x in (a, p)
                )
                or not allowed(self, spec)
                or a["cost"] + a["held"] + spec["micro_usd"] > a["cost_cap"]
            ):
                if j["state"] != "WAITING_BUDGET":
                    self.event(j, "WAITING_BUDGET", "insufficient remaining budget")
                continue
            history = []
            for result in self.db.execute(
                "SELECT * FROM receipts WHERE root=? AND job=? AND status='DONE' ORDER BY step",
                (self.key, j["id"]),
            ):
                require(
                    result["checksum"] == digest(result["output"]), "damaged checkpoint"
                )
                history.append(result["output"])
            require(len(history) == j["step"], "missing checkpoint")
            self.adjust(spec, 1)
            self.event(
                j,
                "RUNNING",
                "reserved",
                fence=j["fence"] + 1,
                worker=uuid.uuid4().hex,
                lease=self.now() + 135,
            )
            return self.job(j["id"]), a, history

    def finish(self, j, result):
        current = self.job(j["id"])
        require(
            current["state"] == "RUNNING"
            and current["worker"] == j["worker"]
            and current["fence"] == j["fence"]
            and current["lease"] > self.now(),
            "expired worker",
        )
        spec = json.loads(j["spec"])
        status = result["status"]
        require(status in ("DONE", "QUOTA", "RETRY", "UNKNOWN"), "unexpected response")
        tokens = number(result["tokens"])
        cost = number(result["micro_usd"])
        output = result.get("output", "")
        require(
            isinstance(output, str) and len(output.encode()) <= 32768, "invalid output"
        )
        require(
            (status == "DONE" and output.strip())
            or (
                status != "DONE"
                and not output
                and not tokens
                and not cost
                and result.get("not_started") is True
            ),
            "ambiguous result",
        )
        if (
            status == "DONE"
            and "expected" in spec
            and output.strip() != spec["expected"][j["step"]].strip()
        ):
            status = "MISMATCH"
        self.record(j, status, tokens, cost, output)
        a = self.account()
        if status == "UNKNOWN":
            self.db.execute(
                "UPDATE account SET quota='UNKNOWN',reset=0,reason='provider unavailable',stopped=1 WHERE name=?",
                (a["name"],),
            )
            return self.event(
                j, "PAUSED", "quota unknown, verify provider then thaw and approve"
            )
        if status == "QUOTA":
            reset = number(result.get("reset_at", 0))
            if reset <= self.now():
                reset = 0
            if a["quota"] == "LIMITED" and (not a["reset"] or a["reset"] > self.now()):
                reset = max(reset, a["reset"]) if reset and a["reset"] else 0
            self.db.execute(
                "UPDATE account SET quota='LIMITED',reset=?,reason='provider' WHERE name=?",
                (reset, a["name"]),
            )
        if cost > spec["micro_usd"] or tokens > spec["tokens"]:
            self.db.execute("UPDATE account SET stopped=1 WHERE name=?", (a["name"],))
            return self.event(
                j, "CANCELLED", "adapter exceeded cap, review receipt and account"
            )
        if self.project()["stopped"] or a["stopped"]:
            return self.event(j, "CANCELLED", "stopped during flight, review receipt")
        if status == "MISMATCH":
            return self.event(
                j, "PAUSED", "expected output mismatch, inspect and review"
            )
        if status == "DONE":
            if a["quota"] == "LIMITED" and a["reset"] and a["reset"] <= self.now():
                self.db.execute(
                    "UPDATE account SET quota='UNKNOWN',reset=0,reason='' WHERE name=?",
                    (a["name"],),
                )
            try:
                valid = active(self, spec) and snapshot(self.root, spec) == j["basis"]
            except (ValueError, OSError):
                valid = False
            if not valid:
                return self.event(
                    j, "CANCELLED", "inputs changed during execution, discard output"
                )
            last = j["step"] + 1 == len(spec["steps"])
            return self.event(
                j,
                "COMPLETED" if last else "READY",
                "proposal saved",
                step=j["step"] + 1,
                attempts=0,
                wake=0,
            )
        count = j["attempts"] + 1
        if count >= 3:
            return self.event(j, "PAUSED", "retry ceiling", attempts=count)
        if status == "QUOTA":
            return self.event(
                j, "WAITING_QUOTA", "provider refused", wake=reset, attempts=count
            )
        return self.event(
            j, "READY", "backoff", wake=self.now() + 30 * 2**count, attempts=count
        )

    def tick(self):
        with self.tx():
            selected = self.claim()
        if not selected:
            return {"state": "IDLE"}
        j, a, history = selected
        try:
            result = self.invoke(j, a, history)
            with self.tx():
                return self.finish(j, result)
        except Exception:
            with self.tx():
                current = self.job(j["id"])
                if current["state"] == "RUNNING" and current["fence"] == j["fence"]:
                    return self.event(
                        current,
                        "NEEDS_RECONCILIATION",
                        "unknown result, check provider usage",
                    )
            return {"state": "DISCARDED"}

    def invoke(self, j, a, history):
        spec = json.loads(j["spec"])
        from ..project import skill

        files = {}
        total = 0
        for name in spec["files"]:
            path = inside(self.root, name)
            total += path.stat().st_size
            require(total <= 128000, "input too large")
            files[name] = path.read_bytes()
        hashes = {
            name: hashlib.sha256(data).hexdigest() for name, data in files.items()
        }
        hashes.setdefault(
            ".spec/project.json", fingerprint(inside(self.root, ".spec/project.json"))
        )
        guidance = skill(spec["skill"])
        require(
            digest([spec, hashes, guidance]) == j["basis"],
            "input changed while reading",
        )
        files = {name: data.decode("utf8") for name, data in files.items()}
        require(snapshot(self.root, spec) == j["basis"], "changed input")
        with self.tx():
            current = self.job(j["id"])
            account = self.account()
            if (
                current["state"] != "RUNNING"
                or current["worker"] != j["worker"]
                or not active(self, spec)
                or self.project()["stopped"]
                or account["stopped"]
                or (
                    account["quota"] == "LIMITED"
                    and (not account["reset"] or account["reset"] > self.now())
                )
            ):
                return dict(status="RETRY", not_started=True, tokens=0, micro_usd=0)
        request = dict(
            version=1,
            provider=a["provider"],
            model=spec.get("assignment", {}).get("model", a["model"]),
            session=j["worker"],
            task=j["id"],
            step=j["step"],
            basis=j["basis"],
            instruction=spec["steps"][j["step"]],
            skill=guidance,
            files=files,
            previous=[
                dict(context=r["body"], source=r["source"])
                for r in spec.get("references", [])
            ]
            + history[-2:],
            tokens=spec["tokens"],
            micro_usd=spec["micro_usd"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
            require(
                fingerprint(Path(a["adapter"])) == a["fingerprint"], "adapter changed"
            )
            output = subprocess.run(
                [a["adapter"]],
                input=json.dumps(request).encode(),
                cwd=tmp,
                env=env,
                timeout=110,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            ).stdout
            require(len(output) <= 256000, "response too large")
            return json.loads(output)
