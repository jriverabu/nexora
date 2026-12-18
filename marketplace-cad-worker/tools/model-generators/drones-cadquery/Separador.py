import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DEL SEPARADOR Y ENCAJE DE BRAZO
# ==============================================================================
PARAMS = {
    # Dimensiones principales del separador (mm)
    "outer_size": 30.5,          # Dimensiones exteriores 30.5 x 30.5 mm
    "t_spacer": 6.0,             # Espesor en Z (igual al brazo: 6.0 mm)
    "d_center_hole": 7.0,        # Diámetro agujero circular central

    # Distancias mínimas borde-a-borde desde el agujero central (mm)
    "gap_center_to_pocket": 4.0, # Distancia mínima al asentamiento del brazo (3.5 + 4.0 = 7.5 mm)
    "gap_center_to_slot": 6.5,   # Distancia mínima a ranuras rectas (3.5 + 6.5 = 10.0 mm)
    "w_straight_slot": 2.5,      # Ancho de las 4 ranuras rectas

    # Geometría heredada de la raíz del brazo para encaje exacto
    "root_hole_spacing": 7.5,    # Separación entre agujero 1 y agujero 2
    "root_tip_dist": 4.5,        # Distancia centro agujero 2 a punta del brazo
    "w_root_tip": 4.3,           # Ancho en punta del brazo
    "w_root_max": 12.0,          # Ancho máximo en raíz del brazo
    "fit_clearance": 0.15,       # Holgura de encaje por lado (mm)

    # Configuración geométrica:
    # 45.0° en ambos ejes = True X simétrico
    # Ej. angle_front_deg = 65.0 = Variante Deadcat usando los mismos 4 brazos rectos
    "angle_front_deg": 45.0,     # Ángulo alojamientos delanteros (desde eje vertical Y)
    "angle_rear_deg": 45.0,      # Ángulo alojamientos traseros (desde eje vertical Y)
}


def _perfil_bolsillo_brazo(r_pocket, d_tip, d_holes, y_tip, y_max, r_out_max):
    """Genera el polígono 2D del alojamiento con punta redondeada tangente al brazo."""
    alpha = math.atan2(y_max - y_tip, d_holes + d_tip)
    r_arc = (y_tip * math.cos(alpha)) / (1.0 - math.sin(alpha))
    uc = r_pocket + r_arc
    ut = uc - r_arc * math.sin(alpha)
    vt = r_arc * math.cos(alpha)

    u_max = r_pocket + d_tip + d_holes  # 7.5 + 4.5 + 7.5 = 19.5 mm
    slope = (y_max - y_tip) / (d_holes + d_tip)
    y_exit = y_max + slope * (r_out_max - u_max)

    return (
        cq.Workplane("XY")
        .moveTo(ut, -vt)
        .lineTo(r_out_max, -y_exit)
        .lineTo(r_out_max, y_exit)
        .lineTo(ut, vt)
        .threePointArc((r_pocket, 0.0), (ut, -vt))
        .close()
    )


