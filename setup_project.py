"""Install the bundled wheel into an isolated environment and onboard one project."""

import argparse, json, os, subprocess, venv
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument(
        "--env",
        type=Path,
        required=True,
        help="New virtual environment outside the project",
    )
    parser.add_argument("--agent", choices=["codex", "claude-code"], default=None)
    parser.add_argument("--scope", default="LOCAL")
    parser.add_argument(
        "--apply", action="store_true", help="Default only prints the plan"
    )
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    env = args.env.resolve()
    here = Path(__file__).resolve().parent
    if (
        not root.is_dir()
        or root == here
        or env.exists()
        or env.is_relative_to(root)
        or env.is_relative_to(here)
    ):
        parser.error(
            "Choose a separate target project and a new environment outside both repositories"
        )
    wheel = here / "dist/sdlc_framework_local-44.47.0-py3-none-any.whl"
    if not wheel.is_file():
        parser.error("Missing wheel. Run python3 build_local.py")
    entry = env / ("Scripts/sdlc.exe" if os.name == "nt" else "bin/sdlc")
    python = entry.with_name("python.exe" if os.name == "nt" else "python")
    print(
        json.dumps(
            dict(
                project=str(root),
                tool=str(entry),
                agent=args.agent,
                scope=args.scope,
                apply=args.apply,
            )
        ),
        flush=True,
    )
    if not args.apply:
        return
    venv.create(env, with_pip=True)
    subprocess.run(
        [python, "-m", "pip", "install", "--no-index", "--no-deps", wheel], check=True
    )

    def call(*args):
        return subprocess.check_output([entry, "--root", root, *args], text=True, encoding="utf-8")

    op = "update" if (root / ".sdlc/installation.json").exists() else "install"
    opts = (
        (["--agent", args.agent] if args.agent else [])
        if op == "update"
        else ["--agent", args.agent or "codex", "--mode", "minimal"]
    )
    call(op, *opts, "--dry-run")
    call("onboard", args.scope)
    call(op, *opts)
    report = json.loads(call("doctor", "--project"))
    print(
        json.dumps(
            dict(
                version=report["version"],
                health=report["health"],
                executable=str(entry),
                operation=op,
            )
        )
    )


if __name__ == "__main__":
    main()
