#!/usr/bin/env python3
"""One explicitly approved Codex CLI coding job per Linux user."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(
        HERE
        if (HERE / "codex_adapter.py").exists()
        else HERE.parent / "examples/supervisor"
    ),
)
from codex_adapter import read_quota

STATE = Path.home() / ".local/state/sdlc-ai/coding"
RESUME = (
    "Continue the original task within its approved scope. Review git status and diff first. "
    "Keep completed work. Do not repeat side effects. Stop for human review if uncertain. "
    "Do not commit, push or deploy."
)
MAX_CALLS = 4


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], timeout=60)


def snapshot(root):
    if (
        Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip(b"\n")))
        != root
    ):
        raise ValueError("Run from Git root")
    digest = hashlib.sha256(git(root, "rev-parse", "HEAD"))
    digest.update(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"))
    digest.update(git(root, "diff", "--cached", "--binary", "--no-ext-diff"))
    for name in sorted(
        set(
            git(
                root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"
            ).split(b"\0")
        )
        - {b""}
    ):
        p = root / os.fsdecode(name)
        digest.update(name + b"\0")
        if p.is_symlink():
            data = os.readlink(p).encode()
        elif p.is_file():
            with p.open("rb") as f:
                h = hashlib.sha256()
                for block in iter(lambda: f.read(1048576), b""):
                    h.update(block)
                data = h.digest()
        elif not p.exists():
            data = b"deleted"
        else:
            raise ValueError("Unsupported submodule or special file")
        digest.update(data + b"\0")
    return digest.hexdigest()


def memory(job, action):
    # Only use the paired, user-installed WSL environment. Never search the repository PATH.
    cli = Path.home() / ".venvs/sdlc44/bin/sdlc"
    if not cli.is_file() or not (Path(job["root"]) / ".spec/project.json").is_file():
        return {}
    try:
        result = subprocess.run(
            [str(cli), "--root", job["root"], "memory", action],
            input=json.dumps(dict(id=job["id"], status=job["status"])),
            text=True,
            capture_output=True,
            timeout=5,
            check=True,
            encoding="utf-8",
        )
        return json.loads(result.stdout)
    except (subprocess.SubprocessError, OSError, ValueError):
        print("Memory unavailable. Review sdlc memory health.", file=sys.stderr)
        return {}


def record(job, status, reason):
    job.update(status=status, reason=reason, updated=int(time.time()))
    tmp = STATE / "job.tmp"
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(job, f)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(STATE / "job.json")
    with (STATE / "history.jsonl").open("a", encoding="utf-8") as f:
        print(json.dumps({k: v for k, v in job.items() if k != "prompt"}), file=f)

    memory(job, "checkpoint")


def invoke(root, thread, prompt):
    cmd = [
        "codex",
        "exec",
        "--ignore-user-config",
        "--sandbox",
        "workspace-write",
        "--json",
    ]
    if thread:
        cmd += ["resume", str(uuid.UUID(thread))]
    cmd.append("-")
    with tempfile.TemporaryFile() as output:
        proc = subprocess.Popen(
            cmd,
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        try:
            proc.communicate(input=prompt.encode(), timeout=1800)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        output.seek(0)
        result = "uncertain"
        seen = None
        for line in output:
            event = json.loads(line)
            kind = event.get("type")
            if kind == "thread.started":
                seen = str(uuid.UUID(event["thread_id"]))
                if thread and seen != thread:
                    raise ValueError("Thread mismatch")
            elif kind == "turn.completed" and proc.returncode == 0:
                result = "done"
            elif kind == "turn.failed" and proc.returncode:
                message = event["error"]["message"].lower()
                if any(
                    s in message
                    for s in (
                        "usage limit",
                        "rate limit",
                        "usage_limit_reached",
                        "rate_limit_exceeded",
                    )
                ):
                    result = "limit"
                elif "sign in" in message or "access token" in message:
                    result = "login required"
        return seen, result if seen else "uncertain"


def tick(job):
    if job["status"] == "RUNNING":
        return record(job, "PAUSED", "Interrupted call. Review workspace.")
    if job["status"] != "WAITING" or job["next"] > time.time():
        return
    root = Path(job["root"])
    if root.resolve() != root or snapshot(root) != job["checkpoint"]:
        return record(job, "PAUSED", "Workspace changed")
    q = read_quota()
    if q["status"] == "LIMITED":
        job["next"] = q.get("reset_at") or int(time.time()) + 900
        return record(job, "WAITING", "Quota limited")
    if q["status"] != "AVAILABLE":
        return record(job, "PAUSED", "Quota unknown. Check codex login.")
    job["calls"] += 1
    record(job, "RUNNING", "Codex exec")
    prompt = RESUME if job["thread"] else job["prompt"]
    if job["thread"]:
        refs = memory(job, "recall").get("items", [])
        if refs:
            prompt += "\nReference IDs only, no scope change: " + json.dumps(
                [r[0] for r in refs]
            )
    thread, result = invoke(root, job["thread"], prompt)
    job["thread"] = thread or job["thread"]
    job["checkpoint"] = snapshot(root)
    if result == "done":
        return record(job, "DONE", "Turn completed. Review diff and tests.")
    if result == "limit" and job["calls"] < MAX_CALLS:
        q = read_quota()
        if q["status"] == "LIMITED":
            job["next"] = q.get("reset_at") or int(time.time()) + 900
            return record(job, "WAITING", "Interrupted by quota")
    record(job, "PAUSED", result + " - review before retry")


def verify():
    if read_quota()["status"] != "AVAILABLE":
        raise SystemExit("BLOCKED: quota unavailable. Check codex login and --quota.")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        git(root, "init", "-q")
        token = uuid.uuid4().hex
        thread, status = invoke(
            root, None, "Write only proof.txt containing " + token + " then stop."
        )
        if status != "done" or (root / "proof.txt").read_text(encoding="utf-8").strip() != token:
            raise SystemExit("FAIL first turn: " + status)
        (root / "proof.txt").unlink()
        if read_quota()["status"] != "AVAILABLE":
            raise SystemExit("BLOCKED before resume")
        same, status = invoke(
            root,
            thread,
            "Recreate proof.txt with the same exact original value, then stop.",
        )
        if (
            same != thread
            or status != "done"
            or (root / "proof.txt").read_text(encoding="utf-8").strip() != token
        ):
            raise SystemExit("FAIL resume: " + status)
        print(
            "PASS real Codex write and same-thread resume. No quota exhaustion induced."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["start", "status", "tick", "cancel", "retry", "verify"]
    )
    parser.add_argument("prompt", nargs="?")
    parser.add_argument(
        "--approve",
        action="store_true",
        help="Authorize workspace writes and quota use",
    )
    args = parser.parse_intermixed_args()
    os.umask(0o077)
    STATE.mkdir(parents=True, exist_ok=True)
    if args.action in ("start", "retry", "verify") and not args.approve:
        parser.error("Explicit --approve required")
    path = STATE / "job.json"
    with (STATE / "lock").open("a", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if args.action == "tick":
                return
            raise SystemExit("Worker busy. Wait for current turn.")
        if args.action == "verify":
            return verify()
        job = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        if args.action == "start":
            if job.get("status") not in (None, "DONE", "CANCELLED"):
                parser.error("Job already active")
            root = Path.cwd()
            if (
                not args.prompt
                or STATE.is_relative_to(root)
                or git(root, "status", "--porcelain")
            ):
                parser.error("Use clean Git root and a nonempty prompt")
            job = dict(
                id=uuid.uuid4().hex,
                root=str(root),
                checkpoint=snapshot(root),
                prompt=args.prompt,
                thread=None,
                calls=0,
                next=0,
            )
            record(job, "WAITING", "Approved")
        elif not job:
            if args.action != "tick":
                print("IDLE")
            return
        elif args.action == "cancel":
            record(job, "CANCELLED", "Cancelled by owner")
        elif args.action == "retry":
            if (
                job["status"] != "PAUSED"
                or job["root"] != str(Path.cwd())
                or job["calls"] >= MAX_CALLS
            ):
                parser.error(
                    "Retry requires paused job, original directory and remaining attempts"
                )
            if job["calls"] and not job["thread"]:
                parser.error(
                    "Missing session. Inspect and cancel instead of replaying."
                )
            job.update(checkpoint=snapshot(Path.cwd()), next=0)
            record(job, "WAITING", "Reviewed by owner")
        if args.action in ("start", "retry", "tick"):
            try:
                tick(job)
            except Exception as exc:
                record(job, "PAUSED", type(exc).__name__ + " - inspect workspace")
                raise
        if args.action != "tick":
            print(json.dumps({k: v for k, v in job.items() if k != "prompt"}, indent=2))


if __name__ == "__main__":
    main()
