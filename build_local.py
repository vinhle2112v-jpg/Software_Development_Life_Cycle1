"""Offline PEP 517 wheel backend. No network or build dependency."""

import base64, hashlib, zipfile, sys, csv, io
from pathlib import Path

NAME = "sdlc_framework_local-44.47.0"


def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    root = Path(__file__).resolve().parent
    file = NAME + "-py3-none-any.whl"
    info = NAME + ".dist-info/"
    rows = []
    with zipfile.ZipFile(Path(wheel_directory) / file, "w", zipfile.ZIP_DEFLATED) as z:

        def add(name, v):
            data = v.encode() if type(v) == str else v
            rows.append(
                [
                    name,
                    "sha256="
                    + base64.urlsafe_b64encode(hashlib.sha256(data).digest())
                    .decode()
                    .rstrip("="),
                    str(len(data)),
                ]
            )
            z.writestr(name, data)

        add("sdlc_framework/__init__.py", "")
        for p in sorted(root.rglob("*")):
            path = p.relative_to(root)
            if (
                path.parts[0]
                not in (
                    "skills",
                    "plugins",
                    "automation",
                    "simulation",
                    "audit",
                    "tests",
                    "shared",
                    "engineering",
                    "integration",
                    "manifest.json",
                    "registry.yaml",
                    "launch.py",
                    "README.md",
                    "examples",
                    "phase-1-2.md",
                    "phase-1-3.md",
                )
                or "__pycache__" in path.parts
                or not p.is_file()
            ):
                continue
            if p.is_symlink() or p.resolve() != p:
                raise ValueError("symlink in wheel")
            add("sdlc_framework/" + path.as_posix(), p.read_bytes())
        add(
            info + "METADATA",
            "Metadata-Version: 2.1\nName: sdlc-framework-local\nVersion: 44.47.0\nRequires-Python: >=3.10\n\n",
        )
        add(
            info + "WHEEL",
            "Wheel-Version: 1.0\nGenerator: sdlc-local\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        add(
            info + "entry_points.txt",
            "[console_scripts]\nsdlc = sdlc_framework.launch:main\n",
        )
        buf = io.StringIO()
        csv.writer(buf).writerows(rows + [[info + "RECORD", "", ""]])
        z.writestr(info + "RECORD", buf.getvalue())
    return file


if __name__ == "__main__":
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    dest.mkdir(exist_ok=True, parents=True)
    print(build_wheel(dest))
