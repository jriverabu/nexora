"""Measures every part of the packaged configurations on the exported STEP files (mm, mm2, mm3).

Runs inside the catalog-builder image, with docs/cad mounted at /s. Writes /pkg/medidas.json.
"""

import json
from pathlib import Path

from build123d import import_step

out = {}
for step in sorted(Path("/pkg").glob("*/*.step")):
    shape = import_step(str(step))
    leaves, stack = [], [shape]
    while stack:
        node = stack.pop()
        if node.children:
            stack.extend(node.children)
        else:
            leaves.append(node)
    parts = []
    for part in leaves:
        box = part.bounding_box()
        dims = sorted((box.size.X, box.size.Y, box.size.Z))
        face = max(part.faces(), key=lambda f: f.area)
        parts.append({
            "nombre": part.label,
            "dims": [round(d, 1) for d in dims],
            "volumen": round(part.volume, 1),
            "area": round(part.area, 1),
            "contorno": round(sum(w.length for w in face.wires()), 1),
            "huecos": len(face.wires()) - 1,
        })
    out[step.parent.name] = {"clave": step.stem, "piezas": sorted(parts, key=lambda x: x["nombre"])}
Path("/pkg/medidas.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for family, data in out.items():
    print("##", family, data["clave"])
    seen = {}
    for part in data["piezas"]:
        key = (part["nombre"].rstrip("0123456789_"), tuple(part["dims"]))
        seen.setdefault(key, [0, part])[0] += 1
    for (name, dims), (count, part) in seen.items():
        print(count, name, dims, round(part["volumen"] / 1000), part["contorno"], part["huecos"])
