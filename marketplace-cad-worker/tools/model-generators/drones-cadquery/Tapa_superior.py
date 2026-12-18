import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DE LA TAPA SUPERIOR
# ==============================================================================
PARAMS = {
    # Espesor de la placa en Z (mm)
    "t_plate": 3.0,

    # Cotas longitudinales heredadas del núcleo (origen 0,0 en el centro de la X)
    "y_rear": 81.40,               # Borde trasero (superior en 2D)
    "y_front": -77.44,             # Borde delantero (inferior en 2D)

    # Anchos por sección (mm)
    "w_rear": 27.0,                # Ancho sección trasera
    "w_mid": 36.0,                 # Ancho sección central ensanchada
    "w_front": 28.0,               # Ancho sección delantera

    # Ubicación longitudinal de la zona central ancha (36 mm) y su transición
    "y_mid_rear": 20.0,            # Inicio tramo recto de 36 mm (lado trasero)
    "y_mid_front": -24.0,          # Fin tramo recto de 36 mm (lado delantero)
    "transition_len": 10.0,        # Longitud de rampa de transición de ancho

    # Radios de redondeo exterior (mm)
    "r_rear_corner": 4.5,          # Esquinas traseras (concéntricas a agujeros 3 mm)
    "r_front_corner": 3.0,         # Esquinas delanteras exteriores
    "r_transition": 4.0,           # Empalmes suaves en cambios de ancho (27-36-28)
    "r_cam_cutout": 3.0,           # Redondeo interior del recorte amplio delantero

    # Abertura en U trasera (6.5 x 8.87 mm - igual a placa trasera)
    "u_rear_w": 6.5,
    "u_rear_depth": 8.87,

    # Recorte amplio delantero (14.0 x 13.26 mm)
    "cam_cutout_w": 14.0,
    "cam_cutout_depth": 13.26,

    # Los 8 agujeros de 3.0 mm alineados con las placas del núcleo
    "d_standoff_hole": 3.0,
    "rear_hole_x": 9.0,            # 13.5 - 4.5 mm
    "rear_hole_y_high": 76.90,     # 81.40 - 4.5 mm
    "rear_hole_y_low": 32.90,      # 76.90 - 44.0 mm
    "front_hole_x": 10.0,          # 14.0 - 2.5 - 1.5 mm
    "front_hole_y_high": -42.88,   # -77.44 + 34.56 mm
    "front_hole_y_low": -72.88,    # -77.44 + 4.56 mm

    # Las 2 ranuras rectangulares delanteras (2.0 x 10.0 mm - igual a placa inferior)
    "slot_w": 2.0,
    "slot_h": 10.0,
    "slot_side_gap": 2.4,
    "slot_front_gap": 14.56,
}


