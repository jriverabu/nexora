"""Checks of the 24 ENUM combinations (default size) against hand-computed dimensions."""

from __future__ import annotations

import re

import pytest
from build123d import Shape

from interior_models.colors import BLACK_METAL, FABRIC, FINISH, PLYWOOD, STEEL
from interior_models import build
from interior_models.colors import BRASS, GAS_DAMPER, LED
from interior_models.tree import leaves, walk

NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
TOL = 0.05  # mm

DRAWER_PARTS = {"Estructura_Cajon", "Frente_Cajon", "Caja_Cajon", "Tirador_Cajon"}


def _compact(built):  # type: ignore[no-untyped-def]
    return {k: b for k, b in built.items() if b.params["tipo"] == "compacto"}


def _find(root: Shape, name: str) -> Shape:
    matches = [n for _, n in walk(root) if n.label == name]
    assert len(matches) == 1, name
    return matches[0]


def _rgb(shape: Shape) -> tuple[float, float, float]:
    assert shape.color is not None
    r, g, b, _a = tuple(shape.color)
    return (r, g, b)


def test_builds_valid_solids(built) -> None:
    for k, b in built.items():
        for leaf in leaves(b.root):
            assert leaf.is_valid, f"{k}/{leaf.label}"
            assert leaf.volume > 0, f"{k}/{leaf.label}"
            assert leaf.solids(), f"{k}/{leaf.label}"


def test_names_hierarchy_colors_and_labels(built) -> None:
    for k, b in built.items():
        names = [n.label for _, n in walk(b.root)]
        assert len(names) == len(set(names)), f"duplicate names in {k}"
        assert all(NAME_RE.match(n) for n in names), k
        assert max(d for d, _ in walk(b.root)) <= 2, k
        for leaf in leaves(b.root):
            assert leaf.color is not None, f"{k}/{leaf.label} has no colour"
        assert set(b.labels) == set(names), k
        assert all(isinstance(v, str) and v for v in b.labels.values())
    assert built["compacto-con-roble-ninguno"].labels["Tablero_Escritorio"] == "Tablero del escritorio"


def test_top_level_groups(built) -> None:
    for k, b in _compact(built).items():
        groups = [n.label for d, n in walk(b.root) if d == 1]
        expected = ["Escritorio", "Cajon", "Silla"] if b.params["cajon"] == "con" else ["Escritorio", "Silla"]
        if b.params["accesorios"] == "luzusb":
            expected.append("Accesorios")
        assert groups == expected, k
        assert all(len(list(n.children)) > 0 for d, n in walk(b.root) if d == 1), k


def test_drawer_parts_present_only_with_drawer(built) -> None:
    for k, b in _compact(built).items():
        names = {n.label for _, n in walk(b.root)}
        if b.params["cajon"] == "con":
            assert DRAWER_PARTS <= names, k
            assert "Cajon" in names, k
        else:
            assert not (DRAWER_PARTS & names), k
            assert "Cajon" not in names, k
        assert len([n for n in names if n.startswith("Pata_Escritorio_")]) == 4, k
        assert len([n for n in names if n.startswith("Tornillo_M6_")]) == 4, k
        assert len([n for n in names if n.startswith("Pata_Silla_")]) == 4, k


def test_heights(built) -> None:
    for k, b in _compact(built).items():
        top = _find(b.root, "Tablero_Escritorio").bounding_box()
        assert top.max.Z == pytest.approx(740.0, abs=TOL), k
        assert top.size.Z == pytest.approx(25.0, abs=TOL), k
        seat = _find(b.root, "Asiento_Silla").bounding_box()
        assert seat.max.Z == pytest.approx(450.0, abs=TOL), k
        chair = _find(b.root, "Silla").bounding_box()
        assert chair.min.Z == pytest.approx(0.0, abs=TOL), k
        assert chair.max.Z == pytest.approx(850.0, abs=TOL), k
        for i in range(1, 5):
            leg = _find(b.root, f"Pata_Escritorio_{i}").bounding_box()
            assert leg.min.Z == pytest.approx(0.0, abs=TOL), k
            assert leg.max.Z == pytest.approx(715.0, abs=TOL), k  # touches the underside of the top


def test_default_size(built) -> None:
    # The ENUM combinations use the default size: 160 cm wide (X), 60 cm deep (Y).
    width = 1600.0
    for k, b in _compact(built).items():
        top = _find(b.root, "Tablero_Escritorio").bounding_box()
        assert top.size.X == pytest.approx(width, abs=TOL), k
        assert top.size.Y == pytest.approx(600.0, abs=TOL), k
        desk = _find(b.root, "Escritorio").bounding_box()
        assert desk.size.X == pytest.approx(width, abs=TOL), k  # screw heads stay inside the top
        # Legs are 20 mm in from the edge of the top.
        for i in (1, 3):
            leg = _find(b.root, f"Pata_Escritorio_{i}").bounding_box()
            assert leg.min.X == pytest.approx(-width / 2 + 20.0, abs=TOL), k
        # The chair does not depend on the width.
        chair = _find(b.root, "Silla").bounding_box()
        assert chair.size.X == pytest.approx(380.0, abs=TOL), k