def crear_separador_central() -> cq.Workplane:
    """Genera el sólido 3D paramétrico del separador de bloqueo en X / Deadcat."""
    L = PARAMS["outer_size"]
    half_L = L / 2.0
    t = PARAMS["t_spacer"]
    r_center = PARAMS["d_center_hole"] / 2.0

    # Radios clave calculados desde el centro (0,0)
    r_pocket = r_center + PARAMS["gap_center_to_pocket"]   # 3.5 + 4.0 = 7.5 mm
    r_slot_in = r_center + PARAMS["gap_center_to_slot"]    # 3.5 + 6.5 = 10.0 mm
    w_slot = PARAMS["w_straight_slot"]                     # 2.5 mm

    # 1. Bloque base 30.5 x 30.5 mm con ligero rebaje central junto a las ranuras
    rebaje = 0.65
    w_zona_ranura = (w_slot / 2.0) + 3.2
    pts_ext = [
        (w_zona_ranura, half_L - rebaje),
        (half_L - 4.0, half_L),
        (half_L, half_L),
        (half_L, half_L - 4.0),
        (half_L - rebaje, w_zona_ranura),
    ]

    poly_base = []
    poly_base.extend(pts_ext)
    poly_base.extend([(x, -y) for (x, y) in reversed(pts_ext)])
    poly_base.extend([(-x, -y) for (x, y) in pts_ext])
    poly_base.extend([(-x, y) for (x, y) in reversed(pts_ext)])

    separador = cq.Workplane("XY").polyline(poly_base).close().extrude(t)

    # 2. Agujero circular central (7.0 mm)
    separador = separador.faces(">Z").workplane().hole(PARAMS["d_center_hole"])

    # 3. Cortar los 4 alojamientos diagonales para la raíz de los brazos
    clr = PARAMS["fit_clearance"]
    y_tip_c = (PARAMS["w_root_tip"] / 2.0) + clr
    y_max_c = (PARAMS["w_root_max"] / 2.0) + clr
    r_out_max = half_L * math.sqrt(2.0) + 6.0

    af = PARAMS["angle_front_deg"]
    ar = PARAMS["angle_rear_deg"]
    # Ángulos estándar respecto al eje +X
    angulos_brazos = [
        90.0 - af,    # Delantero derecho (45° en True X)
        90.0 + af,    # Delantero izquierdo (135° en True X)
        270.0 - ar,   # Trasero izquierdo (225° en True X)
        270.0 + ar,   # Trasero derecho (315° en True X)
    ]

    for ang_deg in angulos_brazos:
        bolsillo_2d = _perfil_bolsillo_brazo(
            r_pocket=r_pocket,
            d_tip=PARAMS["root_tip_dist"],
            d_holes=PARAMS["root_hole_spacing"],
            y_tip=y_tip_c,
            y_max=y_max_c,
            r_out_max=r_out_max,
        )
        corte_brazo = (
            bolsillo_2d.extrude(t + 2.0)
            .translate((0.0, 0.0, -1.0))
            .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), ang_deg)
        )
        separador = separador.cut(corte_brazo)

    # 4. Cortar las 4 ranuras rectas (2.5 mm ancho, borde interno a 10.0 mm del centro)
    # Si en Deadcat (af > 54°) el bolsillo delantero invade los lados, se omiten las ranuras laterales
    angulos_ranuras = [90.0, 270.0]
    if af <= 54.0 and ar <= 54.0:
        angulos_ranuras.extend([0.0, 180.0])

    slot_len = 22.0
    r_slot_center = r_slot_in + (slot_len / 2.0)  # Punta interna queda exactamente en r_slot_in = 10.0 mm

    for ang_deg in angulos_ranuras:
        rad = math.radians(ang_deg)
        sx = r_slot_center * math.cos(rad)
        sy = r_slot_center * math.sin(rad)
        separador = (
            separador.faces(">Z")
            .workplane()
            .pushPoints([(sx, sy)])
            .slot2D(slot_len, w_slot, angle=ang_deg)
            .cutThruAll()
        )

    # 5. Redondeo suave en las esquinas exteriores de los 8 lóbulos
    try:
        bordes_ext = [
            e for e in separador.edges("|Z").vals()
            if math.hypot(e.Center().x, e.Center().y) > (half_L - 1.5)
        ]
        if bordes_ext:
            separador = separador.newObject(bordes_ext).fillet(0.8)
    except Exception:
        pass

    return separador


# ==============================================================================
# 2. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
separador_3d = crear_separador_central()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
modo_tag = "TrueX" if PARAMS["angle_front_deg"] == PARAMS["angle_rear_deg"] else "Deadcat"
nombre_archivo = f"02_separador_{modo_tag}.step"
ruta_step = os.path.join(carpeta_salida, nombre_archivo)

cq.exporters.export(separador_3d, ruta_step)
print(f"Separador exportado correctamente en: {ruta_step}")

if "show_object" in globals():
    show_object(separador_3d, name=f"Separador_{modo_tag}", options={"color": "dimgray"})