def crear_tapa_superior() -> cq.Workplane:
    """Genera el sólido 3D paramétrico de la tapa superior."""
    t = PARAMS["t_plate"]
    y_rear = PARAMS["y_rear"]
    y_front = PARAMS["y_front"]

    hx_rear = PARAMS["w_rear"] / 2.0      # 13.50 mm
    hx_mid = PARAMS["w_mid"] / 2.0        # 18.00 mm
    hx_front = PARAMS["w_front"] / 2.0    # 14.00 mm

    ym_r = PARAMS["y_mid_rear"]           # 20.0 mm
    ym_f = PARAMS["y_mid_front"]          # -24.0 mm
    t_len = PARAMS["transition_len"]      # 10.0 mm

    # Abertura en U trasera
    hu = PARAMS["u_rear_w"] / 2.0               # 3.25 mm
    y_u_bot = y_rear - PARAMS["u_rear_depth"]   # 72.53 mm
    y_u_arc = y_u_bot + hu                      # 75.78 mm

    # Recorte amplio delantero
    hcam = PARAMS["cam_cutout_w"] / 2.0                 # 7.00 mm
    y_cam_top = y_front + PARAMS["cam_cutout_depth"]    # -64.18 mm

    # 1. Contorno exterior cerrado (sentido antihorario desde borde delantero derecho)
    tapa = (
        cq.Workplane("XY")
        .moveTo(hcam, y_front)
        .lineTo(hx_front, y_front)
        .lineTo(hx_front, ym_f - t_len)
        .lineTo(hx_mid, ym_f)
        .lineTo(hx_mid, ym_r)
        .lineTo(hx_rear, ym_r + t_len)
        .lineTo(hx_rear, y_rear)
        .lineTo(hu, y_rear)
        .lineTo(hu, y_u_arc)
        .threePointArc((0.0, y_u_bot), (-hu, y_u_arc))
        .lineTo(-hu, y_rear)
        .lineTo(-hx_rear, y_rear)
        .lineTo(-hx_rear, ym_r + t_len)
        .lineTo(-hx_mid, ym_r)
        .lineTo(-hx_mid, ym_f)
        .lineTo(-hx_front, ym_f - t_len)
        .lineTo(-hx_front, y_front)
        .lineTo(-hcam, y_front)
        .lineTo(-hcam, y_cam_top)
        .lineTo(hcam, y_cam_top)
        .close()
        .extrude(t)
    )

    # 2. Aplicar redondeos por grupos geométricos
    def _filtrar_bordes(predicado):
        return [e for e in tapa.edges("|Z").vals() if predicado(e.Center())]

    # Esquinas traseras (4.5 mm)
    e_rear = _filtrar_bordes(lambda c: abs(c.y - y_rear) < 0.2 and abs(abs(c.x) - hx_rear) < 0.2)
    if e_rear:
        tapa = tapa.newObject(e_rear).fillet(PARAMS["r_rear_corner"])

    # Esquinas delanteras exteriores (3.0 mm)
    e_front = _filtrar_bordes(lambda c: abs(c.y - y_front) < 0.2 and abs(abs(c.x) - hx_front) < 0.2)
    if e_front:
        tapa = tapa.newObject(e_front).fillet(PARAMS["r_front_corner"])

    # Esquinas interiores del recorte amplio delantero (3.0 mm)
    e_cam = _filtrar_bordes(lambda c: abs(c.y - y_cam_top) < 0.2 and abs(abs(c.x) - hcam) < 0.2)
    if e_cam:
        tapa = tapa.newObject(e_cam).fillet(PARAMS["r_cam_cutout"])

    # Transiciones suaves de ancho 28 -> 36 -> 27 mm (4.0 mm)
    y_trans = (ym_f - t_len, ym_f, ym_r, ym_r + t_len)
    e_trans = _filtrar_bordes(lambda c: any(abs(c.y - yt) < 0.2 for yt in y_trans) and abs(c.x) > 10.0)
    if e_trans:
        tapa = tapa.newObject(e_trans).fillet(PARAMS["r_transition"])

    # 3. Los 8 agujeros de 3.0 mm alineados con el núcleo
    xr = PARAMS["rear_hole_x"]
    xf = PARAMS["front_hole_x"]
    agujeros = [
        (xr, PARAMS["rear_hole_y_high"]),
        (-xr, PARAMS["rear_hole_y_high"]),
        (xr, PARAMS["rear_hole_y_low"]),
        (-xr, PARAMS["rear_hole_y_low"]),
        (xf, PARAMS["front_hole_y_high"]),
        (-xf, PARAMS["front_hole_y_high"]),
        (xf, PARAMS["front_hole_y_low"]),
        (-xf, PARAMS["front_hole_y_low"]),
    ]
    tapa = (
        tapa.faces(">Z")
        .workplane()
        .pushPoints(agujeros)
        .hole(PARAMS["d_standoff_hole"])
    )

    # 4. Las 2 ranuras rectangulares delanteras de 2.0 x 10.0 mm
    sw = PARAMS["slot_w"]
    sh = PARAMS["slot_h"]
    x_slot = hx_front - PARAMS["slot_side_gap"] - (sw / 2.0)        # 10.60 mm
    y_slot = y_front + PARAMS["slot_front_gap"] + (sh / 2.0)        # -57.88 mm

    for sx in (x_slot, -x_slot):
        ranura = (
            cq.Workplane("XY")
            .center(sx, y_slot)
            .rect(sw, sh)
            .extrude(t + 2.0)
            .translate((0, 0, -1.0))
        )
        tapa = tapa.cut(ranura)

    return tapa


# ==============================================================================
# 2. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
tapa_sup_3d = crear_tapa_superior()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ruta_step = os.path.join(carpeta_salida, "04_tapa_superior.step")

cq.exporters.export(tapa_sup_3d, ruta_step)
print(f"Tapa superior exportada correctamente en: {ruta_step}")

if "show_object" in globals():
    show_object(tapa_sup_3d, name="Tapa_Superior", options={"color": "steelblue"})