def test_chair_fits_under_the_desk_and_clears_the_drawer(built) -> None:
    for k, b in _compact(built).items():
        chair = _find(b.root, "Silla").bounding_box()
        assert chair.max.Y > -300.0, k  # tucked under the top (front edge of the top is y = -300)
        assert _find(b.root, "Asiento_Silla").bounding_box().max.Z < 715.0, k
        if b.params["cajon"] == "con":
            unit = _find(b.root, "Estructura_Cajon").bounding_box()
            assert unit.min.X > chair.max.X, k
            assert unit.max.Z == pytest.approx(715.0, abs=TOL), k
            assert unit.size.X == pytest.approx(300.0, abs=TOL), k
            # The unit sits between the legs (default width 160 cm -> inner leg face at 730 mm).
            assert unit.max.X < 1600.0 / 2 - 70.0 + TOL, k


def test_colors_follow_the_finish(built) -> None:
    for k, b in _compact(built).items():
        finish = FINISH[b.params["acabado"]]
        finished = ["Tablero_Escritorio", "Larguero_Trasero", "Pata_Escritorio_1"]
        if b.params["cajon"] == "con":
            finished += ["Estructura_Cajon", "Frente_Cajon"]
        for name in finished:
            assert _rgb(_find(b.root, name)) == pytest.approx(finish), f"{k}/{name}"
        # Colours that do not depend on the finish.
        assert _rgb(_find(b.root, "Tornillo_M6_1")) == pytest.approx(STEEL), k
        assert _rgb(_find(b.root, "Asiento_Silla")) == pytest.approx(FABRIC), k
        assert _rgb(_find(b.root, "Pata_Silla_1")) == pytest.approx(BLACK_METAL), k
        if b.params["cajon"] == "con":
            assert _rgb(_find(b.root, "Caja_Cajon")) == pytest.approx(PLYWOOD), k
    assert len({tuple(FINISH[a]) for a in FINISH}) == 3


FOLDING = {"tipo": "abatible", "cajon": "con", "acabado": "roble", "accesorios": "luzusb"}


def test_folding_table_parts_and_heights(built) -> None:
    folding = {k: b for k, b in built.items() if b.params["tipo"] == "abatible"}
    assert len(folding) == 12
    for k, b in folding.items():
        names = {n.label for _, n in walk(b.root)}
        assert "Silla" not in names and "Escritorio" not in names, k  # no chair, no legs
        for expected in ("Panel_Pared", "Tablero_Abatible", "Bisagra_Industrial_1", "Bisagra_Industrial_2"):
            assert expected in names, f"{k}/{expected}"
        assert {"Brazo_Plegable_1", "Brazo_Plegable_2", "Amortiguador_Gas_1", "Amortiguador_Gas_2"} <= names, k
        assert _find(b.root, "Tablero_Abatible").bounding_box().max.Z == pytest.approx(740.0, abs=TOL), k
        assert (DRAWER_PARTS <= names) == (b.params["cajon"] == "con"), k
        assert ("Tira_LED" in names) == (b.params["accesorios"] == "luzusb"), k
        # The folding table hangs from the wall: nothing stands on the floor.
        assert min(leaf.bounding_box().min.Z for leaf in leaves(b.root)) > 500.0, k


def test_folding_table_hardware_colours(built) -> None:
    root = built["abatible-con-roble-luzusb"].root
    assert _rgb(_find(root, "Bisagra_Industrial_1")) == pytest.approx(BRASS)
    assert _rgb(_find(root, "Amortiguador_Gas_1")) == pytest.approx(GAS_DAMPER)
    assert _rgb(_find(root, "Tira_LED")) == pytest.approx(LED)


def test_the_corridor_width_limits_the_depth() -> None:
    """The piece leaves 90 cm free to walk (and 40 cm more for the chair of the compact desk)."""
    narrow = {**FOLDING, "pasillo": "130"}
    root, _ = build(narrow)
    assert root.bounding_box().size.Y == pytest.approx(400.0, abs=TOL)  # 130 - 90 = 40 cm deep
    compact, _ = build({**FOLDING, "tipo": "compacto", "pasillo": "130"})
    top = _find(compact, "Tablero_Escritorio").bounding_box()
    assert top.size.Y == pytest.approx(300.0, abs=TOL)  # never below 30 cm
    wide, _ = build({**FOLDING, "pasillo": "300", "ancho": "100"})
    assert wide.bounding_box().size.Y == pytest.approx(1000.0, abs=TOL)  # the corridor does not limit it
