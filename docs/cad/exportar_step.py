"""Builds the CAD/CAM package of one configuration per family: editable STEP, fabrication PDF, GLB and BOM.

Runs inside the catalog-builder image (see docs/cad/README.md). Writes to /pkg.
"""

import csv
import os
import shutil
from pathlib import Path

from build123d import export_step

from catalog_builder.groups import create_group, group_names
from catalog_builder.pipeline import build_one, validate_combinations

# Who reviewed these four packaged drawings. Sizes generated later keep the box blank: nobody has seen them.
os.environ["DRAWING_REVIEWER"] = "Juan David Rivera"

OUT, CATALOG = Path("/pkg"), next(Path("/o/catalog").glob("2*"))
PICK = {"cajas_musicales": "mandala-grande", "muebles_interior": "abatible", "muebles_exterior": "rectangular-6-abierta-madera",
        "drones": "truex-5-fijos-sin"}

for name in group_names():
    if name not in PICK:
        continue
    group = create_group(name, Path("/sources/drones"))
    combos = validate_combinations(group)
    matching = [c for c in combos if PICK[name] in c.key]
    combo = matching[-1]
    built = group.build(combo)
    folder = OUT / name
    folder.mkdir(parents=True, exist_ok=True)
    export_step(built.shape, str(folder / f"{combo.key}.step"))
    build_one(name, combo.key, "/sources/drones", "/tmp/cat", CATALOG.name, 0.1)
    for kind, label in (("pdf", "planos"), ("glb", "vista3d")):
        shutil.copy(Path("/tmp/cat/catalog") / CATALOG.name / name / f"{combo.key}.{kind}", folder / f"{combo.key}-{label}.{kind}")
    boxes = {}
    for shape_label, part_label in built.part_labels.items():
        boxes[part_label] = boxes.get(part_label, 0) + 1
    with open(folder / f"{combo.key}-lista-de-piezas.csv", "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle, delimiter=";")
        writer.writerow(["pieza", "cantidad"])
        writer.writerows(sorted(boxes.items()))
    print(name, combo.key, len(built.part_labels), "piezas")
