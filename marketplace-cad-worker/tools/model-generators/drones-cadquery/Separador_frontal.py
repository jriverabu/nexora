import math
import os
import cadquery as cq

# ==============================================================================
# 1. PARÁMETROS MAESTROS DE LA PLACA LATERAL / SOPORTE DE CÁMARA
# ==============================================================================
PARAMS = {
    # Espesor de la placa en Z (mm - encaja en las ranuras de 2.0 mm)
    "t_plate": 2.0,

    # Dimensiones principales del cuerpo (origen 0,0 en esquina inferior izquierda)
    "body_x_len": 35.0,            # Distancia entre bases de espigas (altura entre placas)
    "body_y_wid": 24.0,            # Ancho de arriba a abajo (profundidad)

    # Espigas laterales que encajan en las placas inferior y superior
    "tab_width": 10.0,             # Ancho de espiga (ranura de 10.0 mm)
    "tab_protrusion": 3.0,         # Saliente de espiga (espesor de placa de 3.0 mm)
    "tab_relief_r": 0.4,           # Radio de alivio en hombros de espiga
    "tab_tip_fillet": 0.6,         # Redondeo suave en puntas de espiga

    # Escalón sutil en el borde inferior derecho (como en el perfil 2D)
    "bottom_step_x": 23.5,         # Posición X donde sube el escalón inferior
    "bottom_step_h": 1.5,          # Altura del escalón (poner 0.0 para borde recto)

    # Los 4 agujeros circulares de 2.0 mm (coordenadas desde esquina inf-izq)
    "d_cam_hole": 2.0,
    "hole1_x": 11.5,               # Agujero inferior izquierdo X
    "hole1_y": 5.0,                # Agujero inferior izquierdo Y
    "hole_step": 3.0,              # Separación vertical y horizontal entre agujeros

    # Ranura curva de inclinación de cámara (ancho 2.0 mm)
    "arc_slot_w": 2.0,
    "arc_start": (15.75, 3.68),    # Centro de inicio (X desde izq, Y desde abajo)
    "arc_end": (17.50, 8.00),      # Centro de fin (X desde izq, Y desde abajo)
    "arc_radius": 6.03,            # Radio de curvatura concéntrico al pivote (11.5, 8.0)
}


def _cortar_ranura_curva(solido: cq.Workplane, p1, p2, ancho, radio_arco, espesor) -> cq.Workplane:
    """Corta una ranura curva de ancho constante con extremos semicirculares tangentes."""
    r_tip = ancho / 2.0
    mx = 0.5 * (p1[0] + p2[0])
    my = 0.5 * (p1[1] + p2[1])

    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    chord = math.hypot(dx, dy)
    ux, uy = dx / chord, dy / chord
    nx, ny = -uy, ux  # Normal hacia la izquierda (centro de curvatura)

    r_eff = max(radio_arco, chord / 2.0 + 0.05)
    d_mc = math.sqrt(max(0.0, r_eff * r_eff - (chord / 2.0) ** 2))
    cx = mx + d_mc * nx
    cy = my + d_mc * ny

    a1 = math.atan2(p1[1] - cy, p1[0] - cx)
    a2 = math.atan2(p2[1] - cy, p2[0] - cx)
    while a2 <= a1:
        a2 += 2.0 * math.pi
    amid = 0.5 * (a1 + a2)

    r_out = r_eff + r_tip
    r_in = r_eff - r_tip

    p1_out = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
    pm_out = (cx + r_out * math.cos(amid), cy + r_out * math.sin(amid))
    p2_out = (cx + r_out * math.cos(a2), cy + r_out * math.sin(a2))

    p1_in = (cx + r_in * math.cos(a1), cy + r_in * math.sin(a1))
    pm_in = (cx + r_in * math.cos(amid), cy + r_in * math.sin(amid))
    p2_in = (cx + r_in * math.cos(a2), cy + r_in * math.sin(a2))

    cap2_mid = (p2[0] + r_tip * math.cos(a2 + math.pi / 2.0), p2[1] + r_tip * math.sin(a2 + math.pi / 2.0))
    cap1_mid = (p1[0] + r_tip * math.cos(a1 - math.pi / 2.0), p1[1] + r_tip * math.sin(a1 - math.pi / 2.0))

    corte = (
        cq.Workplane("XY")
        .moveTo(*p1_out)
        .threePointArc(pm_out, p2_out)
        .threePointArc(cap2_mid, p2_in)
        .threePointArc(pm_in, p1_in)
        .threePointArc(cap1_mid, p1_out)
        .close()
        .extrude(espesor + 2.0)
        .translate((0.0, 0.0, -1.0))
    )
    return solido.cut(corte)


