import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DEL BRAZO DEADCAT (DELANTERO)
# ==============================================================================
PARAMS = {
    # Tamaño de hélice objetivo: 3.0, 4.0 o 5.0 pulgadas
    "prop_inch": 5.0,

    # None = escala automáticamente (5"=91.5, 4"=72.0, 3"=53.0 mm)
    "L_motor_raiz1_manual": None,

    # False = cabezal estándar 33 mm | True = escala el cabezal en 3" y 4"
    "scale_clover_head": False,

    # Ángulo optimizado (20.0°) para despejar cámara sin choque entre hélices
    "deadcat_bend_deg": 20.0,

    # Espesor del brazo en Z (mm - mantener en 6.0 mm para compatibilidad con núcleo)
    "t_arm": 6.0,

    # Cotas de la raíz (compatibles 1:1 con el separador 30.5 x 30.5 mm)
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
    "slot_width": 3.0,         # Ancho de cada ranura
    "slot_min_gap": 3.0,       # Distancia mínima borde a borde (centro <-> ranura)
    "w_clover_lobe": 9.0,      # Ancho exterior de cada lóbulo del trébol
    "r_clover_fillet": 6.0,    # Radio de redondeo interno entre lóbulos y cuello
    "d_clover_outer": 33.0,    # Envolvente externa de extremo a extremo del trébol
}

# ==============================================================================
# 2. FUNCIONES GEOMÉTRICAS AUXILIARES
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


