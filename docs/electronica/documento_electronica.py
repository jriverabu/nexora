"""Schematics, netlists and connection check of the two music box versions. Run from the repository root.

    python docs/electronica/documento_electronica.py

The circuits below are the single source: the drawing, the CSV netlists and the check are produced from them.
"""

import csv
import sys
from pathlib import Path

from reportlab.lib.units import mm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_docs import COBALT, INK, LINE, PAPER, Board, build, h1, h2, p, table  # noqa: E402
from circuitos import ELECTRIC, MECHANICAL, check, nets  # noqa: E402

def schematic(circuit):
    height = max(top + 8 + 4.6 * max(sum(x[0] == s for x in pins) for s in "LR") for _, _, _, top, pins in circuit) + 4

    def draw(canvas, width, board_height):
        column = width / 3
        box_w, stub = 27 * mm, 3.5 * mm
        for ref, value, col, top, pins in circuit:
            rows = max(sum(x[0] == s for x in pins) for s in "LR")
            x = col * column + (column - box_w) / 2
            box_h = (6 + 4.6 * rows) * mm
            y = board_height - top * mm - box_h
            canvas.setStrokeColor(INK)
            canvas.setFillColor(PAPER)
            canvas.setLineWidth(0.8)
            canvas.rect(x, y, box_w, box_h, fill=1)
            canvas.setFillColor(INK)
            canvas.setFont("AB", 7)
            canvas.drawCentredString(x + box_w / 2, y + box_h + 2, f"{ref}  {value}")
            for side in "LR":
                for index, (_, number, name, net) in enumerate([q for q in pins if q[0] == side]):
                    py = y + box_h - (5 + 4.6 * index) * mm
                    edge = x if side == "L" else x + box_w
                    end = edge - stub if side == "L" else edge + stub
                    text = canvas.drawString if side == "R" else canvas.drawRightString
                    inner = canvas.drawString if side == "L" else canvas.drawRightString
                    canvas.setStrokeColor(COBALT if net else LINE)
                    canvas.line(edge, py, end, py)
                    canvas.setFont("AB", 6.5)
                    canvas.setFillColor(COBALT)
                    text(end + (1 if side == "R" else -1), py - 2, net or "NC")
                    canvas.setFillColor(INK)
                    canvas.setFont("AB", 6)
                    inner(edge + (2 if side == "L" else -2), py - 2, name or number)
                    canvas.setFont("AB", 5)
                    (canvas.drawString if side == "L" else canvas.drawRightString)(
                        end + (0 if side == "L" else 0), py + 1.5, number)

    return Board(height, draw)


def netlist(circuit, name):
    with open(HERE / name, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["red", "pines"])
        writer.writerows((net, " ".join(pins)) for net, pins in nets(circuit).items())


def section(title, intro, circuit, file, notes):
    problems = check(circuit)
    if problems:
        raise SystemExit(f"{title}: {problems}")
    netlist(circuit, file)
    print(f"{title}: {len(circuit)} componentes, {len(nets(circuit))} redes, sin errores")
    return [*h1(title), p(intro), schematic(circuit),
            *h2("Lista de redes"),
            *table([["Red", "Pines"]] + [[net, ", ".join(pins)] for net, pins in nets(circuit).items()], [30, 140]),
            *h2("A tener en cuenta"), *[p(n) for n in notes]]


story = [
    *h1("Sobre este documento"),
    p("Esquemáticos redibujados a partir de la descripción del diseño de Andrés Gustavo Pinilla Martínez en el documento "
      "de entrega final. No son sus archivos de KiCad: la asignación de pines, los valores de resistencias y "
      "condensadores y los diodos de protección son una propuesta que debe compararse con los originales. No incluye "
      "placas ni Gerber."),
    p("Las líneas con el mismo nombre de red están conectadas entre sí. Un programa revisa que no haya referencias ni "
      "pines repetidos ni redes que lleguen a un solo pin; no sustituye una verificación eléctrica ni de reglas de diseño."),
    *section("Caja mecánica", "Un motor N20 con encoder hace girar un cilindro con pines sobre un peine de 18 notas. "
             "PCB prevista de 52 x 36 mm.", MECHANICAL, "redes_caja_mecanica.csv",
             ["Para 9,6 rpm en el cilindro con la reducción 11:40 el motor debe dar unas 35 rpm a 3,3 V. Un N20 de 50 rpm "
              "a 6 V da cerca de 27 rpm: hay que escoger uno de al menos 70 rpm a 6 V.",
              "Medir la corriente de arranque del motor para elegir el fusible y el módulo de 3,3 V."]),
    *section("Caja eléctrica", "Reproductor de hasta 20 canciones cargadas por USB, con la tapa siempre cerrada.",
             ELECTRIC, "redes_caja_electrica.csv",
             ["D1 es necesario: sin él, al conectar el USB del Pico entraría tensión a la batería por el interruptor.",
              "Los pulsadores usan la resistencia interna del Pico.",
              "Comprobar el consumo del amplificador a volumen máximo frente a la capacidad de la batería."]),
]

build("electronica/Nexora_Electronica_Cajas_Musicales.pdf", "Electrónica", "Cajas musicales: versión mecánica y eléctrica",
      story)
