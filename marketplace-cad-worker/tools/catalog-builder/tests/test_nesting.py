"""Board cutting plan (anidado): which parts are boards, how they are laid out on the standard sheets."""

import numpy as np

from catalog_builder.mechatronics import loaded_gravity
from catalog_builder.mesh import Model, Part
from catalog_builder.nesting import KERF_MM, SHEET_LENGTH_MM, SHEET_WIDTH_MM, plan_cuts


def box_part(
    name: str, size: tuple[float, float, float], origin: tuple[float, float, float] = (0, 0, 0)
) -> Part:
    x, y, z = size
    ox, oy, oz = origin
    v = np.array(
        [[ox + a * x, oy + b * y, oz + c * z] for a in (0, 1) for b in (0, 1) for c in (0, 1)], dtype=float
    )
    f = np.array(
        [
            [0, 1, 3],
            [0, 3, 2],
            [4, 6, 7],
            [4, 7, 5],
            [0, 4, 5],
            [0, 5, 1],
            [2, 3, 7],
            [2, 7, 6],
            [0, 2, 6],
            [0, 6, 4],
            [1, 5, 7],
            [1, 7, 3],
        ]
    )
    return Part(name=name, vertices=v, faces=f, rgba=(0.5, 0.5, 0.5, 1.0))


def test_only_flat_boards_are_nested_not_legs_or_screws() -> None:
    model = Model(
        name="mesa",
        parts=[
            box_part("Tablero", (1600, 600, 25)),
            box_part("Pata", (40, 40, 720)),
            box_part("Tornillo", (8, 8, 30)),
        ],
    )
    plan = plan_cuts(model, {})
    assert plan is not None
    assert [p.board.name for s in plan.sheets for p in s.pieces] == ["Tablero"]


def test_boards_share_a_sheet_without_overlapping_and_inside_its_limits() -> None:
    parts = [box_part(f"T{i}", (1000.0 + 100 * i, 400.0, 18.0)) for i in range(6)]
    plan = plan_cuts(Model(name="m", parts=parts), {})
    assert plan is not None
    for sheet in plan.sheets:
        pieces = sheet.pieces
        for p in pieces:
            assert p.x >= 0 and p.y >= 0
            assert p.x + p.w <= SHEET_LENGTH_MM + 1e-6 and p.y + p.h <= SHEET_WIDTH_MM + 1e-6
        for i, a in enumerate(pieces):
            for b in pieces[i + 1 :]:
                apart = a.x + a.w + KERF_MM <= b.x + 1e-6 or b.x + b.w + KERF_MM <= a.x + 1e-6
                apart = apart or a.y + a.h <= b.y + 1e-6 or b.y + b.h <= a.y + 1e-6
                assert apart, (a, b)
    assert sum(len(s.pieces) for s in plan.sheets) == 6
    assert 0 < plan.utilisation <= 1


def test_a_board_longer_than_the_sheet_is_reported_not_dropped() -> None:
    plan = plan_cuts(Model(name="m", parts=[box_part("Larga", (3000.0, 600.0, 25.0))]), {})
    assert plan is not None and not plan.sheets
    assert [b.name for b in plan.oversize] == ["Larga"]


def test_no_boards_means_no_plan() -> None:
    assert plan_cuts(Model(name="m", parts=[box_part("Pata", (40, 40, 720))]), {}) is None


def test_the_loaded_centre_of_gravity_of_a_drone_moves_toward_a_payload() -> None:
    frame = [
        box_part("03a_Placa_Nucleo_Inferior", (60, 60, 2), (-30, -30, 0)),
        box_part("04_Tapa_Superior", (50, 50, 3), (-25, -25, 8)),
    ]
    bay = box_part("Bahia_Carga", (34, 50, 22), (-17, 40, -17))
    base = loaded_gravity(Model(name="d", parts=frame), "drone-frame", {"helice": "4"}, {})
    loaded = loaded_gravity(
        Model(name="d", parts=[*frame, bay]), "drone-frame", {"helice": "4", "bahia": "con"}, {}
    )
    assert base is not None and loaded is not None
    assert "Masa total" in base[1] and "carga útil 150 g" in loaded[1]
    assert loaded[0][1] > base[0][1]  # the payload sits on +Y, the centre of gravity follows it
    assert loaded_gravity(Model(name="x", parts=frame), "interior-study", {}, {}) is None