def _interseccion_lineas(p1, p2, p3, p4):
    """Calcula la intersección 2D entre las rectas p1-p2 y p3-p4."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-9:
        return p2
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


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
# 3. GENERADOR DEL BRAZO DEADCAT
# ==============================================================================
def crear_brazo_deadcat() -> cq.Workplane:
    """Genera el sólido 3D paramétrico del brazo delantero Deadcat."""
    t = PARAMS["t_arm"]
    d_r = PARAMS["root_hole_spacing"]      # 7.5 mm
    d_tip = PARAMS["root_tip_dist"]        # 4.5 mm
    x_r1 = d_r                             # Pivote de quiebre en agujero 1 (7.5 mm)
    y_max = PARAMS["w_root_max"] / 2.0     # 6.0 mm
    y_tip = PARAMS["w_root_tip"] / 2.0     # 2.15 mm
    y_neck = PARAMS["w_neck_min"] / 2.0    # 4.5 mm
    ang_quiebre = PARAMS["deadcat_bend_deg"]

    rad_b = math.radians(ang_quiebre)
    ux, uy = math.cos(rad_b), math.sin(rad_b)
    nx, ny = -uy, ux

    def a_global(s, w):
        return (x_r1 + s * ux + w * nx, s * uy + w * ny)

    r_clover_out = (PARAMS["d_clover_outer"] * HEAD_SCALE) / 2.0
    r_lobe = (PARAMS["w_clover_lobe"] * HEAD_SCALE) / 2.0
    rf = PARAMS["r_clover_fillet"] * HEAD_SCALE
    lobe_reach = r_clover_out - r_lobe
    centro_local = (L_M_R1, 0.0)

    def pos_lob_loc(ang_deg):
        rad = math.radians(ang_deg)
        return (L_M_R1 + lobe_reach * math.cos(rad), lobe_reach * math.sin(rad))

    def punta_lob_glob(ang_deg):
        rad = math.radians(ang_deg)
        return a_global(L_M_R1 + r_clover_out * math.cos(rad), r_clover_out * math.sin(rad))

    c_45 = pos_lob_loc(45.0)
    c_135 = pos_lob_loc(135.0)
    c_225 = pos_lob_loc(225.0)
    c_315 = pos_lob_loc(315.0)

    t225_out, m_val_bot, t315_in = _arco_entre_circulos(c_225, r_lobe, c_315, r_lobe, rf, centro_local)
    t315_out, m_val_fro, t45_in = _arco_entre_circulos(c_315, r_lobe, c_45, r_lobe, rf, centro_local)
    t45_out, m_val_top, t135_in = _arco_entre_circulos(c_45, r_lobe, c_135, r_lobe, rf, centro_local)

    t_cuello_bot, m_cuello_bot, t225_in = _arco_linea_circulo(
        (0.0, -y_max), (L_M_R1 - 18.0 * HEAD_SCALE, -y_neck), c_225, r_lobe, rf
    )
    t_cuello_top = (t_cuello_bot[0], -t_cuello_bot[1])
    m_cuello_top = (m_cuello_bot[0], -m_cuello_bot[1])
    t135_out = (t225_in[0], -t225_in[1])

    p_tip_bot, p_tip_mid, p_tip_top = _arco_punta_raiz(x_r1, y_max, d_tip, y_tip)

    codo_bot = _interseccion_lineas(
        (-d_tip, -y_tip), (x_r1, -y_max),
        a_global(0.0, -y_max), a_global(L_M_R1, -y_neck)
    )
    codo_top_inter = _interseccion_lineas(
        (-d_tip, y_tip), (x_r1, y_max),
        a_global(0.0, y_max), a_global(L_M_R1, y_neck)
    )

    # Evita que en ángulos cerrados (como 20°) la intersección caiga detrás de la punta
    if (p_tip_top[0] + 1.0) < codo_top_inter[0] <= x_r1:
        pts_codo_top = [codo_top_inter]
    else:
        pts_codo_top = [a_global(3.0, y_max), (x_r1, y_max)]

    g_cuello_bot = a_global(*t_cuello_bot)
    g_m_cuello_bot = a_global(*m_cuello_bot)
    g_t225_in = a_global(*t225_in)
    g_t225_out = a_global(*t225_out)
    g_m_val_bot = a_global(*m_val_bot)
    g_t315_in = a_global(*t315_in)
    g_t315_out = a_global(*t315_out)
    g_m_val_fro = a_global(*m_val_fro)
    g_t45_in = a_global(*t45_in)
    g_t45_out = a_global(*t45_out)
    g_m_val_top = a_global(*m_val_top)
    g_t135_in = a_global(*t135_in)
    g_t135_out = a_global(*t135_out)
    g_m_cuello_top = a_global(*m_cuello_top)
    g_cuello_top = a_global(*t_cuello_top)

    wp = (
        cq.Workplane("XY")
        .moveTo(*p_tip_bot)
        .lineTo(*codo_bot)
        .lineTo(*g_cuello_bot)
        .threePointArc(g_m_cuello_bot, g_t225_in)
        .threePointArc(punta_lob_glob(225.0), g_t225_out)
        .threePointArc(g_m_val_bot, g_t315_in)
        .threePointArc(punta_lob_glob(315.0), g_t315_out)
        .threePointArc(g_m_val_fro, g_t45_in)
        .threePointArc(punta_lob_glob(45.0), g_t45_out)
        .threePointArc(g_m_val_top, g_t135_in)
        .threePointArc(punta_lob_glob(135.0), g_t135_out)
        .threePointArc(g_m_cuello_top, g_cuello_top)
    )

    for pt in pts_codo_top:
        wp = wp.lineTo(*pt)

    brazo = (
        wp.lineTo(*p_tip_top)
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

    g_motor = a_global(L_M_R1, 0.0)
    brazo = (
        brazo.faces(">Z")
        .workplane()
        .pushPoints([g_motor])
        .hole(PARAMS["d_motor_center"] * HEAD_SCALE)
    )

    slot_len = PARAMS["slot_length"] * HEAD_SCALE
    slot_wid = PARAMS["slot_width"] * HEAD_SCALE
    r_inner_edge = (PARAMS["d_motor_center"] * HEAD_SCALE) / 2.0 + (PARAMS["slot_min_gap"] * HEAD_SCALE)
    r_slot_center = r_inner_edge + (slot_len / 2.0)

    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang_deg)
        sx, sy = a_global(L_M_R1 + r_slot_center * math.cos(rad), r_slot_center * math.sin(rad))
        brazo = (
            brazo.faces(">Z")
            .workplane()
            .pushPoints([(sx, sy)])
            .slot2D(slot_len, slot_wid, angle=ang_deg + ang_quiebre)
            .cutThruAll()
        )

    return brazo


# ==============================================================================
# 4. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
brazo_deadcat_3d = crear_brazo_deadcat()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
pulg = int(PARAMS["prop_inch"])
ruta_step = os.path.join(carpeta_salida, f"01b_brazo_deadcat_{pulg}in.step")

cq.exporters.export(brazo_deadcat_3d, ruta_step)
print(f"Brazo Deadcat ({pulg}\" | quiebre {PARAMS['deadcat_bend_deg']}° | L={L_M_R1} mm) exportado en: {ruta_step}")

if "show_object" in globals():
    show_object(brazo_deadcat_3d, name=f"Brazo_Deadcat_{pulg}in", options={"color": "darkorange"})