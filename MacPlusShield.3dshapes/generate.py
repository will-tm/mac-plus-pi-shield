"""Build the STEP models KiCad's library lacks. Run with CadQuery 2.x:

    python generate.py

Origins match the footprints (pin 1 or pad centre); KiCad's model Y axis
points opposite to the footprint's, so footprint Y values are negated.
Dimensions are nominal, for rendering and enclosure checks only.
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent
GOLD = cq.Color(0.86, 0.74, 0.39)
TIN = cq.Color(0.82, 0.82, 0.84)
NYLON = cq.Color(0.94, 0.93, 0.88)
TAN = cq.Color(0.80, 0.62, 0.30)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def kk396_1x11_pin2_removed():
    # Footprint body: x -1.91..41.51, y -5.11..3.895, ramp to y 4.9.
    # Model Y = -footprint Y.
    pitch = 3.96
    housing = (
        box(-1.91, 41.51, -3.895, 5.11, 0, 3.0)                 # base
        .union(box(-1.91, 41.51, -3.895, -2.3, 0, 12.0))        # rear wall
        .union(box(-0.005, 39.605, -4.9, -3.895, 4.0, 10.5))    # friction ramp
        .union(box(-1.91, -1.0, -3.895, 5.11, 0, 12.0))         # end walls
        .union(box(40.6, 41.51, -3.895, 5.11, 0, 12.0))
    )
    pins = None
    for n in range(11):
        if n == 1:
            continue
        p = box(n * pitch - 0.57, n * pitch + 0.57, -0.57, 0.57, -3.5, 14.5)
        pins = p if pins is None else pins.union(p)
    a = cq.Assembly()
    a.add(housing, name="housing", color=NYLON)
    a.add(pins, name="pins", color=TIN)
    return a


def fuse_1812():
    l, w, h, t = 4.5, 3.2, 1.0, 0.5
    a = cq.Assembly()
    a.add(box(-l / 2 + t, l / 2 - t, -w / 2, w / 2, 0, h), name="body", color=TAN)
    a.add(box(-l / 2, -l / 2 + t, -w / 2, w / 2, 0, h).union(
        box(l / 2 - t, l / 2, -w / 2, w / 2, 0, h)), name="terminals", color=TIN)
    return a


def keystone_5015():
    # Bent strip, 3.4 x 1.6 footprint, loop 1.5 high, 0.2 thick.
    l, w, h, th, foot = 3.4, 1.6, 1.5, 0.2, 0.7
    strip = (
        box(-l / 2, -l / 2 + foot, -w / 2, w / 2, 0, th)
        .union(box(l / 2 - foot, l / 2, -w / 2, w / 2, 0, th))
        .union(box(-l / 2 + foot - th, -l / 2 + foot, -w / 2, w / 2, 0, h))
        .union(box(l / 2 - foot, l / 2 - foot + th, -w / 2, w / 2, 0, h))
        .union(box(-l / 2 + foot - th, l / 2 - foot + th, -w / 2, w / 2, h - th, h))
    )
    a = cq.Assembly()
    a.add(strip, name="strip", color=GOLD)
    return a


for name, build in {
    "Molex_KK-396_1x11_P3.96mm_Vertical_Pin2Removed": kk396_1x11_pin2_removed,
    "Fuse_1812_4532Metric": fuse_1812,
    "TestPoint_Keystone_5015_Micro_Mini": keystone_5015,
}.items():
    build().export(str(OUT / f"{name}.step"))
