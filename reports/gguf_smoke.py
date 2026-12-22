import os, sys, tempfile, json, subprocess, pathlib
from pathlib import Path

base = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    app = t / "lab"
    app.mkdir()
    os.environ["SDLC_STATE_DIR"] = str(t / "db")
    adapter = t / "run"
    adapter.write_text(
        "#!" + sys.executable + "\n" + Path("examples/supervisor/gguf.py").read_text()
    )
    adapter.chmod(0o700)
    (t / "model.gguf").symlink_to(base)

    def run(*args):
        return json.loads(subprocess.check_output(["sdlc", "--root", app, *args]))

    run("onboard", "LAB")
    (app / "sample.py").write_text("def double(n):\n    return n + n\n")
    (t / "account").write_text(
        json.dumps(
            dict(
                account="LOCAL",
                adapter=str(adapter),
                provider="gguf",
                model="qwen2.5-0.5b-q4",
                tokens=20000,
                micro_usd=0,
            )
        )
    )
    run("ai", "init", t / "account", "20000")
    (t / "task").write_text(
        json.dumps(
            dict(
                id="CHECK",
                expected=["14"],
                steps=[
                    "For the attached Python code, give only the integer result of double(7)."
                ],
                skill="sdlc-code-review",
                priority=1,
                files=["sample.py"],
                depends=[],
                tokens=8192,
                micro_usd=0,
            )
        )
    )
    pin = run("ai", "add", t / "task")
    run("ai", "approve", "CHECK", pin["basis"])
    result = run("ai", "tick")
    print(result)
    rows = run("ai", "output", "CHECK")
    for row in rows:
        print({k: row[k] for k in ("status", "tokens", "output")})
    if result["state"] != "COMPLETED" or rows[-1]["output"].strip() != "14":
        raise SystemExit(1)
