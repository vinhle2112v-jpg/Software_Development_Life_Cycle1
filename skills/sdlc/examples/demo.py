"""Isolated simulation, never touches the current project."""

from pathlib import Path
import sys, tempfile, shutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.engine import *
from contextlib import closing


def seed(path):
    shutil.copy(D / "examples/policy.json", path)
    for actor in ["owner", "agent"]:
        l = Ledger(path, actor, "TRIP-01")
        with closing(l.db):
            for x in example_data("seed"):
                if (x["op"] in ["constitution", "profile", "policy"]) == (
                    actor == "owner"
                ):
                    l.apply(x)


def example_data(k):
    return load(D / "examples" / (k + ".json"))


def result(l, dispatch):
    l.apply(
        dict(
            op="artifact",
            id="RES",
            skill="sdlc-research",
            revision="1",
            output="research",
            source="synthetic",
            digest=sha(b"research"),
        )
    )
    l.apply(
        dict(
            op="evidence",
            id="EV",
            target="RES",
            check="spec",
            result="PASS",
            source="test",
            digest=sha(b"pass"),
        )
    )
    l.apply(dict(op="gate", id="GATE", target="RES", evidence=["EV"]))
    l.apply(dict(op="link", id="LINK", target=dispatch, other="RES", relation="result"))
    return dict(
        op="return",
        dispatch=dispatch,
        seq=2,
        inputs=example_data("dispatch")["inputs"],
        status="COMPLETED",
        domain_status="PASS",
        output="RES",
    )


def demo(path):
    seed(path)
    l = Ledger(path, "agent", "TRIP-01")
    with closing(l.db):

        def action(x):
            return run(l, example("project"), example("request"), example("adapter"), x)

        action(example_data("create"))
        response = action(example_data("dispatch"))
        print("SIMULATION", response["node"], response["governance"]["modules"])
        print(action(result(l, response["run"]["dispatch"])))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        demo(t)
