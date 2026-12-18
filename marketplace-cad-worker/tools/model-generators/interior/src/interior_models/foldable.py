"""Geometry of the wall-folding table (tipo=abatible) and of the electronic accessories. Millimetres, +Z up.

Same frame as furniture.py: origin on the floor at the centre of the footprint, the user on the -Y side and
the wall on the +Y side. The table is drawn open (top horizontal at 740 mm). The top turns about a hinge line
fixed to the wall panel; two folding arms and two gas dampers carry it.
"""

from __future__ import annotations

import math

from build123d import Box, Cylinder, Part, Pos, Rot

from .furniture import DESK_HEIGHT, FRONT_THICKNESS, TOP_THICKNESS, UNDER_TOP, WALL, DrawerParts
from .prims import block, round_vertical_edges

PANEL_THICKNESS = 18.0
PANEL_Z = (560.0, 1180.0)
ARM_WIDTH = 40.0
ARM_THICKNESS = 12.0
DAMPER_RADIUS = 10.0
HINGE_Z = UNDER_TOP + TOP_THICKNESS / 2  # hinge axis at the middle of the top thickness


def wall_face(depth: float) -> float:
    """Y of the face of the wall panel that the user sees."""
    return depth / 2 - PANEL_THICKNESS


def wall_panel(width: float, depth: float) -> Part:
    return block(-width / 2, width / 2, wall_face(depth), depth / 2, PANEL_Z[0], PANEL_Z[1])


def folding_top(width: float, depth: float) -> Part:
    top = block(-width / 2, width / 2, -depth / 2, wall_face(depth) - 3.0, UNDER_TOP, DESK_HEIGHT)
    return round_vertical_edges(top, 15.0)


def hinges(width: float, depth: float) -> list[Part]:
    """Two industrial hinges (knuckle plus a leaf on the panel and a leaf on the top)."""
    yh = wall_face(depth)
    out: list[Part] = []
    for sign in (-1, 1):
        x = sign * (width / 2 - 120.0)
        knuckle = Pos(x, yh - 6.0, HINGE_Z) * Rot(Y=90) * Cylinder(8.0, 70.0)
        panel_leaf = block(x - 35.0, x + 35.0, yh - 3.0, yh, HINGE_Z - 30.0, HINGE_Z + 30.0)
        top_leaf = block(x - 35.0, x + 35.0, yh - 60.0, yh - 3.0, DESK_HEIGHT, DESK_HEIGHT + 3.0)
        out.append(knuckle + panel_leaf + top_leaf)
    return out


def _bar(x: float, p0: tuple[float, float], p1: tuple[float, float], size: tuple[float, float]) -> Part:
    """Flat bar of section `size` (X, Z) between two points (y, z) of the plane X = x."""
    dy, dz = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dy, dz)
    angle = math.degrees(math.atan2(dz, dy))
    return Pos(x, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2) * Rot(X=angle) * Box(size[0], length, size[1])


def arms(width: float, depth: float) -> list[Part]:
    """Two folding support arms from the lower part of the panel to the underside of the top."""
    yh = wall_face(depth)
    out: list[Part] = []
    for sign in (-1, 1):
        x = sign * (width / 2 - 80.0)
        out.append(_bar(x, (yh - 4.0, 600.0), (-depth / 2 + 110.0, UNDER_TOP - 6.0), (ARM_WIDTH, ARM_THICKNESS)))
    return out


def dampers(width: float, depth: float) -> list[Part]:
    """Two gas dampers (cylinders) between the panel and the underside of the top."""
    yh = wall_face(depth)
    out: list[Part] = []
    for sign in (-1, 1):
        x = sign * (width / 2 - 170.0)
        y0, z0 = yh - 6.0, 640.0
        y1, z1 = -depth / 2 + 300.0, UNDER_TOP - 4.0
        dy, dz = y1 - y0, z1 - z0
        length = math.hypot(dy, dz)
        angle = math.degrees(math.atan2(dz, dy)) - 90.0
        out.append(Pos(x, (y0 + y1) / 2, (z0 + z1) / 2) * Rot(X=angle) * Cylinder(DAMPER_RADIUS, length))
    return out


def wall_drawer(width: float, depth: float) -> DrawerParts:
    """Small drawer unit hung from the wall panel under the top, at the centre."""
    yh = wall_face(depth)
    x0, x1 = -150.0, 150.0
    y1 = yh
    y0 = max(yh - 350.0, -depth / 2 + 120.0)
    z0, z1 = UNDER_TOP - 170.0, UNDER_TOP - 2.0
    outer = block(x0, x1, y0, y1, z0, z1)
    cavity = block(x0 + WALL, x1 - WALL, y0 - 1.0, y1 - WALL, z0 + WALL, z1 - WALL)
    carcass = outer - cavity
    front = block(x0, x1, y0 - FRONT_THICKNESS, y0, z0 + 10.0, z1 - 10.0)
    bx0, bx1 = x0 + WALL + 4.0, x1 - WALL - 4.0
    bz0 = z0 + WALL + 4.0
    box_outer = block(bx0, bx1, y0, y1 - WALL - 20.0, bz0, bz0 + 110.0)
    box_inner = block(bx0 + 12.0, bx1 - 12.0, y0 + 12.0, y1 - WALL - 32.0, bz0 + 12.0, bz0 + 111.0)
    box = box_outer - box_inner
    zm = (z0 + z1) / 2
    handle = block(-60.0, 60.0, y0 - FRONT_THICKNESS - 12.0, y0 - FRONT_THICKNESS, zm - 7.0, zm + 7.0)
    return DrawerParts(carcass, front, box, handle)


# ---------------------------------------------------------------- electronic accessories (both types)
def led_strip(width: float, depth: float, folding: bool) -> Part:
    """Low-power LED strip: under the front edge of the desk top, or on the wall panel above the folding top."""
    if folding:
        yh = wall_face(depth)
        return block(-width / 2 + 80.0, width / 2 - 80.0, yh - 5.0, yh, 940.0, 956.0)
    return block(-width / 2 + 60.0, width / 2 - 60.0, -depth / 2 + 40.0, -depth / 2 + 60.0, UNDER_TOP - 8.0, UNDER_TOP)


def usb_port(width: float, depth: float, folding: bool) -> Part:
    """Recessed USB-C charging module (a flat plate seen on the surface)."""
    if folding:
        yh = wall_face(depth)
        return block(width / 2 - 140.0, width / 2 - 80.0, yh - 6.0, yh, 800.0, 840.0)
    return block(width / 2 - 160.0, width / 2 - 100.0, -depth / 2 + 70.0, -depth / 2 + 130.0, DESK_HEIGHT, DESK_HEIGHT + 2.0)
