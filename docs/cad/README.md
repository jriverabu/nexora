# Paquete CAD/CAM

Una configuración de cada familia, en `paquetes/<familia>/`:

| Archivo | Contenido |
|---|---|
| `.step` | Modelo 3D editable (Inventor, Fusion, FreeCAD) |
| `-planos.pdf` | Vistas con cotas, lista de piezas, despiece, despiece explosionado, ficha mecatrónica, plan de corte si aplica y modelo 3D |
| `-vista3d.glb` | Modelo para visores web |
| `-lista-de-piezas.csv` | Piezas y cantidades |

La parametrización editable es el código de `marketplace-cad-worker/tools/`. La aplicación genera los mismos planos para
cualquier otra configuración. Los planos no están certificados contra una norma de dibujo (ISO 128, NTC): revísenlos
antes de fabricar.

Para regenerar los paquetes, desde la raíz del repositorio y con el catálogo ya construido (PowerShell, proyecto de
Compose `nexora`):

```powershell
docker run --rm -v nexora_catalog-out:/o:ro -v "${PWD}/marketplace-cad-worker/tools/catalog-builder/sources/drones:/sources/drones:ro" -v "${PWD}/docs/cad:/s:ro" -v "${PWD}/docs/cad/paquetes:/pkg" --entrypoint python nexora-catalog-builder /s/exportar_step.py
```
