import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DE LA PLACA INFERIOR DEL NÚCLEO
# ==============================================================================
PARAMS = {
    # Espesor de la placa en Z (mm)
    "t_plate": 3.0,

    # Dimensiones generales (mm)
    "l_body": 93.0,                # Largo desde borde inferior hasta silla superior
    "dist_bot_to_x_center": 77.44, # Distancia desde borde inferior al centro (0,0) de la X
    "w_x_body": 30.5,              # Ancho en la cintura de la zona X (30.5 mm)
    "w_tail_body": 28.0,           # Ancho de la extensión inferior (28.0 mm)

    # Interfaz con el separador 30.5x30.5 y los 4 brazos (origen en 0,0)
    "d_center_hole": 7.0,          # Agujero central de 7.0 mm
    "d_root_hole": 3.0,            # Los 8 agujeros de anclaje de brazos
    "r_root_hole_inner": 12.0,     # Radio al agujero 2 de la raíz (7.5 + 4.5 mm)
    "r_root_hole_outer": 19.5,     # Radio al agujero 1 de la raíz (12.0 + 7.5 mm)
    "d_ear": 12.0,                 # Diámetro de las 4 orejas (12.0 mm)

    # Radios de empalme tangente del contorno exterior (mm)
    "r_fillet_top": 4.0,           # Curva interna entre las dos orejas superiores
    "r_fillet_waist": 4.5,         # Curva lateral entre oreja superior e inferior
    "r_fillet_neck": 6.5,          # Transición suave entre oreja inferior y cola (28 mm)
    "r_fillet_bottom": 4.0,        # Redondeo de esquinas inferiores

    # Los 4 agujeros de la cola inferior (diámetro 3.0 mm)
    "d_tail_hole": 3.0,
    "tail_hole_side_gap": 2.5,     # Distancia mínima borde lateral <-> agujero
    "tail_upper_from_bot": 34.56,  # Distancia borde inferior al centro de agujeros superiores
    "tail_lower_from_bot": 4.56,   # Distancia borde inferior al centro de agujeros inferiores

    # Las 2 ranuras rectangulares laterales (2.0 x 10.0 mm)
    "slot_w": 2.0,
    "slot_h": 10.0,
    "slot_side_gap": 2.4,          # Distancia mínima borde lateral <-> ranura
    "slot_bot_from_bot": 14.56,    # Distancia borde inferior al borde bajo de la ranura

    # Detalle de muesca inferior central
    "bottom_notch_w": 6.5,
    "bottom_notch_h": 1.8,
}


# ==============================================================================
# 2. FUNCIONES AUXILIARES DE TANGENCIA 2D
# ==============================================================================
def _punto_arco(centro, radio, ang_rad):
    return (centro[0] + radio * math.cos(ang_rad), centro[1] + radio * math.sin(ang_rad))


def _medio_arco(centro, radio, p_ini, p_fin, ccw=True):
    """Calcula el punto medio exacto sobre un arco circular respetando su sentido."""
    a1 = math.atan2(p_ini[1] - centro[1], p_ini[0] - centro[0])
    a2 = math.atan2(p_fin[1] - centro[1], p_fin[0] - centro[0])
    if ccw:
        while a2 <= a1:
            a2 += 2.0 * math.pi
    else:
        while a2 >= a1:
            a2 -= 2.0 * math.pi
    amid = 0.5 * (a1 + a2)
    return _punto_arco(centro, radio, amid)


def _empalme_linea_vert_circulo(x_lin, c_circ, r_circ, rf, arriba_de_circulo=True):
    """Empalme cóncavo tangente entre una línea vertical x=x_lin y un círculo a su izquierda."""
    xf = x_lin + rf
    dx = xf - c_circ[0]
    req = r_circ + rf
    dy = math.sqrt(max(0.0, req * req - dx * dx))
    yf = c_circ[1] + (dy if arriba_de_circulo else -dy)

    t_lin = (x_lin, yf)
    t_circ = (
        c_circ[0] + (r_circ / req) * dx,
        c_circ[1] + (r_circ / req) * (yf - c_circ[1]),
    )
    return (xf, yf), t_lin, t_circ


