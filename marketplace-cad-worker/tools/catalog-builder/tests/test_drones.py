"""``drones``: the team's STEP assemblies become the catalogue models (the real files are in ``sources/drones``)."""

from __future__ import annotations

from pathlib import Path

import pytest

from catalog_builder.groups import BuildError, Combination, create_group
from catalog_builder.groups.drones import PART_LABELS

SOURCES = Path(__file__).parent.parent / "sources" / "drones"
FIXED = {"configuracion": "truex", "helice": "3", "brazos": "fijos", "bahia": "sin"}


def test_the_group_has_the_36_configurations() -> None:
    group = create_group("drones")
    combos = group.combinations()
    assert group.template_id == "drone-frame"
    assert len(combos) == 36
    assert [c.key for c in combos][:5] == [
        "truex-3-fijos-sin",
        "truex-3-fijos-con",
        "truex-3-plegables-sin",
        "truex-3-plegables-con",
        "truex-4-fijos-sin",
    ]
    assert combos[12].params == {
        "configuracion": "deadcat",
        "helice": "3",
        "brazos": "fijos",
        "bahia": "sin",
    }


def test_every_source_assembly_is_in_the_repository() -> None:
    for config in ("TrueX", "Deadcat"):
        for inch in (3, 4, 5):
            assert (SOURCES / f"07_Ensamble_{config}_{inch}in.step").is_file()


@pytest.mark.parametrize(
    ("key", "min_span_mm"), [("truex-5-fijos-sin", 185.0), ("deadcat-5-fijos-sin", 220.0)]
)
def test_a_model_has_the_18_named_parts_and_grows_with_the_propeller(key: str, min_span_mm: float) -> None:
    group = create_group("drones", SOURCES)
    combo = next(c for c in group.combinations() if c.key == key)

    built = group.build(combo)

    assert sorted(child.label for child in built.shape.children) == sorted(PART_LABELS)
    assert dict(built.part_labels) == PART_LABELS
    size = built.shape.bounding_box().size
    assert max(size.X, size.Y) >= min_span_mm
    assert abs(size.Z - 41.0) < 1e-6


def test_missing_sources_are_a_build_error(tmp_path: Path) -> None:
    combo = Combination(FIXED, "truex-3-fijos-sin")
    with pytest.raises(BuildError, match="sources folder is required"):
        create_group("drones").build(combo)
    with pytest.raises(BuildError, match="missing source file"):
        create_group("drones", tmp_path).build(combo)


def test_a_corrupt_step_is_a_build_error(tmp_path: Path) -> None:
    (tmp_path / "07_Ensamble_TrueX_3in.step").write_text("not a step file", encoding="utf-8")
    combo = Combination(FIXED, "truex-3-fijos-sin")
    with pytest.raises(BuildError, match="has parts"):
        create_group("drones", tmp_path).build(combo)


def test_foldable_arms_and_payload_bay_add_named_parts() -> None:
    group = create_group("drones", SOURCES)
    params = {"configuracion": "truex", "helice": "4", "brazos": "plegables", "bahia": "con"}
    built = group.build(Combination(params, "truex-4-plegables-con"))
    names = {child.label for child in built.shape.children}
    assert set(PART_LABELS) < names
    assert {"Pivote_Brazo_1", "Seguro_Brazo_4", "Bahia_Carga", "Separador_Bahia_4"} <= names
    assert set(built.part_labels) == names and all(built.part_labels.values())
    assert built.shape.bounding_box().min.Z < 0  # the bay hangs under the lower plate
    plain = group.build(Combination({**params, "brazos": "fijos", "bahia": "sin"}, "truex-4-fijos-sin"))
    assert {child.label for child in plain.shape.children} == set(PART_LABELS)


def test_the_hexacopter_is_generated_by_code_with_six_arms_and_grows_with_the_propeller() -> None:
    group = create_group("drones")  # no STEP sources needed: the hexacopter is built by code
    spans = {}
    for prop in ("3", "5"):
        params = {"configuracion": "hexa", "helice": prop, "brazos": "fijos", "bahia": "sin"}
        built = group.build(Combination(params, f"hexa-{prop}-fijos-sin"))
        names = sorted(str(child.label) for child in built.shape.children)
        assert sum(n.startswith("01_Brazo_Hexa_") for n in names) == 6
        assert sum(n.startswith("02_Soporte_Motor_") for n in names) == 6
        assert set(names) == set(built.part_labels)
        size = built.shape.bounding_box().size
        spans[prop] = max(size.X, size.Y)
    assert spans["5"] > spans["3"] * 1.4


def test_the_hexacopter_accepts_foldable_arms_and_the_payload_bay() -> None:
    group = create_group("drones")
    params = {"configuracion": "hexa", "helice": "4", "brazos": "plegables", "bahia": "con"}
    built = group.build(Combination(params, "hexa-4-plegables-con"))
    names = {str(child.label) for child in built.shape.children}
    assert {f"Pivote_Hexa_{i}" for i in range(1, 7)} <= names
    assert "Bahia_Carga" in names
    assert built.shape.bounding_box().min.Z < 0