def crear_placa_lateral_camara() -> cq.Workplane:
    """Genera el sólido 3D paramétrico de la placa lateral con espigas."""
    t = PARAMS["t_plate"]
    L = PARAMS["body_x_len"]          # 35.0 mm
    W = PARAMS["body_y_wid"]          # 24.0 mm
    tw = PARAMS["tab_width"]          # 10.0 mm
    tp = PARAMS["tab_protrusion"]     # 3.0 mm

    y_tab_bot = (W - tw) / 2.0        # 7.0 mm
    y_tab_top = (W + tw) / 2.0        # 17.0 mm

    sx = PARAMS["bottom_step_x"]
    sh = PARAMS["bottom_step_h"]

    # 1. Contorno exterior con espigas laterales y escalón inferior
    pts = [(0.0, 0.0)]
    if sh > 0.0 and 0.0 < sx < L:
        pts.extend([(sx, 0.0), (sx, sh), (L, sh)])
    else:
        pts.append((L, 0.0))

    pts.extend([
        (L, y_tab_bot),
        (L + tp, y_tab_bot),
        (L + tp, y_tab_top),
        (L, y_tab_top),
        (L, W),
        (0.0, W),
        (0.0, y_tab_top),
        (-tp, y_tab_top),
        (-tp, y_tab_bot),
        (0.0, y_tab_bot),
    ])

    placa = cq.Workplane("XY").polyline(pts).close().extrude(t)

    # 2. Alivios circulares en los hombros de las espigas (para asiento plano)
    r_rel = PARAMS["tab_relief_r"]
    if r_rel > 0.0:
        relieves = [
            (0.0, y_tab_bot),
            (0.0, y_tab_top),
            (L, y_tab_bot),
            (L, y_tab_top),
        ]
        for rx, ry in relieves:
            cil = (
                cq.Workplane("XY")
                .center(rx, ry)
                .circle(r_rel)
                .extrude(t + 2.0)
                .translate((0.0, 0.0, -1.0))
            )
            placa = placa.cut(cil)

    # Redondeo suave en puntas exteriores de espigas y escalón
    try:
        bordes_espigas = [
            e for e in placa.edges("|Z").vals()
            if abs(e.Center().x - (-tp)) < 0.1 or abs(e.Center().x - (L + tp)) < 0.1
        ]
        if bordes_espigas:
            placa = placa.newObject(bordes_espigas).fillet(PARAMS["tab_tip_fillet"])
    except Exception:
        pass

    if sh > 0.0:
        try:
            bordes_escalon = [
                e for e in placa.edges("|Z").vals()
                if abs(e.Center().x - sx) < 0.1 and e.Center().y <= sh + 0.1
            ]
            if bordes_escalon:
                placa = placa.newObject(bordes_escalon).fillet(0.5)
        except Exception:
            pass

    # 3. Los 4 agujeros de 2.0 mm
    x1 = PARAMS["hole1_x"]
    y1 = PARAMS["hole1_y"]
    st = PARAMS["hole_step"]

    agujeros_4 = [
        (x1, y1),                 # Agujero 1: (11.5, 5.0)
        (x1, y1 + st),            # Agujero 2: (11.5, 8.0)
        (x1 + st, y1 + st),       # Agujero 3: (14.5, 8.0)
        (x1 + st, y1 + 2.0 * st), # Agujero 4: (14.5, 11.0)
    ]
    placa = (
        placa.faces(">Z")
        .workplane()
        .pushPoints(agujeros_4)
        .hole(PARAMS["d_cam_hole"])
    )

    # 4. Ranura curva de 2.0 mm de ancho
    placa = _cortar_ranura_curva(
        solido=placa,
        p1=PARAMS["arc_start"],
        p2=PARAMS["arc_end"],
        ancho=PARAMS["arc_slot_w"],
        radio_arco=PARAMS["arc_radius"],
        espesor=t,
    )

    return placa


# ==============================================================================
# 2. EJECUCIÓN DIRECTA Y EXPORTACIÓN A .STEP
# ==============================================================================
placa_lat_3d = crear_placa_lateral_camara()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ruta_step = os.path.join(carpeta_salida, "05_placa_lateral_camara.step")

cq.exporters.export(placa_lat_3d, ruta_step)
print(f"Placa lateral exportada correctamente en: {ruta_step}")

if "show_object" in globals():
    show_object(placa_lat_3d, name="Placa_Lateral_Camara", options={"color": "teal"})