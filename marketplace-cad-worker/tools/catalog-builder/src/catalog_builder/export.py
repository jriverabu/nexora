"""Export a built catalog to a readable folder of parametric models.

``build --out`` writes the bucket layout (``catalog/<version>/<group>/<key>.<ext>``) that the backend reads.
``export`` turns that folder into one a person can browse: one folder per combination with the 3D model, the
technical drawing and a preview image, plus an index of every combination with its parameters and overall size::

    <dest>/
      indice.csv
      <group>/<combination key>/modelo.glb
                               /plano.pdf
                               /vista.jpg
                               /parametros.json
"""

from __future__ import annotations

import csv
import json
import shutil
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

POINTER = "catalog/current.json"
INDEX_NAME = "indice.csv"


class ExportError(Exception):
    """The source folder is not a complete build."""


@dataclass(frozen=True)
class ExportReport:
    version: str
    models: int
    dest: Path


def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ExportError(f"{path} does not exist; run `catalog-builder build --out` first") from None
    except ValueError:
        raise ExportError(f"{path} is not valid JSON") from None
    if not isinstance(data, dict):
        raise ExportError(f"{path} is not a JSON object")
    return data


def _size_text(entry: dict[str, Any]) -> str:
    size = entry.get("dimensions_mm")
    if not isinstance(size, dict):
        return ""
    try:
        return " x ".join(f"{float(size[axis]) / 10:g}" for axis in ("x", "y", "z"))
    except (KeyError, TypeError, ValueError):
        return ""


def _draw_dwg(out_base: Path, entry: dict[str, Any], group: str, key: str) -> None:
    """``plano.dwg`` with AutoCAD, from the overall size and the part names of the manifest entry."""
    from catalog_builder.autocad import draw_dwg

    size = entry.get("dimensions_mm")
    if not isinstance(size, dict):
        raise ExportError(f"{group}/{key}: the manifest has no dimensions_mm, so AutoCAD cannot draw it")
    parts: Sequence[str] = [
        str(p.get("label") or p.get("name")) for p in entry.get("parts", []) if isinstance(p, dict)
    ]
    draw_dwg(out_base, (float(size["x"]), float(size["y"]), float(size["z"])), f"{group} {key}", parts)


def export_catalog(src: Path, dest: Path, *, autocad: bool = False) -> ExportReport:
    """Copy every model of the build in ``src`` into ``dest`` (created if needed). Existing files are replaced."""
    pointer = _read_json(src / POINTER)
    manifest = _read_json(src / str(pointer.get("manifest", "")))
    version = str(manifest.get("version", ""))
    entries = manifest.get("models")
    if not isinstance(entries, list) or not entries:
        raise ExportError("the manifest lists no models")

    dest.mkdir(parents=True, exist_ok=True)
    rows: list[list[str]] = []
    for entry in entries:
        group, key = str(entry["group"]), str(entry["key"])
        folder = dest / group / key
        folder.mkdir(parents=True, exist_ok=True)
        for name, ref in (("modelo.glb", "glb"), ("plano.pdf", "pdf"), ("vista.jpg", "poster")):
            source = src / str(entry[ref]["path"])
            if not source.is_file():
                raise ExportError(f"{source} is missing")
            shutil.copyfile(source, folder / name)
        parameters = dict(entry.get("parameters") or {})
        if autocad:
            _draw_dwg(folder / "plano", entry, group, key)
        (folder / "parametros.json").write_text(
            json.dumps(
                {
                    "template_id": entry["template_id"],
                    "parameters": parameters,
                    "dimensions_mm": entry.get("dimensions_mm"),
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        rows.append(
            [
                group,
                str(entry["template_id"]),
                key,
                " ".join(f"{name}={value}" for name, value in sorted(parameters.items())),
                _size_text(entry),
                f"{group}/{key}/modelo.glb",
                f"{group}/{key}/plano.pdf",
            ]
        )

    rows.sort()
    with (dest / INDEX_NAME).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["grupo", "plantilla", "combinacion", "parametros", "medidas_cm_LxFxA", "modelo", "plano"]
        )
        writer.writerows(rows)
    return ExportReport(version=version, models=len(rows), dest=dest)
