"""Standalone bootstrap also installed as the sdlc console script."""

import sys
from pathlib import Path


def main():
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent / "skills/sdlc"))
    from bridge.cli import entry

    return entry()


if __name__ == "__main__":
    sys.exit(main())
