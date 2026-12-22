"""Execute only locally trusted SDLC source trees. This runner imports and tests code."""

from pathlib import Path
import run, argparse

p = argparse.ArgumentParser()
p.add_argument("source", type=Path)
p.add_argument("output", type=Path)
args = p.parse_args()
run.verify(not args.output.exists(), "choose new output")
run.activate(args.source)
x = run.run_all()
run.archive(args.output, x)
print(x["stats"], x["regression"]["status"], x["acceptance"])
