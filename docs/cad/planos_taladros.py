"""Hole and radius drawings of every package, from paquetes/taladros.json. Run from the repository root:

    python docs/cad/planos_taladros.py
"""

import json
from collections import Counter
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

PACKAGES = Path(__file__).resolve().parent / "paquetes"
DATA = json.loads((PACKAGES / "taladros.json").read_text(encoding="utf-8"))
SCALES = (0.2, 0.5, 1, 2, 5, 10, 20, 50)  # ISO 5455
WIDTH, HEIGHT = landscape(A4)
ROWS = 34


def number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def scale_for(width, height):
    fits = [s for s in SCALES if width / s <= 165 and height / s <= 140]
    return fits[0] if fits else SCALES[-1]


def sheet(c, family, key, part, rows, page, label):
    scale = scale_for(part["ancho"], part["alto"])
    ratio = f"1:{number(scale)}" if scale >= 1 else f"{number(1 / scale)}:1"
    c.setLineWidth(0.8)
    c.rect(10 * mm, 10 * mm, WIDTH - 20 * mm, HEIGHT - 20 * mm)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(15 * mm, HEIGHT - 18 * mm, f"Taladros y radios: {part['nombre']} ({part['cantidad']} igual(es)){label}")
    c.setFont("Helvetica", 8)
    c.drawString(15 * mm, HEIGHT - 23 * mm,
                 f"{family} / {key}. Vista según el espesor ({number(part['espesor'])} mm). Escala {ratio}. Medidas en mm. "
                 "Tolerancia general ISO 2768. X, Y desde la esquina inferior izquierda de la vista.")
    x0, y0 = 22 * mm, 40 * mm
    point = lambda u, v: (x0 + u / scale * mm, y0 + v / scale * mm)
    c.setLineWidth(0.4)
    for line in part["lineas"]:
        path = c.beginPath()
        path.moveTo(*point(*line[0]))
        for q in line[1:]:
            path.lineTo(*point(*q))
        c.drawPath(path)
    c.setFont("Helvetica", 7)
    for edge, value, horizontal in ((0, part["ancho"], True), (0, part["alto"], False)):
        if horizontal:
            (ax, ay), (bx, _) = point(0, 0), point(value, 0)
            c.line(ax, ay - 6 * mm, bx, ay - 6 * mm)
            c.line(ax, ay - 1 * mm, ax, ay - 7 * mm)
            c.line(bx, ay - 1 * mm, bx, ay - 7 * mm)
            c.drawCentredString((ax + bx) / 2, ay - 5 * mm, number(value))
        else:
            (ax, ay), (_, by) = point(0, 0), point(0, value)
            c.line(ax - 5 * mm, ay, ax - 5 * mm, by)
            c.line(ax - 1 * mm, ay, ax - 6 * mm, ay)
            c.line(ax - 1 * mm, by, ax - 6 * mm, by)
            c.saveState()
            c.translate(ax - 6 * mm, (ay + by) / 2)
            c.rotate(90)
            c.drawCentredString(0, 1 * mm, number(value))
            c.restoreState()
    c.setFillColorRGB(0.1, 0.1, 0.75)
    for index, f in rows:
        x, y = point(f["u"], f["v"])
        c.circle(x, y, 0.5, fill=1)
        c.drawString(x + 1, y + 1, str(index))
    c.setFillColorRGB(0, 0, 0)
    columns = (195, 203, 223, 237, 251, 265)
    y = HEIGHT - 32 * mm
    c.setFont("Helvetica-Bold", 7)
    for col, title in zip(columns, ("N.º", "Rasgo", "Ø", "X", "Y", "Largo")):
        c.drawString(col * mm, y, title)
    c.setFont("Helvetica", 7)
    for index, f in rows:
        y -= 4 * mm
        kind = f["tipo"] + ("" if f["eje"] == "perpendicular" else {"en el canto": ", canto", "inclinado": ", inclin."}[f["eje"]])
        values = (str(index), kind, number(f["d"]), number(f["u"]), number(f["v"]), number(f["largo"]))
        for col, value in zip(columns, values):
            c.drawString(col * mm, y, value)
    radii = Counter(round(f["d"] / 2, 2) for f in part["rasgos"] if f["tipo"] == "radio")
    if radii:
        text = "Radios de redondeo: " + "; ".join(f"R{number(r)} ({n})" for r, n in sorted(radii.items()))
        c.drawString(15 * mm, 22 * mm, text[:190])
    c.drawString(15 * mm, 15 * mm, f"Dibujó: generado desde el STEP.   Revisó: Juan David Rivera   Fecha: ________   Hoja {page}")
    c.showPage()


for family, data in DATA.items():
    out = PACKAGES / family / f"{data['clave']}-taladros.pdf"
    c = Canvas(str(out), pagesize=(WIDTH, HEIGHT))
    page = 0
    for part in data["piezas"]:
        holes = list(enumerate((f for f in part["rasgos"] if f["tipo"] != "radio"), 1))
        chunks = [holes[i:i + ROWS] for i in range(0, len(holes), ROWS)] or [[]]
        for n, rows in enumerate(chunks):
            page += 1
            sheet(c, family, data["clave"], part, rows, page, " (continuación)" if n else "")
    c.save()
    print(out.name, page, "hojas")
