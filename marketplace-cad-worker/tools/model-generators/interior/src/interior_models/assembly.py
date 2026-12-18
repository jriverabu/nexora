"""Full assembly: desk, optional drawer unit and chair."""

from __future__ import annotations

from build123d import Compound, Shape

from . import foldable as g
from . import furniture as f
from .catalog import (
    CHAIR_ROOM_CM,
    DEFAULT_ANCHO,
    DEFAULT_LARGO,
    GROUP,
    MIN_CLEARANCE_CM,
    MIN_DEPTH_CM,
    TEMPLATE_ID,
    numeric_value,
    validate,
)
from .colors import (
    BLACK_METAL,
    BRASS,
    ELECTRONICS,
    FABRIC,
    FINISH,
    GAS_DAMPER,
    LED,
    PLYWOOD,
    RGB,
    STEEL,
    color,
)

__all__ = ["GROUP", "TEMPLATE_ID", "build"]

SIDES = ("izquierda", "derecha")


def effective_depth_cm(requested: float, corridor: float | None, folding: bool) -> float:
    """Depth of the piece (cm): the requested fondo, reduced so MIN_CLEARANCE_CM stay free in the corridor.

    The compact desk also needs CHAIR_ROOM_CM in front for the chair. Never below MIN_DEPTH_CM.
    """
    if corridor is None:
        return requested
    room = corridor - MIN_CLEARANCE_CM - (0.0 if folding else CHAIR_ROOM_CM)
    return max(MIN_DEPTH_CM, min(requested, room))


def build(params: dict[str, str]) -> tuple[Compound, dict[str, str]]:
    """Build one combination.

    Returns the assembly (millimetres, +Z up, origin on the floor at the centre of the desk) and a map
    node name -> Spanish label. Hierarchy: root -> `Escritorio`, `Cajon` (only if cajon=con), `Silla` -> leaves.

    `largo` (desk width, X) and `ancho` (desk depth / fondo, Y) are optional numbers in cm; when absent
    they fall back to the default size.
    """
    validate(params)
    largo_cm = numeric_value(params, "largo")
    ancho_cm = numeric_value(params, "ancho")
    folding = params["tipo"] == "abatible"
    width = (largo_cm if largo_cm is not None else DEFAULT_LARGO) * 10.0
    depth = (
        effective_depth_cm(
            ancho_cm if ancho_cm is not None else DEFAULT_ANCHO, numeric_value(params, "pasillo"), folding
        )
        * 10.0
    )
    dims = f.DeskDims(width=width, depth=depth)
    finish = FINISH[params["acabado"]]
    labels: dict[str, str] = {}

    def leaf(shape: Shape, name: str, label: str, rgb: RGB) -> Shape:
        shape.label = name
        shape.color = color(rgb)
        labels[name] = label
        return shape

    def group(name: str, label: str, children: list[Shape]) -> Compound:
        sub = Compound(children=children)
        sub.label = name
        labels[name] = label
        return sub

    if folding:
        children = _folding_table(params, width, depth, finish, leaf, group)
        return _finish(children, labels, width, depth, params)

    # Desk.
    desk: list[Shape] = [leaf(f.desk_top(dims), "Tablero_Escritorio", "Tablero del escritorio", finish)]
    corners = ("delantera izquierda", "delantera derecha", "trasera izquierda", "trasera derecha")
    for i, shape in enumerate(f.desk_legs(dims), start=1):
        desk.append(leaf(shape, f"Pata_Escritorio_{i}", f"Pata {corners[i - 1]} del escritorio", finish))
    for i, shape in enumerate(f.desk_side_rails(dims)):
        desk.append(
            leaf(shape, f"Larguero_Lateral_{i + 1}", f"Larguero lateral {SIDES[i]} del escritorio", finish)
        )
    desk.append(leaf(f.desk_back_rail(dims), "Larguero_Trasero", "Larguero trasero del escritorio", finish))
    for i, shape in enumerate(f.desk_screws(dims), start=1):
        desk.append(leaf(shape, f"Tornillo_M6_{i}", f"Tornillo M6 del escritorio {i}", STEEL))
    children: list[Shape] = [group("Escritorio", "Escritorio", desk)]

    # Optional drawer unit.
    if params["cajon"] == "con":
        drw = f.drawer_unit(dims)
        children.append(
            group(
                "Cajon",
                "Cajón",
                [
                    leaf(drw.carcass, "Estructura_Cajon", "Estructura del cajón", finish),
                    leaf(drw.front, "Frente_Cajon", "Frente del cajón", finish),
                    leaf(drw.box, "Caja_Cajon", "Caja interior del cajón", PLYWOOD),
                    leaf(drw.handle, "Tirador_Cajon", "Tirador del cajón", STEEL),
                ],
            )
        )

    # Chair.
    chair: list[Shape] = [leaf(f.chair_seat(dims), "Asiento_Silla", "Asiento de la silla", FABRIC)]
    for i, shape in enumerate(f.chair_legs(dims), start=1):
        chair.append(leaf(shape, f"Pata_Silla_{i}", f"Pata {corners[i - 1]} de la silla", BLACK_METAL))
    for i, shape in enumerate(f.chair_back_posts(dims)):
        chair.append(
            leaf(shape, f"Poste_Silla_{i + 1}", f"Poste {SIDES[i]} del respaldo de la silla", BLACK_METAL)
        )
    chair.append(leaf(f.chair_backrest(dims), "Respaldo_Silla", "Respaldo de la silla", FABRIC))
    children.append(group("Silla", "Silla", chair))
    if params["accesorios"] == "luzusb":
        children.append(_accessories(width, depth, False, leaf, group))
    return _finish(children, labels, width, depth, params)


