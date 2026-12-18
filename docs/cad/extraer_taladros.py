"""Cylindrical features (holes, pins, rounded edges) of every packaged part, with a projected outline.

Runs inside the catalog-builder image, with docs/cad/paquetes mounted at /pkg. Writes /pkg/taladros.json.
Each part is seen along its smallest dimension; features are positioned from the lower left corner of that view.
"""

import json
from pathlib import Path

from build123d import GeomType, import_step
from OCP.BRep import BRep_Tool
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_REVERSED


def leaves(shape):
    stack = [shape]
    while stack:
        node = stack.pop()
        if node.children:
            stack.extend(node.children)
        else:
            yield node


def features(part, axes, origin):
    """One entry per cylinder axis and radius; faces split in halves are merged."""
    found = {}
    for face in part.faces():
        if face.geom_type != GeomType.CYLINDER:
            continue
        cylinder = BRep_Tool.Surface_s(face.wrapped).Cylinder()
        direction = cylinder.Axis().Direction()
        point = cylinder.Location()
        direction = (direction.X(), direction.Y(), direction.Z())
        point = (point.X(), point.Y(), point.Z())
        along = max(range(3), key=lambda i: abs(direction[i]))
        if abs(direction[along]) < 0.99:
            along = -1  # inclined axis
        box = face.bounding_box()
        low, high = (box.min.X, box.min.Y, box.min.Z), (box.max.X, box.max.Y, box.max.Z)
        centre = [point[i] if i != along else low[i] for i in range(3)]
        key = (along, round(cylinder.Radius(), 2), *(round(centre[i], 1) for i in range(3) if i != along))
        entry = found.setdefault(key, {"r": cylinder.Radius(), "axis": along, "centre": centre, "area": 0.0,
                                       "low": low, "high": high, "inner": face.wrapped.Orientation() == TopAbs_REVERSED})
        entry["area"] += face.area
        entry["low"] = tuple(map(min, entry["low"], low))
        entry["high"] = tuple(map(max, entry["high"], high))
    out = []
    for entry in found.values():
        along, radius = entry["axis"], entry["r"]
        length = entry["high"][along] - entry["low"][along] if along >= 0 else 0.0
        turns = entry["area"] / (6.283185 * radius * length) if length else 0.0
        if turns > 0.95:
            kind = "taladro" if entry["inner"] else "cilindro"
        else:
            kind = "radio"
        centre = entry["centre"]
        out.append({"tipo": kind, "d": round(2 * radius, 2), "largo": round(length, 2),
                    "eje": "perpendicular" if along == axes[0] else "en el canto" if along >= 0 else "inclinado",
                    "u": round(centre[axes[1]] - origin[axes[1]], 2), "v": round(centre[axes[2]] - origin[axes[2]], 2)})
    return sorted(out, key=lambda f: (f["tipo"], f["d"], f["u"], f["v"]))


out = {}
for step in sorted(Path("/pkg").glob("*/*.step")):
    parts = {}
    for part in leaves(import_step(str(step))):
        box = part.bounding_box()
        origin, size = (box.min.X, box.min.Y, box.min.Z), (box.size.X, box.size.Y, box.size.Z)
        thin, v, u = sorted(range(3), key=lambda i: size[i])
        axes = (thin, u, v)
        found = features(part, axes, origin)
        if not found:
            continue
        name = part.label.rstrip("0123456789_")
        key = (name, tuple(round(s, 1) for s in size), tuple((f["tipo"], f["d"]) for f in found))
        if key in parts:
            parts[key]["cantidad"] += 1
            continue
        lines = []
        for edge in part.edges():
            steps = 1 if edge.geom_type == GeomType.LINE else 32
            points = [edge.position_at(i / steps) for i in range(steps + 1)]
            lines.append([[round((p.X, p.Y, p.Z)[i] - origin[i], 2) for i in (u, v)] for p in points])
        parts[key] = {"nombre": name, "cantidad": 1, "ancho": round(size[u], 2), "alto": round(size[v], 2),
                      "espesor": round(size[thin], 2), "rasgos": found, "lineas": lines}
    out[step.parent.name] = {"clave": step.stem, "piezas": list(parts.values())}
    print(step.parent.name, {k: sum(f["tipo"] == k for p in parts.values() for f in p["rasgos"])
                             for k in ("taladro", "cilindro", "radio")})
Path("/pkg/taladros.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
