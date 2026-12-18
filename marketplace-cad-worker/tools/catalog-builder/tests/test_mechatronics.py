from __future__ import annotations

from pathlib import Path

import pikepdf
import pytest
from pypdf import PdfReader

from catalog_builder.drawing import SheetInfo, add_drawing_pages, font_resources
from catalog_builder.mechatronics import centre_of_gravity, datasheet_rows
from catalog_builder.mesh import Model
from catalog_builder.pipeline import technical_drawing
from catalog_builder.render import render_png
from catalog_builder.views import VIEWS

from .conftest import cube_part


def test_the_drone_components_follow_the_propeller_size() -> None:
    small = dict(
        (c, s)
        for c, s, _q in datasheet_rows(
            "drone-frame", {"configuracion": "truex", "helice": "3", "brazos": "plegables", "bahia": "con"}
        )
    )
    big = dict(
        (c, s) for c, s, _q in datasheet_rows("drone-frame", {"configuracion": "deadcat", "helice": "5"})
    )
    assert "Bahía de carga útil" in small and "Brazos plegables" in small
    assert "1404" in small["Motores brushless"] and "2306" in big["Motores brushless"]
    assert big["Configuración de brazos"] == "Dead cat"
    hexa = {c: (s, q) for c, s, q in datasheet_rows("drone-frame", {"configuracion": "hexa", "helice": "4"})}
    assert hexa["Motores brushless"][1] == "6" and hexa["Configuración de brazos"][0] == "Hexacóptero"
    assert small["Variador (ESC)"] != big["Variador (ESC)"]


@pytest.mark.parametrize(
    ("template", "component"),
    [
        ("exterior-study", "Panel solar"),
        ("interior-study", "Bisagras industriales"),
        ("music-box", "Peine musical"),
    ],
)
def test_every_product_template_has_its_components(template: str, component: str) -> None:
    params = {"tipo": "abatible", "accesorios": "luzusb"}  # only the interior reads the configuration
    assert component in [row[0] for row in datasheet_rows(template, params)]


def test_an_unknown_template_has_no_data_sheet() -> None:
    assert datasheet_rows("demo-template", {}) == ()


def test_the_centre_of_gravity_of_a_cube_is_its_centre() -> None:
    model = Model(name="m", parts=[cube_part("Cubo", (0.5, 0.5, 0.5, 1.0))])
    low, high = model.bounds()
    gx, gy, gz = centre_of_gravity(model) or (0, 0, 0)
    assert (gx, gy, gz) == pytest.approx(tuple((high - low) / 2.0))
    assert centre_of_gravity(Model(name="vacio")) is None


def test_the_pdf_gets_a_mechatronic_sheet_before_the_3d_page(tmp_path: Path) -> None:
    model = Model(name="m", parts=[cube_part("Cubo", (0.5, 0.5, 0.5, 1.0))])
    info = SheetInfo(
        product_name="Chasis de dron",
        template_id="drone-frame",
        key="truex-5",
        configuration=(("Hélice", "5"),),
        version="v1",
        date="2026-12-17",
        params=(("configuracion", "truex"), ("helice", "5")),
    )
    png = render_png(model, VIEWS[0], tmp_path / "p.png", size=(400, 300))
    drawing = technical_drawing(model, info, {}, png, tmp_path)
    assert drawing.datasheet and drawing.gravity_mm is not None

    pdf = pikepdf.new()
    sheets = add_drawing_pages(pdf, model, drawing, font_resources(pdf))
    out = tmp_path / "plano.pdf"
    pdf.save(out)
    pages = [p.extract_text() or "" for p in PdfReader(str(out)).pages]
    assert len(pages) == sheets - 1
    assert "Despiece explosionado" in pages[-2]
    assert "Ficha técnica mecatrónica" in pages[-1] and "Motores brushless" in pages[-1]
    assert "Centro de gravedad" in pages[-1]
    assert f"Hoja {sheets - 1} de {sheets}" in pages[-1].replace("\n", " ")
