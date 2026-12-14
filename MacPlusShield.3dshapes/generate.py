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
    # Molex SDA-41791, 26-60-4110. The rear lock splits between circuits 6 and 7.
    positions = [(n * 3.96, 0) for n in range(11)]
    housing = (
        box(-1.91, 41.51, -1.78, 5.11, 0, 3.30)
        .cut(box(-2, 42, -1.78, 3.58, 0, 0.8))
        .cut(box(-2, 42, 4.61, 5.11, 1.3, 2.4))
    )
    lock = (
        cq.Workplane("YZ")
        .moveTo(-1.78, 0).lineTo(-2.9, 0)
        .threePointArc((-4.31, 0.59), (-4.90, 2.0))
        .lineTo(-4.90, 11.33).lineTo(-4.10, 11.33).lineTo(-2.68, 9.1)
        .threePointArc((-2.41, 8.2), (-2.96, 6.98))
        .lineTo(-3.55, 6.47).threePointArc((-3.96, 5.98), (-4.10, 5.35))
        .lineTo(-4.10, 2.55).threePointArc((-3.6, 1.99), (-3.05, 2.14))
        .lineTo(-1.78, 3.30).close().extrude(39.60)
        .cut(box(21.30, 22.26, -5, -1.78, 0, 12))
    )
    housing = housing.union(lock)
    for x, _ in positions:
        housing = housing.cut(box(x - 1.32, x + 1.32, 3.58, 5.11, 0, 0.8))

    # The empty bore remains when pin 2 is pulled for the harness key.
    bores = cq.Workplane().pushPoints(positions).rect(1.14, 1.14).extrude(3.30)
    pins = (
        cq.Workplane(origin=(0, 0, -3.56))
        .pushPoints(positions[:1] + positions[2:]).rect(1.14, 1.14).extrude(18.29)
        .faces(">Z or <Z").edges().chamfer(0.75, 0.32)
    )
    a = cq.Assembly()
    a.add(housing.cut(bores), name="housing", color=NYLON)
    a.add(pins, name="pins", color=TIN)
    return a


def udfn2020_6_type_f():
    # Diodes U-DFN2020-6 Type F has separate drain and source lands.
    leads = (
        cq.Workplane()
        .pushPoints([(x, y) for x in (-0.8625, 0.8625) for y in (-0.65, 0, 0.65)])
        .rect(0.275, 0.30).extrude(0.15)
        .union(box(-0.575, 0.575, -0.15, 0.80, 0, 0.15))
        .union(box(-0.35, 0.35, -0.89, -0.51, 0, 0.15))
    )
    body = box(-1, 1, -1, 1, 0.03, 0.60).cut(leads)
    dot = cq.Workplane(origin=(-0.65, 0.65, 0.58)).circle(0.12).extrude(0.02)
    a = cq.Assembly()
    a.add(body.cut(dot), name="body", color=cq.Color(0.10, 0.10, 0.11))
    a.add(leads, name="terminals", color=TIN)
    a.add(dot, name="pin1", color=cq.Color(0.7, 0.7, 0.7))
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
    "Diodes_UDFN2020-6_Type-F": udfn2020_6_type_f,
    "Fuse_1812_4532Metric": fuse_1812,
    "TestPoint_Keystone_5015_Micro_Mini": keystone_5015,
}.items():
    build().export(str(OUT / f"{name}.step"))
