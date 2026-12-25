"""Run trusted, local upstream test subsets. Requires the sdlc CLI on PATH.
Never uploads code or runs a hosted model. Results go to stdout.
"""

import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def run(root, *args, stdin=None, env=None):
    result = subprocess.run(
        args,
        cwd=root,
        input=stdin,
        text=True,
        capture_output=True,
        timeout=120,
        env=env,
        encoding="utf-8",
    )
    ensure(result.returncode == 0, result.stderr[-600:] + result.stdout[-500:])
    return result.stdout


def rpc(i, method, params):
    return (
        json.dumps(
            dict(jsonrpc="2.0", id=i, method=method, params=params), ensure_ascii=False
        )
        + "\n"
    )


def pilot(root, tests):
    head = run(root, "git", "rev-parse", "HEAD").strip()
    ensure(not run(root, "git", "status", "--porcelain", "-uno"), "tracked changes")
    doctor = json.loads(run(root, "sdlc", "doctor", "--project"))
    ensure(
        doctor["health"] == "OK"
        and doctor["installation"]["installed"]
        and doctor["version"] == "44.47.0",
        "installation",
    )
    actions = [
        "Hãy giải thích kiến trúc hiện tại",
        "Chạy test",
        "Tạm dừng và lưu trạng thái",
    ]
    messages = rpc(1, "initialize", {"protocolVersion": "2025-06-18"}) + rpc(
        2, "tools/list", {}
    )
    for i, prompt in enumerate(actions, 3):
        messages += rpc(
            i, "tools/call", dict(name="sdlc_get_workflow", arguments=dict(text=prompt))
        )
    output = run(root, "sdlc", "mcp", stdin=messages)
    results = [json.loads(s)["result"] for s in output.splitlines()]
    ensure(results[0]["serverInfo"]["version"] == doctor["version"], "wrong MCP")
    ensure(
        "sdlc_get_workflow" in [v["name"] for v in results[1]["tools"]],
        "workflow missing",
    )
    routes = []
    for row in results[2:]:
        data = json.loads(row["content"][0]["text"])
        ensure(
            not row["isError"] and data["action"] == "PREVIEW", "unexpected execution"
        )
        routes.append(data["analysis"]["primary"])
    ensure(routes == ["read", "test", "pause"], "routing")
    token_rows = json.loads(
        run(
            root,
            "node",
            str(Path(__file__).resolve().with_name("measure.cjs")),
            stdin=json.dumps([dict(text=s) for s in (messages, output)]),
        )
    )
    env = dict(os.environ, PYTHONPATH="src", PYTHONDONTWRITEBYTECODE="1")
    for k in ("NO_PROXY", "no_proxy"):
        env.pop(k, None)
    start = time.monotonic()
    log = run(
        root,
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-o",
        "addopts=",
        "-p",
        "no:cacheprovider",
        *tests,
        env=env,
    )
    elapsed = round(time.monotonic() - start, 3)
    counts = {
        k: int(n)
        for n, k in re.findall(
            r"(\d+) (passed|skipped|warnings?)", log.splitlines()[-1]
        )
    }
    ensure(
        counts.get("passed", 0) > 0
        and not run(root, "git", "status", "--porcelain", "-uno"),
        "test evidence",
    )
    return dict(
        commit=head,
        tests=tests,
        version=doctor["version"],
        health=doctor["health"],
        routes=routes,
        testsElapsedSeconds=elapsed,
        counts=counts,
        logSHA256=hashlib.sha256(log.encode()).hexdigest(),
        mcpTokensO200kBase=dict(
            request=token_rows[0]["tokens"], response=token_rows[1]["tokens"]
        ),
        trackedDiff=False,
        providerUsage=None,
        billedUSD=None,
        acceptance="PENDING",
    )


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    print(json.dumps(pilot(Path(sys.argv[1]).resolve(), sys.argv[2:]), indent=2))
