import sys, tempfile, shutil
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "shared/governance-contract"))
from govern import Ledger, OPS, C, load


def demo(root):
    shutil.copy(D / "policy.json", root)
    a, h = [Ledger(root, s, "TRIP-01") for s in ["agent", "owner"]]
    try:
        for x in load(D / "events.json"):
            (h if C[OPS[x["op"]][0]]["authority"] == "human" else a).apply(x)
        print("SIMULATION", a.query("status", "W"), a.query("metrics"))
    finally:
        a.db.close()
        h.db.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        demo(d)
