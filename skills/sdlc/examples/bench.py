"""Measure serialized bytes on fixed synthetic data, without calling a model."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import optimize as opt

data = dict(
    source="synthetic",
    sections=[
        dict(id=str(i), text=("Section " + str(i) + " content. ") * 100)
        for i in range(40)
    ],
    selected=["12"],
    budget=100000,
)
sizes = {
    name: len(opt.raw(opt.compress(dict(data, level=i))))
    for i, name in enumerate(["metadata", "summary", "selected", "full"])
}
print(
    json.dumps(dict(unit="UTF-8 bytes", sections=40, selected=1, sizes=sizes), indent=2)
)
