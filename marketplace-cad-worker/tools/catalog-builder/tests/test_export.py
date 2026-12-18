"""``export``: a built catalog becomes a readable folder of models (no OCP needed)."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import pytest

from catalog_builder.cli import main
from catalog_builder.export import ExportError, export_catalog

VERSION = "20261215T120000Z-abcdef0"


def _build(src: Path, *, with_size: bool = True, missing: str | None = None) -> None:
    models = []
    for key, params in (
        ("con-roble", {"cajon": "con", "acabado": "roble"}),
        ("sin-nogal", {"cajon": "sin", "acabado": "nogal"}),
    ):
        entry: dict[str, Any] = {
            "group": "muebles_interior",
            "template_id": "interior-study",
            "parameters": params,
            "key": key,
            "pdf": {"path": f"catalog/{VERSION}/muebles_interior/{key}.pdf"},
            "glb": {"path": f"catalog/{VERSION}/muebles_interior/{key}.glb"},
            "poster": {"path": f"catalog/{VERSION}/muebles_interior/{key}.jpg"},
        }
        if with_size:
            entry["dimensions_mm"] = {"x": 1600.0, "y": 600.0, "z": 745.5}
        models.append(entry)
        for ext, ref in (("pdf", "pdf"), ("glb", "glb"), ("jpg", "poster")):
            if missing == ref and key == "sin-nogal":
                continue
            target = src / entry[ref]["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(f"{key}-{ext}".encode())
    manifest = src / "catalog" / VERSION / "manifest.json"
    manifest.write_text(
        json.dumps({"schema_version": 1, "version": VERSION, "models": models}), encoding="utf-8"
    )
    (src / "catalog" / "current.json").write_text(
        json.dumps({"schema_version": 1, "version": VERSION, "manifest": f"catalog/{VERSION}/manifest.json"}),
        encoding="utf-8",
    )


def test_every_model_gets_its_own_folder_with_readable_names(tmp_path: Path) -> None:
    _build(tmp_path / "build")

    report = export_catalog(tmp_path / "build", tmp_path / "modelos")

    assert (report.version, report.models) == (VERSION, 2)
    folder = tmp_path / "modelos" / "muebles_interior" / "con-roble"
    assert (folder / "modelo.glb").read_bytes() == b"con-roble-glb"
    assert (folder / "plano.pdf").read_bytes() == b"con-roble-pdf"
    assert (folder / "vista.jpg").read_bytes() == b"con-roble-jpg"
    meta = json.loads((folder / "parametros.json").read_text(encoding="utf-8"))
    assert meta["parameters"] == {"cajon": "con", "acabado": "roble"}
    assert meta["dimensions_mm"] == {"x": 1600.0, "y": 600.0, "z": 745.5}


def test_the_index_lists_every_combination_with_its_size_in_centimetres(tmp_path: Path) -> None:
    _build(tmp_path / "build")
    export_catalog(tmp_path / "build", tmp_path / "modelos")

    with (tmp_path / "modelos" / "indice.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert [row["combinacion"] for row in rows] == ["con-roble", "sin-nogal"]
    assert rows[0]["parametros"] == "acabado=roble cajon=con"
    assert rows[0]["medidas_cm_LxFxA"] == "160 x 60 x 74.55"
    assert rows[0]["plano"] == "muebles_interior/con-roble/plano.pdf"


def test_a_build_without_sizes_still_exports(tmp_path: Path) -> None:
    _build(tmp_path / "build", with_size=False)
    export_catalog(tmp_path / "build", tmp_path / "modelos")

    with (tmp_path / "modelos" / "indice.csv").open(encoding="utf-8", newline="") as handle:
        assert next(csv.DictReader(handle))["medidas_cm_LxFxA"] == ""


def test_a_folder_that_is_not_a_build_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ExportError, match="build"):
        export_catalog(tmp_path, tmp_path / "out")


def test_a_missing_model_file_stops_the_export(tmp_path: Path) -> None:
    _build(tmp_path / "build", missing="glb")
    with pytest.raises(ExportError, match="missing"):
        export_catalog(tmp_path / "build", tmp_path / "out")


def test_the_command_reports_the_result(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _build(tmp_path / "build")

    code = main(["export", "--src", str(tmp_path / "build"), "--dest", str(tmp_path / "modelos")])

    assert code == 0
    assert "2 models" in capsys.readouterr().out
    assert main(["export", "--src", str(tmp_path / "nada"), "--dest", str(tmp_path / "x")]) == 1


def test_autocad_draws_a_plano_per_combination(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    drawn: list[tuple[str, tuple[float, float, float], list[str]]] = []

    def fake_draw(out_base: Path, size: tuple[float, float, float], title: str, parts: Any) -> Path:
        drawn.append((title, size, list(parts)))
        out_base.with_suffix(".dwg").write_bytes(b"AC1032")
        return out_base.with_suffix(".dwg")

    monkeypatch.setattr("catalog_builder.autocad.draw_dwg", fake_draw)
    _build(tmp_path / "build")
    manifest = tmp_path / "build" / "catalog" / VERSION / "manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    for entry in data["models"]:
        entry["parts"] = [{"name": "Tablero", "label": "Tablero"}, {"name": "Pata_1", "label": "Pata 1"}]
    manifest.write_text(json.dumps(data), encoding="utf-8")

    export_catalog(tmp_path / "build", tmp_path / "modelos", autocad=True)

    assert [t for t, _, _ in drawn] == ["muebles_interior con-roble", "muebles_interior sin-nogal"]
    assert drawn[0][1] == (1600.0, 600.0, 745.5) and drawn[0][2] == ["Tablero", "Pata 1"]
    assert (tmp_path / "modelos" / "muebles_interior" / "con-roble" / "plano.dwg").is_file()


def test_autocad_needs_the_overall_size(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("catalog_builder.autocad.draw_dwg", lambda *a, **k: tmp_path)
    _build(tmp_path / "build", with_size=False)
    with pytest.raises(ExportError, match="dimensions_mm"):
        export_catalog(tmp_path / "build", tmp_path / "modelos", autocad=True)


def test_the_real_autocad_draws_a_valid_dwg(tmp_path: Path) -> None:
    from catalog_builder.autocad import autocad_available, draw_dwg

    if not autocad_available():
        pytest.skip("AutoCAD is not installed")
    dwg = draw_dwg(tmp_path / "caja", (150.0, 110.0, 85.0), "Caja musical", ["Caja", "Tapa"])
    assert dwg.read_bytes()[:6] == b"AC1032"