def _empalme_linea_horiz_circulo(y_lin, c_circ, r_circ, rf):
    """Empalme cóncavo tangente entre la silla superior y=y_lin y la oreja superior derecha."""
    yf = y_lin + rf
    dy = yf - c_circ[1]
    req = r_circ + rf
    dx = math.sqrt(max(0.0, req * req - dy * dy))
    xf = c_circ[0] - dx

    t_lin = (xf, y_lin)
    t_circ = (
        c_circ[0] - (r_circ / req) * dx,
        c_circ[1] + (r_circ / req) * dy,
    )
    return (xf, yf), t_lin, t_circ


# ==============================================================================
# 3. GENERADOR DE LA PLACA INFERIOR SUAVIZADA
# ==============================================================================
def crear_placa_nucleo_inferior() -> cq.Workplane:
    """Genera la placa inferior del núcleo con contorno tangente continuo."""
    t = PARAMS["t_plate"]
    y_bot = -PARAMS["dist_bot_to_x_center"]                    # -77.44 mm
    y_top = PARAMS["l_body"] - PARAMS["dist_bot_to_x_center"]  # +15.56 mm

    hx_x = PARAMS["w_x_body"] / 2.0        # 15.25 mm
    hx_tail = PARAMS["w_tail_body"] / 2.0  # 14.00 mm
    r_ear = PARAMS["d_ear"] / 2.0          # 6.00 mm
    r_out = PARAMS["r_root_hole_outer"]    # 19.50 mm

    # Centros de las 2 orejas del lado derecho (+45° y -45°)
    ang45 = math.radians(45.0)
    c_top_r = (r_out * math.cos(ang45), r_out * math.sin(ang45))
    c_bot_r = (r_out * math.cos(ang45), -r_out * math.sin(ang45))

    # 1. Esquina inferior derecha
    rb = PARAMS["r_fillet_bottom"]
    c_bot_corner = (hx_tail - rb, y_bot + rb)
    p_bot_corner_in = (hx_tail - rb, y_bot)
    p_bot_corner_out = (hx_tail, y_bot + rb)
    m_bot_corner = _medio_arco(c_bot_corner, rb, p_bot_corner_in, p_bot_corner_out, ccw=True)

    # 2. Cuello suave desde cola (14.0 mm) hacia oreja inferior derecha
    cf_neck, p_neck_lin, p_neck_circ = _empalme_linea_vert_circulo(
        hx_tail, c_bot_r, r_ear, PARAMS["r_fillet_neck"], arriba_de_circulo=False
    )
    m_neck = _medio_arco(cf_neck, PARAMS["r_fillet_neck"], p_neck_lin, p_neck_circ, ccw=False)

    # 3. Cintura lateral (30.5 mm) entre oreja inferior y oreja superior
    cf_w_bot, p_wb_lin, p_wb_circ = _empalme_linea_vert_circulo(
        hx_x, c_bot_r, r_ear, PARAMS["r_fillet_waist"], arriba_de_circulo=True
    )
    m_wb = _medio_arco(cf_w_bot, PARAMS["r_fillet_waist"], p_wb_circ, p_wb_lin, ccw=False)
    m_ear_bot = _medio_arco(c_bot_r, r_ear, p_neck_circ, p_wb_circ, ccw=True)

    cf_w_top, p_wt_lin, p_wt_circ = _empalme_linea_vert_circulo(
        hx_x, c_top_r, r_ear, PARAMS["r_fillet_waist"], arriba_de_circulo=False
    )
    m_wt = _medio_arco(cf_w_top, PARAMS["r_fillet_waist"], p_wt_lin, p_wt_circ, ccw=False)

    # 4. Silla superior curva entre oreja superior derecha e izquierda
    cf_top, p_top_lin, p_top_circ = _empalme_linea_horiz_circulo(
        y_top, c_top_r, r_ear, PARAMS["r_fillet_top"]
    )
    m_top_fillet = _medio_arco(cf_top, PARAMS["r_fillet_top"], p_top_circ, p_top_lin, ccw=False)
    m_ear_top = _medio_arco(c_top_r, r_ear, p_wt_circ, p_top_circ, ccw=True)

    # Función espejo en X para el lado izquierdo
    def mir(pt):
        return (-pt[0], pt[1])

    # 5. Construcción del contorno cerrado continuo (CCW completo)
    nw = PARAMS["bottom_notch_w"]
    nh = PARAMS["bottom_notch_h"]

    wp = cq.Workplane("XY")
    if nw > 0 and nh > 0:
        wp = (
            wp.moveTo(0.0, y_bot + nh)
            .lineTo(nw / 2.0, y_bot + nh)
            .lineTo(nw / 2.0, y_bot)
        )
    else:
        wp = wp.moveTo(0.0, y_bot)

    placa = (
        wp
        # Lado derecho (subiendo)
        .lineTo(*p_bot_corner_in)
        .threePointArc(m_bot_corner, p_bot_corner_out)
        .lineTo(*p_neck_lin)
        .threePointArc(m_neck, p_neck_circ)
        .threePointArc(m_ear_bot, p_wb_circ)
        .threePointArc(m_wb, p_wb_lin)
        .lineTo(*p_wt_lin)
        .threePointArc(m_wt, p_wt_circ)
        .threePointArc(m_ear_top, p_top_circ)
        .threePointArc(m_top_fillet, p_top_lin)
        # Silla superior cruzando X=0
        .lineTo(*mir(p_top_lin))
        # Lado izquierdo (bajando en espejo exacto)
        .threePointArc(mir(m_top_fillet), mir(p_top_circ))
        .threePointArc(mir(m_ear_top), mir(p_wt_circ))
        .threePointArc(mir(m_wt), mir(p_wt_lin))
        .lineTo(*mir(p_wb_lin))
        .threePointArc(mir(m_wb), mir(p_wb_circ))
        .threePointArc(mir(m_ear_bot), mir(p_neck_circ))
        .threePointArc(mir(m_neck), mir(p_neck_lin))
        .lineTo(*mir(p_bot_corner_out))
        .threePointArc(mir(m_bot_corner), mir(p_bot_corner_in))
    )

    if nw > 0 and nh > 0:
        placa = (
            placa.lineTo(-nw / 2.0, y_bot)
            .lineTo(-nw / 2.0, y_bot + nh)
            .close()
            .extrude(t)
        )
    else:
        placa = placa.close().extrude(t)

    # 6. Agujero central de 7.0 mm + 8 agujeros de raíz de brazos (3.0 mm)
    centros_out = []
    centros_in = []
    for ang in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang)
        centros_out.append((r_out * math.cos(rad), r_out * math.sin(rad)))
        centros_in.append((
            PARAMS["r_root_hole_inner"] * math.cos(rad),
            PARAMS["r_root_hole_inner"] * math.sin(rad),
        ))

    placa = (
        placa.faces(">Z")
        .workplane()
        .pushPoints([(0.0, 0.0)])
        .hole(PARAMS["d_center_hole"])
        .pushPoints(centros_out + centros_in)
        .hole(PARAMS["d_root_hole"])
    )

    # 7. Los 4 agujeros de 3.0 mm en la cola inferior
    x_tail_hole = hx_tail - PARAMS["tail_hole_side_gap"] - (PARAMS["d_tail_hole"] / 2.0)
    y_tail_up = y_bot + PARAMS["tail_upper_from_bot"]
    y_tail_low = y_bot + PARAMS["tail_lower_from_bot"]

    placa = (
        placa.faces(">Z")
        .workplane()
        .pushPoints([
            (x_tail_hole, y_tail_up),
            (-x_tail_hole, y_tail_up),
            (x_tail_hole, y_tail_low),
            (-x_tail_hole, y_tail_low),
        ])
        .hole(PARAMS["d_tail_hole"])
    )

    # 8. Las 2 ranuras rectangulares laterales de 2.0 x 10.0 mm
    sw = PARAMS["slot_w"]
    sh = PARAMS["slot_h"]
    x_slot = hx_tail - PARAMS["slot_side_gap"] - (sw / 2.0)
    y_slot = y_bot + PARAMS["slot_bot_from_bot"] + (sh / 2.0)

    for sx in (x_slot, -x_slot):
        ranura = (
            cq.Workplane("XY")
            .center(sx, y_slot)
            .rect(sw, sh)
            .extrude(t + 2.0)
            .translate((0, 0, -1.0))
        )
        placa = placa.cut(ranura)

    return placa


# ==============================================================================
# 4. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
placa_inf_3d = crear_placa_nucleo_inferior()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ruta_step = os.path.join(carpeta_salida, "03a_placa_nucleo_inferior.step")

cq.exporters.export(placa_inf_3d, ruta_step)
print(f"Placa inferior exportada correctamente en: {ruta_step}")

if "show_object" in globals():
    show_object(placa_inf_3d, name="Placa_Nucleo_Inferior", options={"color": "slategray"})