import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DEL BRAZO RECTO (TRUE X / TRASERO DEADCAT)
# ==============================================================================
PARAMS = {
    # Cambiar a 3.0, 4.0 o 5.0 pulgadas según el tamaño deseado
    "prop_inch": 5.0,

    # None = escala automáticamente (5"=91.5, 4"=72.0, 3"=53.0 mm)
    "L_motor_raiz1_manual": None,

    # False = cabezal estándar 33 mm | True = escala el cabezal en 3" y 4"
    "scale_clover_head": False,

    # Espesor del brazo en Z (mm - mantener en 6.0 mm para compatibilidad con núcleo)
    "t_arm": 6.0,

    # Cotas de la raíz (unión al núcleo - distancias entre centros)
    "d_root_hole": 3.0,        # Diámetro de los 2 agujeros de anclaje
    "root_hole_spacing": 7.5,  # Distancia entre centros: agujero 1 y agujero 2
    "root_tip_dist": 4.5,      # Distancia desde centro agujero 2 al borde de punta
    "w_root_tip": 4.3,         # Ancho de referencia en la punta de la raíz
    "w_root_max": 12.0,        # Ancho máximo en la raíz (a la altura del agujero 1)

    # Cuello del brazo
    "w_neck_min": 9.0,         # Ancho mínimo antes de ensancharse al trébol

    # Cabezal del motor (Trébol)
    "d_motor_center": 7.0,     # Diámetro agujero central del motor
    "slot_length": 4.5,        # Largo total de extremo a extremo de cada ranura
    "slot_width": 3.0,         # Ancho de cada ranura (diámetro de extremos)
    "slot_min_gap": 3.0,       # Distancia mínima borde a borde (centro <-> ranura)
    "w_clover_lobe": 9.0,      # Ancho exterior de cada lóbulo del trébol
    "r_clover_fillet": 6.0,    # Radio de redondeo interno entre lóbulos y cuello
    "d_clover_outer": 33.0,    # Envolvente externa de extremo a extremo del trébol
}

# ==============================================================================
# 2. CÁLCULO DE RELACIONES PARAMÉTRICAS Y TANGENCIAS 2D EXACTAS
# ==============================================================================
LONGITUDES_BASE = {3.0: 53.0, 4.0: 72.0, 5.0: 91.5}

if PARAMS["L_motor_raiz1_manual"] is not None:
    L_M_R1 = float(PARAMS["L_motor_raiz1_manual"])
else:
    L_M_R1 = LONGITUDES_BASE.get(
        float(PARAMS["prop_inch"]),
        round(19.25 * float(PARAMS["prop_inch"]) - 4.75, 2),
    )

HEAD_SCALE = (float(PARAMS["prop_inch"]) / 5.0) if PARAMS["scale_clover_head"] else 1.0


