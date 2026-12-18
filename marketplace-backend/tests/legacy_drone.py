"""Test-only data: the three generic drone chassis the seed used before the competition frame.

The seed no longer ships them (the drone group is ``DRONE_FRAME_FPV``, with a 3D model and a plano). Quotation
and catalog tests still need SELLABLE products WITHOUT a 3D model, with numeric parameters, so this module
builds exactly the data the seed had: ``DRONE_CHASSIS``, ``DRONE_CHASSIS_LIGHT`` and ``DRONE_CHASSIS_HEAVY``
(the seed keeps those codes in ``RETIRED_PRODUCT_CODES`` and hides them). ``install`` runs after
``seed_reference_data`` and ``seed_sample_data`` and leaves them active.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from scripts import seed
from scripts.seed import OperationSpec, ParamSpec, ProductSpec, _d, _shipping

CODES = ("DRONE_CHASSIS", "DRONE_CHASSIS_LIGHT", "DRONE_CHASSIS_HEAVY")

PRODUCTS: list[ProductSpec] = [
    ProductSpec(
        code="DRONE_CHASSIS",
        name="Chasis dron mediano",
        description=(
            "Estructura de tamaño mediano para armar tu dron de uso general. "
            "Se fabrica con materiales livianos y resistentes."
        ),
        product_type="SELLABLE",
        category="CHASIS_DRON",
        template_id="drone-chassis",
        parameters=[
            ParamSpec(
                "arm_length",
                "Largo del brazo",
                "NUMBER",
                "Arm_Length",
                default_value=250,
                min_value=_d("100"),
                max_value=_d("400"),
                step_value=_d("10"),
                unit="mm",
            ),
            ParamSpec(
                "arm_count",
                "Número de brazos",
                "INTEGER",
                "Arm_Count",
                default_value=4,
                min_value=_d("4"),
                max_value=_d("8"),
                step_value=_d("2"),
                is_required=False,
            ),
            ParamSpec(
                "frame_material",
                "Material del chasis",
                "ENUM",
                "Frame_Material",
                default_value="carbon_fiber",
                options=[
                    {"value": "carbon_fiber", "label": "Fibra de carbono"},
                    {"value": "aluminium", "label": "Aluminio"},
                ],
            ),
        ],
    ),
    ProductSpec(
        code="DRONE_CHASSIS_LIGHT",
        name="Chasis dron ligero de carreras",
        description=(
            "Estructura ligera para drones de carreras, pensada para volar rápido. "
            "Se fabrica con materiales livianos y resistentes."
        ),
        product_type="SELLABLE",
        category="CHASIS_DRON",
        template_id="drone-chassis",
        parameters=[
            ParamSpec(
                "arm_length",
                "Largo del brazo",
                "NUMBER",
                "Arm_Length",
                default_value=180,
                min_value=_d("100"),
                max_value=_d("250"),
                step_value=_d("10"),
                unit="mm",
            ),
            ParamSpec(
                "arm_count",
                "Número de brazos",
                "INTEGER",
                "Arm_Count",
                default_value=4,
                min_value=_d("4"),
                max_value=_d("4"),
                step_value=_d("1"),
                is_required=False,
            ),
            ParamSpec(
                "frame_material",
                "Material del chasis",
                "ENUM",
                "Frame_Material",
                default_value="carbon_fiber",
                options=[
                    {"value": "carbon_fiber", "label": "Fibra de carbono"},
                    {"value": "aluminium", "label": "Aluminio"},
                ],
            ),
        ],
    ),
    ProductSpec(
        code="DRONE_CHASSIS_HEAVY",
        name="Chasis dron pesado de carga",
        description=(
            "Estructura reforzada para drones que llevan carga. "
            "Se fabrica con materiales resistentes, pensada para soportar el peso."
        ),
        product_type="SELLABLE",
        category="CHASIS_DRON",
        template_id="drone-chassis",
        parameters=[
            ParamSpec(
                "arm_length",
                "Largo del brazo",
                "NUMBER",
                "Arm_Length",
                default_value=350,
                min_value=_d("250"),
                max_value=_d("400"),
                step_value=_d("10"),
                unit="mm",
            ),
            ParamSpec(
                "arm_count",
                "Número de brazos",
                "INTEGER",
                "Arm_Count",
                default_value=6,
                min_value=_d("6"),
                max_value=_d("8"),
                step_value=_d("2"),
                is_required=False,
            ),
            ParamSpec(
                "frame_material",
                "Material del chasis",
                "ENUM",
                "Frame_Material",
                default_value="aluminium",
                options=[
                    {"value": "carbon_fiber", "label": "Fibra de carbono"},
                    {"value": "aluminium", "label": "Aluminio"},
                ],
            ),
        ],
    ),
]

OPERATIONS: list[OperationSpec] = []
DEPENDENCIES: list[tuple[str, str, str]] = []


def _procedure(code: str, steps: list[OperationSpec], edges: list[tuple[str, str]]) -> None:
    OPERATIONS.extend(steps)
    DEPENDENCIES.extend((code, before, after) for before, after in edges)


# ---- Chasis dron: CNC cut, reinforcement of long arms, assembly, balance check for 6 or more arms.
for _code, _cut_days in (("DRONE_CHASSIS", "1"), ("DRONE_CHASSIS_LIGHT", "1"), ("DRONE_CHASSIS_HEAVY", "2")):
    _procedure(
        _code,
        [
            OperationSpec(
                _code,
                "Corte CNC de placas",
                "FABRICATION",
                _d(_cut_days),
                materials=(("FRAME_PLATE", "0.04 + p.arm_count * p.arm_length * 0.00006"),),
                sequence_hint=10,
            ),
            OperationSpec(
                _code,
                "Refuerzo de brazos largos",
                "FABRICATION",
                _d("1"),
                condition_expr="p.arm_length > 300",
                sequence_hint=20,
            ),
            OperationSpec(
                _code,
                "Ensamble del chasis",
                "ASSEMBLY",
                _d("1"),
                materials=(("DRONE_HARDWARE", "p.arm_count * 4 + 8"),),
                sequence_hint=30,
            ),
            OperationSpec(
                _code,
                "Prueba de balance multirrotor",
                "ASSEMBLY",
                _d("1"),
                condition_expr="p.arm_count >= 6",
                sequence_hint=40,
            ),
            *_shipping(_code),
        ],
        [
            ("Corte CNC de placas", "Refuerzo de brazos largos"),
            ("Refuerzo de brazos largos", "Ensamble del chasis"),
            ("Ensamble del chasis", "Prueba de balance multirrotor"),
            ("Prueba de balance multirrotor", "Empaque"),
            ("Empaque", "Transporte"),
        ],
    )


def install_reference(session: Session) -> None:
    """Only the products and their parameters (no operations)."""
    for spec in PRODUCTS:
        product = seed._upsert_product(session, spec)
        for order, param in enumerate(spec.parameters, start=1):
            seed._upsert_parameter(session, product, order * 10, param)
    session.flush()


def install(session: Session) -> None:
    install_reference(session)
    seed._seed_operations(session, OPERATIONS, DEPENDENCIES)
