"""Export the sample STLs the mocked runs serve. Run once, offline, no LLM:

uv run python printino/backend/scripts/make_fixture.py
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent.parent / "fixtures"


def spacer():
    return cq.Workplane("XY").circle(9).circle(4.1).extrude(12)


def washer():
    return cq.Workplane("XY").circle(10).circle(4.25).extrude(2)


def cable_clip():
    base = cq.Workplane("XY").box(25, 20, 3).faces(">Z").workplane().hole(4)
    loop = cq.Workplane("XZ").center(6, 3 + 5).circle(5).circle(3).extrude(4, both=True)
    return base.union(loop)


def storage_box():
    return cq.Workplane("XY").box(80, 60, 40).faces(">Z").shell(-2)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for build in (spacer, washer, cable_clip, storage_box):
        path = OUT / f"{build.__name__}.stl"
        cq.exporters.export(build(), str(path))
        print(path.name, path.stat().st_size)
