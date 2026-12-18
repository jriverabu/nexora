# Electrónica de las cajas musicales

Reconstrucción a partir de la descripción del diseño; no son los archivos originales del autor.

- `Nexora_Electronica_Cajas_Musicales.pdf`: esquemas, listas de redes y placas.
- `kicad/caja_mecanica`, `kicad/caja_electrica`: proyectos de KiCad 10, Gerber (`*_gerber.zip`), STEP e informes ERC y DRC.
- `circuitos.py`: la única fuente de los circuitos.

Para regenerar (PowerShell, desde la raíz del repositorio):

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" docs/electronica/generar_kicad.py
```

```powershell
python docs/electronica/documento_electronica.py
```

Antes de fabricar, medir los módulos que se compren y comprobar el orden y la separación de sus pines.
