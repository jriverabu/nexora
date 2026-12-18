# Paquete CAD/CAM

Una configuración de cada familia, en `paquetes/<familia>/`:

| Archivo | Contenido |
|---|---|
| `.step` | Modelo 3D editable (Inventor, Fusion, FreeCAD) |
| `-planos.pdf` | Vistas con cotas, lista de piezas, despiece, despiece explosionado, ficha mecatrónica, plan de corte si aplica y modelo 3D |
| `-taladros.pdf` | Cada pieza con taladros o radios: posición y diámetro de cada taladro y lista de radios |
| `-vista3d.glb` | Modelo para visores web |
| `-lista-de-piezas.csv` | Piezas y cantidades |

La parametrización editable es el código de `marketplace-cad-worker/tools/`. La aplicación genera los mismos planos para
cualquier otra configuración.

El rótulo sigue ISO 7200 en lo esencial y declara primer diedro (ISO 5456-2), escalas de ISO 5455, material y
tolerancia general ISO 2768. La casilla «Revisó» queda en blanco: la firma quien los revise antes de fabricar. Los
taladros y radios van en el PDF aparte (se regenera con `extraer_taladros.py`, dentro del contenedor, y
`planos_taladros.py`). El modelo del escritorio no tiene taladros dibujados. No se hizo una verificación formal de norma.
La hoja de revisión está en `docs/industrial/Nexora_Hojas_de_Confirmacion.pdf`.

Para regenerar los paquetes, desde la raíz del repositorio y con el catálogo ya construido (PowerShell, proyecto de
Compose `nexora`):

```powershell
docker run --rm -v nexora_catalog-out:/o:ro -v "${PWD}/marketplace-cad-worker/tools/catalog-builder/sources/drones:/sources/drones:ro" -v "${PWD}/docs/cad:/s:ro" -v "${PWD}/docs/cad/paquetes:/pkg" --entrypoint python nexora-catalog-builder /s/exportar_step.py
```
