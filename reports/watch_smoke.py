from pathlib import Path
import os, sys, json, tempfile, subprocess, time

with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    os.environ["SDLC_STATE_DIR"] = str(t / "db")
    exe = "sdlc"
    root = t / "product"
    root.mkdir()
    (root / "README.md").write_text("test")

    def cmd(*args):
        return [exe, "--root", root, "ai", *args]

    def run(*args):
        return json.loads(subprocess.check_output(cmd(*args)))

    subprocess.check_output([exe, "--root", root, "onboard", "LOCAL"])
    adapter = t / "adapter"
    adapter.write_text("""#!/usr/bin/env python3
import json,sys,time
from pathlib import Path
f=Path(__file__).with_suffix(".counter")
q=json.load(sys.stdin)
if not f.exists():
 f.write_text("1")
 print(json.dumps(dict(status="QUOTA",tokens=0,micro_usd=0,not_started=True,reset_at=int(time.time())+4)))
else:
 f.write_text(str(1+int(f.read_text())))
 print(json.dumps(dict(status="DONE",tokens=20,micro_usd=0,output="step "+str(q["step"]))))
""")
    adapter.chmod(0o700)
    cfg = t / "cfg"
    cfg.write_text(
        json.dumps(
            dict(
                account="sim",
                provider="mock",
                model="demo",
                tokens=90000,
                micro_usd=0,
                adapter=str(adapter),
            )
        )
    )
    run("init", cfg, "80000")
    pin = run("add", "examples/supervisor/task.json")
    run("approve", pin["task"], pin["basis"])
    p = subprocess.Popen(cmd("watch", "1"), stdout=subprocess.PIPE, text=True)
    try:
        row = json.loads(p.stdout.readline())
        assert row["state"] == "WAITING_QUOTA", row
    finally:
        p.kill()
        p.wait()
    p = subprocess.Popen(cmd("watch", "1"), stdout=subprocess.PIPE, text=True)
    try:
        for i in range(16):
            time.sleep(0.5)
            info = run("status")
            if info["completed"] == 1:
                break
        assert info["completed"] == 1 and info["account"]["spent"] == 40, info
        assert adapter.with_suffix(".counter").read_text() == "3"
        run("stop")
        p.wait(5)
        print([i["after"] for i in reversed(run("history"))], info["account"]["spent"])
    finally:
        p.kill()
        p.wait()
