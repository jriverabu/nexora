"""Mechatronic data sheet (ficha técnica mecatrónica) of a product: the electric and electronic components
that go with the mechanical design, and the centre of gravity of the modelled geometry.

The component table is a DESIGN REFERENCE by product template and configuration: typical specifications that
the mechatronics team must confirm against the supplier's data sheet before buying. Nothing here is a measured
or quoted value. The centre of gravity IS computed, from the meshes of the 3D model (uniform density).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

import numpy as np

from catalog_builder.mesh import Model

Row = tuple[str, str, str]  # (component, specification, quantity)

NOTE = (
    "Referencia de diseño: especificaciones típicas por configuración. Confirmar con la hoja de datos del "
    "proveedor antes de comprar."
)


def _drone(params: Mapping[str, str]) -> list[Row]:
    prop = params.get("helice", "5")
    motor, kv, esc, cells, mah = {
        "3": ("1404", "3000-3600 KV", "20 A 4 en 1", "4S", "450-650 mAh"),
        "4": ("2004", "2800-3300 KV", "30 A 4 en 1", "4S", "850-1100 mAh"),
        "5": ("2306", "1900-2450 KV", "45 A 4 en 1", "4S-6S", "1300-1500 mAh"),
    }.get(prop, ("2306", "1900-2450 KV", "45 A 4 en 1", "4S-6S", "1300-1500 mAh"))
    layout = {"deadcat": "Dead cat", "hexa": "Hexacóptero"}.get(params.get("configuracion", ""), "True X")
    hexa = params.get("configuracion") == "hexa"
    n = "6" if hexa else "4"
    if hexa:
        esc = esc.replace("4 en 1", "6 canales (2 de 3 en 1)")
    extra: list[Row] = []
    if params.get("brazos") == "plegables":
        extra.append(("Brazos plegables", "Pivote M3 con seguro por tornillo en cada brazo", n))
    if params.get("bahia") == "con":
        extra += [
            ("Bahía de carga útil", "Bandeja bajo la placa inferior, carga de diseño hasta 150 g", "1"),
            (
                "Gimbal / sensor de carga",
                "Gimbal de 2 ejes o sensor ligero (cámara de inspección, LiDAR)",
                "1",
            ),
        ]
    return [
        ("Motores brushless", f"Estator {motor}, {kv}", n),
        ("Hélices", f"{prop} pulgadas, tripala", n),
        ("Variador (ESC)", esc, "1"),
        ("Controlador de vuelo", "F4/F7, montaje 30,5 x 30,5 mm, giroscopio ICM-42688", "1"),
        ("Batería LiPo", f"{cells}, {mah}", "1"),
        ("Configuración de brazos", layout, "-"),
        ("Cámara y transmisión de vídeo", "Cámara FPV + transmisor de vídeo con antena", "1"),
        *extra,
    ]


def _exterior(params: Mapping[str, str]) -> list[Row]:
    watts = {"4": "20 W", "6": "30 W", "8": "40 W"}.get(params.get("capacidad", "4"), "20 W")
    rows: list[Row] = [
        ("Panel solar", f"Monocristalino {watts}, 12 V", "1"),
        ("Controlador de carga", "MPPT/PWM 10 A, 12 V", "1"),
        ("Batería", "LiFePO4 12,8 V, 10 Ah", "1"),
        ("Cargador USB exterior", "Doble USB 5 V / 2,4 A, protección IP65", "2"),
        ("Iluminación LED", "Tira 12 V, 4,8 W/m, IP65", "1"),
    ]
    if params.get("sombrilla", "ninguna") != "ninguna":
        rows.append(("Sombrilla", "Mástil central, accionamiento manual", "1"))
    return rows


def _interior(params: Mapping[str, str]) -> list[Row]:
    rows: list[Row] = []
    if params.get("accesorios") == "luzusb":
        rows += [
            ("Iluminación LED", "Tira 12 V, 4,8 W/m, difusor", "1"),
            ("Puerto USB-C empotrado", "Carga 5 V / 3 A, encastrado en la superficie", "1"),
            ("Fuente de alimentación", "12 V, 2 A, entrada 110-240 V", "1"),
            ("Sensor de presencia", "PIR 5 V, enciende la luz al acercarse (opcional)", "1"),
        ]
    if params.get("tipo") == "abatible":
        rows += [
            ("Bisagras industriales", "Bisagra de acero, 2 por mesa, carga 40 kg", "2"),
            ("Amortiguador de gas", "Resorte de gas 100 N, recorrido 100 mm", "2"),
            ("Cerradura electromagnética", "12 V, 60 kg, bloquea el tablero plegado (opcional)", "1"),
        ]
    if params.get("cajon") == "con":
        rows.append(("Guías de cajón", "Extensión total, 35 kg", "1 par"))
    return rows


def _music(params: Mapping[str, str]) -> list[Row]:
    return [
        ("Peine musical", "18 notas, acero templado", "1"),
        ("Cilindro con pines", "Pines de latón, posiciones según la melodía", "1"),
        ("Tren de engranajes", "Reducción para movimiento a cuerda o motor", "1"),
        ("Motor", "Micromotor DC 3 V con reductor (opcional)", "1"),
    ]


_BY_TEMPLATE: Mapping[str, Callable[[Mapping[str, str]], list[Row]]] = {
    "drone-frame": _drone,
    "exterior-study": _exterior,
    "interior-study": _interior,
    "music-box": _music,
}


def datasheet_rows(template_id: str, params: Mapping[str, str]) -> tuple[Row, ...]:
    """Components of the product for this template and configuration; empty when the template is unknown."""
    build = _BY_TEMPLATE.get(template_id)
    return tuple(build(params)) if build else ()


def centre_of_gravity(model: Model) -> tuple[float, float, float] | None:
    """Centre of gravity of the geometry in mm, as an offset from the minimum corner of its bounding box.

    Volume-weighted centroid of the triangle meshes (signed tetrahedra against the origin, uniform density).
    Open or degenerate meshes fall back to the centre of the bounding box.
    """
    if not model.parts:
        return None
    total = 0.0
    weighted = np.zeros(3)
    for part in model.parts:
        tri = part.vertices[part.faces]  # (n, 3, 3)
        volumes = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0
        centroids = tri.sum(axis=1) / 4.0
        total += float(volumes.sum())
        weighted += (volumes[:, None] * centroids).sum(axis=0)
    low, high = model.bounds()
    centre = (low + high) / 2.0 if abs(total) < 1e-9 else weighted / total
    offset = centre - low
    return float(offset[0]), float(offset[1]), float(offset[2])


# Reference masses (g) of the drone components by propeller size; confirm against the supplier data sheets.
_MOTOR_G = {"3": 17.0, "4": 29.0, "5": 33.0}  # motor with propeller
_BATTERY_G = {"3": 48.0, "4": 95.0, "5": 190.0}
_FRAME_DENSITY = 1.6e-3  # g/mm3, carbon fibre plate
_PAYLOAD_G = 150.0


def _part_mass_centre(vertices: np.ndarray, faces: np.ndarray, density: float) -> tuple[float, np.ndarray]:
    tri = vertices[faces]
    volumes = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0
    total = float(volumes.sum())
    if abs(total) < 1e-9:
        low, high = vertices.min(axis=0), vertices.max(axis=0)
        return 0.0, (low + high) / 2.0
    centre = (volumes[:, None] * (tri.sum(axis=1) / 4.0)).sum(axis=0) / total
    return abs(total) * density, centre


def loaded_gravity(
    model: Model, template_id: str, params: Mapping[str, str], labels: Mapping[str, str]
) -> tuple[tuple[float, float, float], str] | None:
    """Centre of gravity of a drone with its components, from reference masses at their mounting points.

    The frame is weighed from its meshes (carbon fibre). Motors go at the arm tips (the farthest point of each
    angular sector around the centre), the battery on top of the core, the camera at its side plates and the
    payload in the bay. Returns the offset from the minimum corner of the bounding box and the note for the data
    sheet; None for other products.
    """
    if template_id != "drone-frame" or not model.parts:
        return None
    prop = params.get("helice", "5")
    n_arms = 6 if params.get("configuracion") == "hexa" else 4
    masses: list[tuple[float, np.ndarray]] = []
    frame_g = 0.0
    for part in model.parts:
        mass, centre = _part_mass_centre(part.vertices, part.faces, _FRAME_DENSITY)
        frame_g += mass
        masses.append((mass, centre))
    low, high = model.bounds()
    middle = (low + high) / 2.0
    allv = np.concatenate([p.vertices for p in model.parts])
    rel = allv[:, :2] - middle[:2]
    angle = np.arctan2(rel[:, 1], rel[:, 0])
    radius = np.hypot(rel[:, 0], rel[:, 1])
    top_z = float(allv[:, 2].max())
    motor_g = _MOTOR_G.get(prop, 33.0)
    for k in range(n_arms):
        lo = -np.pi + k * 2 * np.pi / n_arms
        sector = (angle >= lo) & (angle < lo + 2 * np.pi / n_arms)
        if not sector.any():
            continue
        tip = allv[sector][int(np.argmax(radius[sector]))]
        masses.append((motor_g, np.array([tip[0], tip[1], top_z])))
    core = np.array([middle[0], middle[1], top_z])
    masses.append((_BATTERY_G.get(prop, 190.0), core))
    masses.append(
        (20.0, np.array([middle[0], middle[1], (low[2] + high[2]) / 2.0]))
    )  # ESC + flight controller
    camera = [p for p in model.parts if "Camara" in p.name]
    if camera:
        cam_centre = np.concatenate([c.vertices for c in camera]).mean(axis=0)
        masses.append((35.0, cam_centre))
    payload_g = 0.0
    if params.get("bahia") == "con":
        bay = next((p for p in model.parts if p.name == "Bahia_Carga"), None)
        if bay is not None:
            payload_g = _PAYLOAD_G
            masses.append((payload_g, (bay.vertices.min(axis=0) + bay.vertices.max(axis=0)) / 2.0))
    total = float(sum(m for m, _c in masses))
    if total <= 0:
        return None
    weighted = np.zeros(3)
    for mass, point in masses:
        weighted += mass * point
    centre = weighted / total
    offset = centre - low
    shift = centre[:2] - middle[:2]
    note = (
        f"Con masas de referencia: bastidor {frame_g:.0f} g (fibra de carbono), {n_arms} motores de "
        f"{motor_g:.0f} g, batería {_BATTERY_G.get(prop, 190.0):.0f} g, electrónica y cámara"
        + (f", carga útil {payload_g:.0f} g" if payload_g else "")
        + f". Masa total {total:.0f} g. Desvío respecto al centro geométrico: "
        f"X {shift[0]:+.1f} mm, Y {shift[1]:+.1f} mm."
    )
    return (float(offset[0]), float(offset[1]), float(offset[2])), note
