"""Poll the configured Codex read-only endpoint without starting inference."""

import json, os, subprocess, tempfile
from pathlib import Path
from .store import require, fingerprint, number
from .control import log


def poll(s, force=False):
    with s.tx():
        a = s.account()
        require(a["provider"] == "codex", "codex adapter only")
        if a["stopped"] or s.project()["stopped"]:
            return dict(status="STOPPED")
        due = s.one(
            "SELECT coalesce(max(at),0) AS last FROM events WHERE reason=?",
            "poll " + a["name"],
        )["last"]
        if not force and s.now() - due < 300:
            return dict(status="DEFERRED")
        log(s, "poll " + a["name"])
    require(fingerprint(Path(a["adapter"])) == a["fingerprint"], "adapter changed")
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.check_output(
            [a["adapter"], "--quota"],
            timeout=22,
            cwd=tmp,
            env={"PATH": os.environ.get("PATH", os.defpath)},
            stderr=subprocess.DEVNULL,
        )
    data = json.loads(out)
    state = data["status"]
    require(state in ("AVAILABLE", "LIMITED", "UNKNOWN"), "invalid quota")
    reset = number(data["reset_at"])
    with s.tx():
        current = s.account()
        require(
            all(
                current[k] == a[k]
                for k in ("quota", "reset", "reason", "stopped", "fingerprint")
            ),
            "quota changed during poll",
        )
        if (
            a["reason"] != "operator"
            or a["quota"] != "LIMITED"
            or (a["reset"] and a["reset"] <= s.now())
        ):
            if state == "UNKNOWN":
                # Keep any stronger, known limit. Codex also checks before every generation.
                if a["quota"] != "LIMITED":
                    s.db.execute(
                        "UPDATE account SET quota='UNKNOWN',reset=0,reason='probe' WHERE name=?",
                        (a["name"],),
                    )
            else:
                if state == "AVAILABLE":
                    reset = 0
                s.db.execute(
                    "UPDATE account SET quota=?,reset=?,reason='probe' WHERE name=?",
                    (state, reset, a["name"]),
                )
                if state == "AVAILABLE":
                    s.db.execute(
                        "UPDATE job SET wake=0 WHERE state='WAITING_QUOTA' AND root IN (SELECT root FROM project WHERE account=?)",
                        (a["name"],),
                    )
        log(s, "quota observation " + state)
    return data
