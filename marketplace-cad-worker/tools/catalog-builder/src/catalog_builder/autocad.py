"""AutoCAD integration: draws the DWG plano of a model with the Visual Basic Script ``tools/autocad/GenerarPlano.vbs``.

The script writes an AutoCAD command script (.scr) and runs ``accoreconsole.exe`` (the AutoCAD core engine, no
user interface). It only works on Windows with AutoCAD installed; everywhere else ``autocad_available`` is False and
the callers skip the DWG.
"""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "autocad" / "GenerarPlano.vbs"
TIMEOUT_S = 180


class AutoCadError(Exception):
    """AutoCAD is not available or did not produce the drawing."""


def autocad_available() -> bool:
    if sys.platform != "win32" or not SCRIPT.is_file():
        return False
    if os.environ.get("ACCORECONSOLE"):
        return Path(os.environ["ACCORECONSOLE"]).is_file()
    root = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Autodesk"
    return root.is_dir() and any(root.glob("AutoCAD*/accoreconsole.exe"))


def draw_dwg(out_base: Path, size_mm: tuple[float, float, float], title: str, parts: Sequence[str]) -> Path:
    """Write ``<out_base>.dwg`` with the three views, dimensions and parts list. Returns the path."""
    if not autocad_available():
        raise AutoCadError("AutoCAD (accoreconsole.exe) is not available on this machine")
    out_base.parent.mkdir(parents=True, exist_ok=True)
    x, y, z = size_mm
    command = [
        "cscript",
        "//nologo",
        str(SCRIPT),
        str(out_base),
        f"{x:.3f}",
        f"{y:.3f}",
        f"{z:.3f}",
        title,
        ";".join(p.replace(";", ",") for p in parts),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=TIMEOUT_S, check=False)
    except subprocess.TimeoutExpired:
        raise AutoCadError(f"AutoCAD did not finish in {TIMEOUT_S} s") from None
    dwg = out_base.with_suffix(".dwg")
    if result.returncode != 0 or not dwg.is_file():
        raise AutoCadError(f"GenerarPlano.vbs failed ({result.returncode}): {result.stdout.strip()[:300]}")
    return dwg
