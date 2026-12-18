import os
import cadquery as cq

# ==============================================================================
# 1. CONFIGURACIÓN PRINCIPAL DEL ENSAMBLAJE
# ==============================================================================
PARAMS = {
    # Cambiar entre "TrueX" y "Deadcat" para alternar los brazos delanteros
    "config": "Deadcat",

    # Tamaño de hélice (3, 4 o 5 -> busca _3in.step, _4in.step o _5in.step)
    "prop_inch": 5,

    # Exporta ambos ensamblajes (.step) en la carpeta del proyecto
    "exportar_ambas_configuraciones": True,
}

# ==============================================================================
# 2. COTAS DE ENSAMBLAJE HEREDADAS DEL DISEÑO
# ==============================================================================
Z_NUCLEO_INF = 0.0       # Base del chasis (espesor 3.0 mm -> hasta Z = 3.0)
Z_NIVEL_BRAZOS = 3.0     # Plano de brazos y separador (espesor 6.0 mm -> hasta Z = 9.0)
Z_NUCLEO_SUP = 9.0       # Placa trasera del núcleo (espesor 3.0 mm -> hasta Z = 12.0)
Z_TAPA_SUP = 38.0        # Tapa superior (3.0 + 35.0 = 12.0 + 26.0 = 38.0 mm)

R_ANCLAJE_BRAZO = 12.0   # Distancia desde (0,0) al agujero 2 de la raíz del brazo

POS_SEP_DELANTEROS = [
    (10.0, -42.88),
    (-10.0, -42.88),
    (10.0, -72.88),
    (-10.0, -72.88),
]

POS_SEP_TRASEROS = [
    (9.0, 76.90),
    (-9.0, 76.90),
    (9.0, 32.90),
    (-9.0, 32.90),
]


def _cargar_step(carpeta: str, nombre_archivo: str) -> cq.Workplane:
    ruta = os.path.join(carpeta, nombre_archivo)
    if not os.path.exists(ruta):
        raise FileNotFoundError(
            f"No se encontró el archivo '{nombre_archivo}' en:\n{carpeta}\n"
            "Asegúrate de haber ejecutado y exportado primero esa pieza."
        )
    return cq.importers.importStep(ruta)


