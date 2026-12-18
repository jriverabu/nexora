import os
import cadquery as cq

# ==============================================================================
# PARÁMETROS MAESTROS - SEPARADOR DELANTERO (35.0 mm)
# ==============================================================================
PARAMS = {
    "altura": 35.0,        # Altura libre delantera (igual a placa lateral de cámara)
    "d_outer": 5.0,        # Diámetro exterior (mm)
    "d_inner": 2.5,        # Diámetro interior (piloto rosca M3 / pasante)
    "chamfer_end": 0.3,    # Chaflán exterior en ambos extremos (mm)
}


def crear_separador_delantero() -> cq.Workplane:
    """Genera el separador cilíndrico delantero M3 de 35.0 mm."""
    r_out = PARAMS["d_outer"] / 2.0
    r_in = PARAMS["d_inner"] / 2.0
    ch = PARAMS["chamfer_end"]

    sep = (
        cq.Workplane("XY")
        .circle(r_out)
        .circle(r_in)
        .extrude(PARAMS["altura"])
    )

    if ch > 0.0:
        try:
            bordes_ext = [
                e for e in sep.edges().vals()
                if e.geomType() == "CIRCLE" and e.radius() > (r_in + 0.05)
            ]
            if bordes_ext:
                sep = sep.newObject(bordes_ext).chamfer(ch)
        except Exception:
            pass

    return sep


# ==============================================================================
# EJECUCIÓN Y EXPORTACIÓN A .STEP
# ==============================================================================
sep_delantero_3d = crear_separador_delantero()

carpeta_salida = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
nombre_archivo = f"06a_separador_delantero_{int(PARAMS['altura'])}mm.step"
ruta_step = os.path.join(carpeta_salida, nombre_archivo)

cq.exporters.export(sep_delantero_3d, ruta_step)
print(f"Exportado correctamente: {ruta_step}")

if "show_object" in globals():
    show_object(sep_delantero_3d, name="Separador_Delantero_35mm", options={"color": "silver"})