def _arco_entre_circulos(c1, r1, c2, r2, rf, ref_centro):
    """Calcula puntos de tangencia y punto medio de un arco de empalme externo."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux

    a = r1 + rf
    b = r2 + rf
    du = (a * a - b * b + dist * dist) / (2.0 * dist)
    h = math.sqrt(max(0.0, a * a - du * du))

    cf1 = (c1[0] + du * ux + h * nx, c1[1] + du * uy + h * ny)
    cf2 = (c1[0] + du * ux - h * nx, c1[1] + du * uy - h * ny)
    d1 = math.hypot(cf1[0] - ref_centro[0], cf1[1] - ref_centro[1])
    d2 = math.hypot(cf2[0] - ref_centro[0], cf2[1] - ref_centro[1])
    cf = cf1 if d1 >= d2 else cf2

    t1 = (c1[0] + (r1 / a) * (cf[0] - c1[0]), c1[1] + (r1 / a) * (cf[1] - c1[1]))
    t2 = (c2[0] + (r2 / b) * (cf[0] - c2[0]), c2[1] + (r2 / b) * (cf[1] - c2[1]))

    mx, my = (t1[0] + t2[0]) / 2.0 - cf[0], (t1[1] + t2[1]) / 2.0 - cf[1]
    mlen = math.hypot(mx, my)
    mid = (cf[0] + rf * (mx / mlen), cf[1] + rf * (my / mlen))
    return t1, mid, t2


def _arco_linea_circulo(p_ini, p_fin, c_lob, r_lob, rf):
    """Calcula la transición tangente exacta entre la línea del cuello y el lóbulo."""
    dx, dy = p_fin[0] - p_ini[0], p_fin[1] - p_ini[1]
    l_seg = math.hypot(dx, dy)
    ux, uy = dx / l_seg, dy / l_seg
    nx, ny = uy, -ux

    wx = (p_ini[0] + rf * nx) - c_lob[0]
    wy = (p_ini[1] + rf * ny) - c_lob[1]
    wu = wx * ux + wy * uy
    w2 = wx * wx + wy * wy
    req = r_lob + rf

    disc = max(0.0, wu * wu - (w2 - req * req))
    s = -wu - math.sqrt(disc)

    t_lin = (p_ini[0] + s * ux, p_ini[1] + s * uy)
    cf = (t_lin[0] + rf * nx, t_lin[1] + rf * ny)
    t_lob = (
        c_lob[0] + (r_lob / req) * (cf[0] - c_lob[0]),
        c_lob[1] + (r_lob / req) * (cf[1] - c_lob[1]),
    )

    mx, my = (t_lin[0] + t_lob[0]) / 2.0 - cf[0], (t_lin[1] + t_lob[1]) / 2.0 - cf[1]
    mlen = math.hypot(mx, my)
    mid = (cf[0] + rf * (mx / mlen), cf[1] + rf * (my / mlen))
    return t_lin, mid, t_lob


def _arco_punta_raiz(x_r1, y_max, d_tip, y_tip):
    """Calcula el arco tangente de la punta inferior respetando x = -d_tip."""
    alpha = math.atan2(y_max - y_tip, x_r1 + d_tip)
    r_tip = (y_tip * math.cos(alpha)) / (1.0 - math.sin(alpha))
    xc = -d_tip + r_tip
    xt = xc - r_tip * math.sin(alpha)
    yt = r_tip * math.cos(alpha)
    return (xt, -yt), (-d_tip, 0.0), (xt, yt)


# ==============================================================================
# 3. GENERADOR DEL BRAZO RECTO
# ==============================================================================
def crear_brazo_recto() -> cq.Workplane:
    """Genera el sólido 3D paramétrico del brazo recto con origen (0,0) en agujero 2."""
    t = PARAMS["t_arm"]
    d_r = PARAMS["root_hole_spacing"]      # 7.5 mm
    d_tip = PARAMS["root_tip_dist"]        # 4.5 mm
    x_r1 = d_r                             # 7.5 mm
    x_motor = x_r1 + L_M_R1
    centro_motor = (x_motor, 0.0)

    r_clover_out = (PARAMS["d_clover_outer"] * HEAD_SCALE) / 2.0
    r_lobe = (PARAMS["w_clover_lobe"] * HEAD_SCALE) / 2.0
    rf = PARAMS["r_clover_fillet"] * HEAD_SCALE
    lobe_reach = r_clover_out - r_lobe

    def pos_lobulo(ang_deg):
        rad = math.radians(ang_deg)
        return (x_motor + lobe_reach * math.cos(rad), lobe_reach * math.sin(rad))

    def punta_lobulo(ang_deg):
        rad = math.radians(ang_deg)
        return (x_motor + r_clover_out * math.cos(rad), r_clover_out * math.sin(rad))

    c_45 = pos_lobulo(45.0)
    c_135 = pos_lobulo(135.0)
    c_225 = pos_lobulo(225.0)
    c_315 = pos_lobulo(315.0)

    t225_out, m_val_bot, t315_in = _arco_entre_circulos(c_225, r_lobe, c_315, r_lobe, rf, centro_motor)
    t315_out, m_val_fro, t45_in = _arco_entre_circulos(c_315, r_lobe, c_45, r_lobe, rf, centro_motor)
    t45_out, m_val_top, t135_in = _arco_entre_circulos(c_45, r_lobe, c_135, r_lobe, rf, centro_motor)

    p_raiz_bot = (x_r1, -PARAMS["w_root_max"] / 2.0)
    p_cuello_ref = (x_motor - 18.0 * HEAD_SCALE, -PARAMS["w_neck_min"] / 2.0)
    t_cuello_bot, m_cuello_bot, t225_in = _arco_linea_circulo(p_raiz_bot, p_cuello_ref, c_225, r_lobe, rf)

    t_cuello_top = (t_cuello_bot[0], -t_cuello_bot[1])
    m_cuello_top = (m_cuello_bot[0], -m_cuello_bot[1])
    t135_out = (t225_in[0], -t225_in[1])

    p_tip_bot, p_tip_mid, p_tip_top = _arco_punta_raiz(
        x_r1,
        PARAMS["w_root_max"] / 2.0,
        d_tip,
        PARAMS["w_root_tip"] / 2.0,
    )

    brazo = (
        cq.Workplane("XY")
        .moveTo(p_tip_bot[0], p_tip_bot[1])
        .lineTo(p_raiz_bot[0], p_raiz_bot[1])
        .lineTo(t_cuello_bot[0], t_cuello_bot[1])
        .threePointArc(m_cuello_bot, t225_in)
        .threePointArc(punta_lobulo(225.0), t225_out)
        .threePointArc(m_val_bot, t315_in)
        .threePointArc(punta_lobulo(315.0), t315_out)
        .threePointArc(m_val_fro, t45_in)
        .threePointArc(punta_lobulo(45.0), t45_out)
        .threePointArc(m_val_top, t135_in)
        .threePointArc(punta_lobulo(135.0), t135_out)
        .threePointArc(m_cuello_top, t_cuello_top)
        .lineTo(x_r1, PARAMS["w_root_max"] / 2.0)
        .lineTo(p_tip_top[0], p_tip_top[1])
        .threePointArc(p_tip_mid, p_tip_bot)
        .close()
        .extrude(t)
    )

    brazo = (
        brazo.faces(">Z")
        .workplane()
        .pushPoints([(0.0, 0.0), (x_r1, 0.0)])
        .hole(PARAMS["d_root_hole"])
    )

    brazo = (
        brazo.faces(">Z")
        .workplane()
        .pushPoints([(x_motor, 0.0)])
        .hole(PARAMS["d_motor_center"] * HEAD_SCALE)
    )

    slot_len = PARAMS["slot_length"] * HEAD_SCALE
    slot_wid = PARAMS["slot_width"] * HEAD_SCALE
    r_inner_edge = (PARAMS["d_motor_center"] * HEAD_SCALE) / 2.0 + (PARAMS["slot_min_gap"] * HEAD_SCALE)
    r_slot_center = r_inner_edge + (slot_len / 2.0)

    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang_deg)
        sx = x_motor + r_slot_center * math.cos(rad)
        sy = r_slot_center * math.sin(rad)
        brazo = (
            brazo.faces(">Z")
            .workplane()
            .pushPoints([(sx, sy)])
            .slot2D(slot_len, slot_wid, angle=ang_deg)
            .cutThruAll()
        )

    return brazo


# ==============================================================================
# 4. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
brazo_recto_3d = crear_brazo_recto()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
pulg = int(PARAMS["prop_inch"])
nombre_archivo = f"01a_brazo_recto_{pulg}in.step"
ruta_step = os.path.join(carpeta_salida, nombre_archivo)

cq.exporters.export(brazo_recto_3d, ruta_step)
print(f"Brazo recto ({pulg}\" | L={L_M_R1} mm) exportado en: {ruta_step}")

if "show_object" in globals():
    show_object(brazo_recto_3d, name=f"Brazo_Recto_{pulg}in", options={"color": "steelblue"})