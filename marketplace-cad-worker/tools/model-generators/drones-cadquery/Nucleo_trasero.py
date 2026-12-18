import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DE LA PLACA SUPERIOR / TRASERA DEL NÚCLEO
# ==============================================================================
PARAMS = {
    # Espesor de la placa en Z (mm - igual a la placa inferior)
    "t_plate": 3.0,

    # Dimensiones principales de la extensión trasera (mm)
    "dist_top_to_x_center": 81.4,  # Distancia desde borde superior al centro (0,0) de la X
    "y_bottom_saddle": -15.56,     # Posición Y de la silla inferior entre orejas de la X
    "w_tail_body": 27.0,           # Ancho del cuerpo de la cola trasera (27.0 mm)
    "w_x_body": 30.5,              # Ancho en la cintura de la zona X (30.5 mm)

    # Interfaz con el separador 30.5x30.5 y los 4 brazos (origen en 0,0)
    "d_center_hole": 7.0,          # Agujero central de 7.0 mm
    "d_root_hole": 3.0,            # Los 8 agujeros de anclaje de brazos
    "r_root_hole_inner": 12.0,     # Radio al agujero 2 de la raíz (7.5 + 4.5 mm)
    "r_root_hole_outer": 19.5,     # Radio al agujero 1 de la raíz (12.0 + 7.5 mm)
    "d_ear": 12.0,                 # Diámetro de las 4 orejas de la X (12.0 mm)

    # Los 4 agujeros de 3.0 mm en la cola trasera
    "d_tail_hole_3": 3.0,
    "hole3_top_dist": 4.5,         # Distancia borde superior <-> centro agujero superior
    "hole3_side_dist": 4.5,        # Distancia borde lateral <-> centro agujeros (X = ±9.0)
    "hole3_vert_spacing": 44.0,    # Separación vertical entre par superior e inferior

    # Los 4 agujeros de 4.0 mm con lóbulos concéntricos de 10.0 mm
    "d_tail_hole_4": 4.0,
    "hole4_top_dist": 16.35,       # Distancia borde superior <-> centro agujero 4 superior
    "hole4_side_dist": 3.5,        # Distancia borde lateral <-> centro agujeros 4 (X = ±10.0)
    "hole4_vert_spacing": 20.0,    # Separación vertical entre agujeros 4 (patrón 20x20 mm)
    "d_hole4_lobe": 10.0,          # Diámetro del ensanchamiento concéntrico en agujeros 4

    # Abertura en U en el borde superior (6.5 x 8.87 mm)
    "u_width": 6.5,
    "u_depth": 8.87,

    # Muesca central en el borde inferior (entre orejas bajas de la X)
    "bottom_notch_w": 2.5,
    "bottom_notch_h": 4.5,

    # Radios de empalme tangente del contorno exterior (mm)
    "r_fillet_bottom": 4.0,        # Curva en la silla inferior
    "r_fillet_waist": 4.5,         # Curva lateral entre orejas de la X
    "r_fillet_neck": 6.5,          # Transición suave entre oreja superior X y cola (27 mm)
    "r_fillet_lobe": 3.0,          # Empalmes alrededor de los lóbulos de 10 mm
    "r_top_corner": 4.5,           # Redondeo de esquinas superiores (concéntrico a agujero 3)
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


def _empalme_linea_horiz_circulo_inf(y_lin, c_circ, r_circ, rf):
    """Empalme cóncavo tangente entre la silla inferior y=y_lin y la oreja inferior derecha."""
    yf = y_lin - rf
    dy = c_circ[1] - yf
    req = r_circ + rf
    dx = math.sqrt(max(0.0, req * req - dy * dy))
    xf = c_circ[0] - dx

    t_lin = (xf, y_lin)
    t_circ = (
        c_circ[0] - (r_circ / req) * dx,
        c_circ[1] - (r_circ / req) * dy,
    )
    return (xf, yf), t_lin, t_circ


# ==============================================================================
# 3. GENERADOR DE LA PLACA SUPERIOR / TRASERA
# ==============================================================================
def crear_placa_nucleo_superior() -> cq.Workplane:
    """Genera la placa superior del núcleo con origen (0,0) en el centro de la X."""
    t = PARAMS["t_plate"]
    y_top = PARAMS["dist_top_to_x_center"]       # +81.40 mm
    y_bot = PARAMS["y_bottom_saddle"]            # -15.56 mm

    hx_x = PARAMS["w_x_body"] / 2.0              # 15.25 mm
    hx_tail = PARAMS["w_tail_body"] / 2.0        # 13.50 mm
    r_ear = PARAMS["d_ear"] / 2.0                # 6.00 mm
    r_out = PARAMS["r_root_hole_outer"]          # 19.50 mm

    # Centros de las 2 orejas de la X en el lado derecho (-45° y +45°)
    ang45 = math.radians(45.0)
    c_x_bot = (r_out * math.cos(ang45), -r_out * math.sin(ang45))
    c_x_top = (r_out * math.cos(ang45), r_out * math.sin(ang45))

    # 1. Silla inferior hacia oreja inferior derecha de la X
    cf_bot, p_bot_lin, p_bot_circ = _empalme_linea_horiz_circulo_inf(
        y_bot, c_x_bot, r_ear, PARAMS["r_fillet_bottom"]
    )
    m_bot_fillet = _medio_arco(cf_bot, PARAMS["r_fillet_bottom"], p_bot_lin, p_bot_circ, ccw=False)

    # 2. Cintura lateral (30.5 mm) entre oreja inferior y superior de la X
    cf_wb, p_wb_lin, p_wb_circ = _empalme_linea_vert_circulo(
        hx_x, c_x_bot, r_ear, PARAMS["r_fillet_waist"], arriba_de_circulo=True
    )
    m_wb = _medio_arco(cf_wb, PARAMS["r_fillet_waist"], p_wb_circ, p_wb_lin, ccw=False)
    m_ear_bot = _medio_arco(c_x_bot, r_ear, p_bot_circ, p_wb_circ, ccw=True)

    cf_wt, p_wt_lin, p_wt_circ = _empalme_linea_vert_circulo(
        hx_x, c_x_top, r_ear, PARAMS["r_fillet_waist"], arriba_de_circulo=False
    )
    m_wt = _medio_arco(cf_wt, PARAMS["r_fillet_waist"], p_wt_lin, p_wt_circ, ccw=False)

    # 3. Cuello de transición desde oreja superior X hacia cola de 27 mm
    cf_neck, p_neck_lin, p_neck_circ = _empalme_linea_vert_circulo(
        hx_tail, c_x_top, r_ear, PARAMS["r_fillet_neck"], arriba_de_circulo=True
    )
    m_neck = _medio_arco(cf_neck, PARAMS["r_fillet_neck"], p_neck_circ, p_neck_lin, ccw=False)
    m_ear_top = _medio_arco(c_x_top, r_ear, p_wt_circ, p_neck_circ, ccw=True)

    # 4. Lóbulos de 10 mm alrededor de los dos agujeros de 4.0 mm derechos
    x_h4 = hx_tail - PARAMS["hole4_side_dist"]                 # 10.0 mm
    y_h4_high = y_top - PARAMS["hole4_top_dist"]               # 65.05 mm
    y_h4_low = y_h4_high - PARAMS["hole4_vert_spacing"]        # 45.05 mm
    r_lobe = PARAMS["d_hole4_lobe"] / 2.0                      # 5.0 mm
    rf_lobe = PARAMS["r_fillet_lobe"]                          # 3.0 mm

    c_lobe_low = (x_h4, y_h4_low)
    cf_ll_in, p_ll_lin_in, p_ll_circ_in = _empalme_linea_vert_circulo(
        hx_tail, c_lobe_low, r_lobe, rf_lobe, arriba_de_circulo=False
    )
    m_ll_in = _medio_arco(cf_ll_in, rf_lobe, p_ll_lin_in, p_ll_circ_in, ccw=False)

    cf_ll_out, p_ll_lin_out, p_ll_circ_out = _empalme_linea_vert_circulo(
        hx_tail, c_lobe_low, r_lobe, rf_lobe, arriba_de_circulo=True
    )
    m_ll_out = _medio_arco(cf_ll_out, rf_lobe, p_ll_circ_out, p_ll_lin_out, ccw=False)
    m_ll_arc = _medio_arco(c_lobe_low, r_lobe, p_ll_circ_in, p_ll_circ_out, ccw=True)

    c_lobe_high = (x_h4, y_h4_high)
    cf_lh_in, p_lh_lin_in, p_lh_circ_in = _empalme_linea_vert_circulo(
        hx_tail, c_lobe_high, r_lobe, rf_lobe, arriba_de_circulo=False
    )
    m_lh_in = _medio_arco(cf_lh_in, rf_lobe, p_lh_lin_in, p_lh_circ_in, ccw=False)

    cf_lh_out, p_lh_lin_out, p_lh_circ_out = _empalme_linea_vert_circulo(
        hx_tail, c_lobe_high, r_lobe, rf_lobe, arriba_de_circulo=True
    )
    m_lh_out = _medio_arco(cf_lh_out, rf_lobe, p_lh_circ_out, p_lh_lin_out, ccw=False)
    m_lh_arc = _medio_arco(c_lobe_high, r_lobe, p_lh_circ_in, p_lh_circ_out, ccw=True)

    # 5. Esquina superior derecha (redondeo de 4.5 mm concéntrico al agujero de 3.0 mm)
    rc = PARAMS["r_top_corner"]
    c_top_corner = (hx_tail - rc, y_top - rc)
    p_tc_bot = (hx_tail, y_top - rc)
    p_tc_top = (hx_tail - rc, y_top)
    m_tc = _medio_arco(c_top_corner, rc, p_tc_bot, p_tc_top, ccw=True)

    # 6. Abertura en U superior (6.5 mm ancho x 8.87 mm profundidad con fondo semicircular)
    hu = PARAMS["u_width"] / 2.0               # 3.25 mm
    y_u_bot = y_top - PARAMS["u_depth"]        # 72.53 mm
    y_u_arc_start = y_u_bot + hu               # 75.78 mm

    def mir(pt):
        return (-pt[0], pt[1])

    # 7. Construcción del contorno cerrado continuo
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
        # Lado derecho (subiendo desde silla inferior hasta esquina superior)
        .lineTo(*p_bot_lin)
        .threePointArc(m_bot_fillet, p_bot_circ)
        .threePointArc(m_ear_bot, p_wb_circ)
        .threePointArc(m_wb, p_wb_lin)
        .lineTo(*p_wt_lin)
        .threePointArc(m_wt, p_wt_circ)
        .threePointArc(m_ear_top, p_neck_circ)
        .threePointArc(m_neck, p_neck_lin)
        .lineTo(*p_ll_lin_in)
        .threePointArc(m_ll_in, p_ll_circ_in)
        .threePointArc(m_ll_arc, p_ll_circ_out)
        .threePointArc(m_ll_out, p_ll_lin_out)
        .lineTo(*p_lh_lin_in)
        .threePointArc(m_lh_in, p_lh_circ_in)
        .threePointArc(m_lh_arc, p_lh_circ_out)
        .threePointArc(m_lh_out, p_lh_lin_out)
        .lineTo(*p_tc_bot)
        .threePointArc(m_tc, p_tc_top)
        # Borde superior y abertura en U central
        .lineTo(hu, y_top)
        .lineTo(hu, y_u_arc_start)
        .threePointArc((0.0, y_u_bot), (-hu, y_u_arc_start))
        .lineTo(-hu, y_top)
        # Lado izquierdo (bajando en espejo exacto)
        .lineTo(*mir(p_tc_top))
        .threePointArc(mir(m_tc), mir(p_tc_bot))
        .lineTo(*mir(p_lh_lin_out))
        .threePointArc(mir(m_lh_out), mir(p_lh_circ_out))
        .threePointArc(mir(m_lh_arc), mir(p_lh_circ_in))
        .threePointArc(mir(m_lh_in), mir(p_lh_lin_in))
        .lineTo(*mir(p_ll_lin_out))
        .threePointArc(mir(m_ll_out), mir(p_ll_circ_out))
        .threePointArc(mir(m_ll_arc), mir(p_ll_circ_in))
        .threePointArc(mir(m_ll_in), mir(p_ll_lin_in))
        .lineTo(*mir(p_neck_lin))
        .threePointArc(mir(m_neck), mir(p_neck_circ))
        .threePointArc(mir(m_ear_top), mir(p_wt_circ))
        .threePointArc(mir(m_wt), mir(p_wt_lin))
        .lineTo(*mir(p_wb_lin))
        .threePointArc(mir(m_wb), mir(p_wb_circ))
        .threePointArc(mir(m_ear_bot), mir(p_bot_circ))
        .threePointArc(mir(m_bot_fillet), mir(p_bot_lin))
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

    # 8. Agujero central de 7.0 mm + 8 agujeros de raíz de brazos (3.0 mm)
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

    # 9. Los 4 agujeros de 3.0 mm en la cola trasera
    x_h3 = hx_tail - PARAMS["hole3_side_dist"]                 # 9.0 mm
    y_h3_high = y_top - PARAMS["hole3_top_dist"]               # 76.9 mm
    y_h3_low = y_h3_high - PARAMS["hole3_vert_spacing"]        # 32.9 mm

    placa = (
        placa.faces(">Z")
        .workplane()
        .pushPoints([
            (x_h3, y_h3_high),
            (-x_h3, y_h3_high),
            (x_h3, y_h3_low),
            (-x_h3, y_h3_low),
        ])
        .hole(PARAMS["d_tail_hole_3"])
    )

    # 10. Los 4 agujeros de 4.0 mm concéntricos a los lóbulos de 10.0 mm
    placa = (
        placa.faces(">Z")
        .workplane()
        .pushPoints([
            (x_h4, y_h4_high),
            (-x_h4, y_h4_high),
            (x_h4, y_h4_low),
            (-x_h4, y_h4_low),
        ])
        .hole(PARAMS["d_tail_hole_4"])
    )

    return placa


# ==============================================================================
# 4. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
placa_sup_3d = crear_placa_nucleo_superior()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ruta_step = os.path.join(carpeta_salida, "03b_placa_nucleo_superior.step")

cq.exporters.export(placa_sup_3d, ruta_step)
print(f"Placa superior exportada correctamente en: {ruta_step}")

if "show_object" in globals():
    show_object(placa_sup_3d, name="Placa_Nucleo_Superior", options={"color": "lightsteelblue"})    