def _finish(
    children: list[Shape], labels: dict[str, str], width: float, depth: float, params: dict[str, str]
) -> tuple[Compound, dict[str, str]]:
    root = Compound(children=children)
    root.label = (
        f"Interior_{width:g}x{depth:g}_{params['tipo']}_{params['cajon']}_{params['acabado']}"
        f"_{params['accesorios']}"
    )
    return root, labels


def _accessories(width, depth, folding, leaf, group):  # type: ignore[no-untyped-def]
    return group(
        "Accesorios",
        "Accesorios electrónicos",
        [
            leaf(g.led_strip(width, depth, folding), "Tira_LED", "Tira LED de baja potencia", LED),
            leaf(g.usb_port(width, depth, folding), "Puerto_USB_C", "Puerto de carga USB-C empotrado", ELECTRONICS),
        ],
    )


def _folding_table(params, width, depth, finish, leaf, group):  # type: ignore[no-untyped-def]
    """Wall-folding table: wall panel, folding top, hinges, arms, gas dampers, optional drawer and accessories."""
    table = [
        leaf(g.wall_panel(width, depth), "Panel_Pared", "Panel de fijación a la pared", finish),
        leaf(g.folding_top(width, depth), "Tablero_Abatible", "Tablero abatible", finish),
    ]
    for i, shape in enumerate(g.hinges(width, depth), start=1):
        table.append(leaf(shape, f"Bisagra_Industrial_{i}", f"Bisagra industrial {i}", BRASS))
    for i, shape in enumerate(g.arms(width, depth)):
        table.append(leaf(shape, f"Brazo_Plegable_{i + 1}", f"Brazo plegable {SIDES[i]}", STEEL))
    for i, shape in enumerate(g.dampers(width, depth)):
        table.append(leaf(shape, f"Amortiguador_Gas_{i + 1}", f"Amortiguador de gas {SIDES[i]}", GAS_DAMPER))
    children = [group("Mesa_Abatible", "Mesa abatible de pared", table)]
    if params["cajon"] == "con":
        drw = g.wall_drawer(width, depth)
        children.append(
            group(
                "Cajon",
                "Cajón",
                [
                    leaf(drw.carcass, "Estructura_Cajon", "Estructura del cajón", finish),
                    leaf(drw.front, "Frente_Cajon", "Frente del cajón", finish),
                    leaf(drw.box, "Caja_Cajon", "Caja interior del cajón", PLYWOOD),
                    leaf(drw.handle, "Tirador_Cajon", "Tirador del cajón", STEEL),
                ],
            )
        )
    if params["accesorios"] == "luzusb":
        children.append(_accessories(width, depth, True, leaf, group))
    return children