def construir_ensamblaje(carpeta: str, modo: str, pulg: int) -> cq.Assembly:
    """Construye el ensamblaje 3D completo ('TrueX' o 'Deadcat') desde los .step."""
    assy = cq.Assembly(name=f"Drone_{modo}_{pulg}in")

    # 1. Importar piezas base desde la carpeta del proyecto
    p_nucleo_inf = _cargar_step(carpeta, "03a_placa_nucleo_inferior.step")
    p_nucleo_sup = _cargar_step(carpeta, "03b_placa_nucleo_superior.step")
    p_separador_x = _cargar_step(carpeta, "02_separador_TrueX.step")
    p_tapa_sup = _cargar_step(carpeta, "04_tapa_superior.step")
    p_lat_cam = _cargar_step(carpeta, "05_placa_lateral_camara.step")
    p_sep_del = _cargar_step(carpeta, "06a_separador_delantero_35mm.step")
    p_sep_tra = _cargar_step(carpeta, "06b_separador_trasero_26mm.step")
    p_brazo_recto = _cargar_step(carpeta, f"01a_brazo_recto_{pulg}in.step")

    if modo == "Deadcat":
        p_brazo_del = _cargar_step(carpeta, f"01b_brazo_deadcat_{pulg}in.step")
    else:
        p_brazo_del = p_brazo_recto

    # 2. Placas del núcleo y separador central
    assy.add(
        p_nucleo_inf.translate((0.0, 0.0, Z_NUCLEO_INF)),
        name="03a_Placa_Nucleo_Inferior",
        color=cq.Color(0.28, 0.32, 0.36, 1.0),
    )
    assy.add(
        p_separador_x.translate((0.0, 0.0, Z_NIVEL_BRAZOS)),
        name="02_Separador_Central_X",
        color=cq.Color(0.20, 0.22, 0.25, 1.0),
    )
    assy.add(
        p_nucleo_sup.translate((0.0, 0.0, Z_NUCLEO_SUP)),
        name="03b_Placa_Nucleo_Superior",
        color=cq.Color(0.35, 0.42, 0.50, 1.0),
    )

    # 3. Los 4 brazos (Traseros en +45° / +135° | Delanteros en -45° / -135°)
    b_tra_der = p_brazo_recto.translate((R_ANCLAJE_BRAZO, 0.0, Z_NIVEL_BRAZOS)).rotate(
        (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 45.0
    )
    b_tra_izq = p_brazo_recto.translate((R_ANCLAJE_BRAZO, 0.0, Z_NIVEL_BRAZOS)).rotate(
        (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 135.0
    )
    b_del_der = p_brazo_del.translate((R_ANCLAJE_BRAZO, 0.0, Z_NIVEL_BRAZOS)).rotate(
        (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), -45.0
    )

    if modo == "Deadcat":
        b_del_izq = (
            p_brazo_del.rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), 180.0)
            .translate((R_ANCLAJE_BRAZO, 0.0, Z_NIVEL_BRAZOS + 6.0))
            .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), -135.0)
        )
        color_del = cq.Color(0.85, 0.42, 0.12, 1.0)
    else:
        b_del_izq = p_brazo_del.translate((R_ANCLAJE_BRAZO, 0.0, Z_NIVEL_BRAZOS)).rotate(
            (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), -135.0
        )
        color_del = cq.Color(0.22, 0.48, 0.72, 1.0)

    color_tra = cq.Color(0.22, 0.48, 0.72, 1.0)
    assy.add(b_tra_der, name="01_Brazo_Trasero_Der", color=color_tra)
    assy.add(b_tra_izq, name="01_Brazo_Trasero_Izq", color=color_tra)
    assy.add(b_del_der, name="01_Brazo_Delantero_Der", color=color_del)
    assy.add(b_del_izq, name="01_Brazo_Delantero_Izq", color=color_del)

    # 4. Los 4 separadores cilíndricos delanteros (35.0 mm)
    for idx, (sx, sy) in enumerate(POS_SEP_DELANTEROS, start=1):
        assy.add(
            p_sep_del.translate((sx, sy, Z_NIVEL_BRAZOS)),
            name=f"06a_Separador_Delantero_{idx}",
            color=cq.Color(0.75, 0.77, 0.80, 1.0),
        )

    # 5. Los 4 separadores cilíndricos traseros (26.0 mm)
    for idx, (sx, sy) in enumerate(POS_SEP_TRASEROS, start=1):
        assy.add(
            p_sep_tra.translate((sx, sy, Z_NUCLEO_SUP + 3.0)),
            name=f"06b_Separador_Trasero_{idx}",
            color=cq.Color(0.82, 0.68, 0.25, 1.0),
        )

    # 6. Las 2 placas laterales de cámara encajadas en las ranuras de 2.0 x 10.0 mm
    lat_vertical = p_lat_cam.rotate((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), -90.0)
    assy.add(
        lat_vertical.translate((11.60, -69.88, Z_NIVEL_BRAZOS)),
        name="05_Placa_Lateral_Camara_Der",
        color=cq.Color(0.15, 0.58, 0.56, 1.0),
    )
    assy.add(
        lat_vertical.translate((-9.60, -69.88, Z_NIVEL_BRAZOS)),
        name="05_Placa_Lateral_Camara_Izq",
        color=cq.Color(0.15, 0.58, 0.56, 1.0),
    )

    # 7. Tapa superior nivelada a Z = 38.0 mm
    assy.add(
        p_tapa_sup.translate((0.0, 0.0, Z_TAPA_SUP)),
        name="04_Tapa_Superior",
        color=cq.Color(0.25, 0.45, 0.65, 1.0),
    )

    return assy


# ==============================================================================
# 3. EJECUCIÓN, EXPORTACIÓN .STEP Y VISUALIZACIÓN 3D
# ==============================================================================
carpeta_proyecto = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
modo_activo = PARAMS["config"]
pulgadas = int(PARAMS["prop_inch"])

ensamble_activo = construir_ensamblaje(carpeta_proyecto, modo_activo, pulgadas)
ruta_activa = os.path.join(carpeta_proyecto, f"07_Ensamble_{modo_activo}_{pulgadas}in.step")
ensamble_activo.save(ruta_activa)
print(f"Ensamblaje activo exportado en: {ruta_activa}")

if PARAMS["exportar_ambas_configuraciones"]:
    otro_modo = "TrueX" if modo_activo == "Deadcat" else "Deadcat"
    ensamble_alt = construir_ensamblaje(carpeta_proyecto, otro_modo, pulgadas)
    ruta_alt = os.path.join(carpeta_proyecto, f"07_Ensamble_{otro_modo}_{pulgadas}in.step")
    ensamble_alt.save(ruta_alt)
    print(f"Ensamblaje alternativo exportado en: {ruta_alt}")

if "show_object" in globals():
    show_object(ensamble_activo)