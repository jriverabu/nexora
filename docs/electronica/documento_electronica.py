"""Electronics document of the two music box versions. Run from the repository root."""

import sys
from pathlib import Path

from reportlab.lib.units import mm

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build_docs import COBALT, INK, LINE, PAPER, Board, build, h1, h2, p, panel, table  # noqa: E402


def diagram(left, centre, right):
    """Block diagram: power and inputs on the left, controller in the middle, outputs on the right."""

    def draw(canvas, width, height):
        box_w = width * 0.27

        def box(x, y, text, fill, ink, h=11 * mm):
            panel(canvas, x, y, box_w, h, fill)
            canvas.setFillColor(ink)
            canvas.setFont("AB", 8.5)
            canvas.drawCentredString(x + box_w / 2, y + h / 2 - 3, text)

        middle_x, centre_y = (width - box_w) / 2, height / 2
        box(middle_x, centre_y - 11 * mm, centre, COBALT, PAPER, 22 * mm)
        for names, x, edge in ((left, 0, middle_x), (right, width - box_w, middle_x + box_w)):
            step = height / len(names)
            for index, name in enumerate(names):
                y = height - step * (index + 0.5) - 5.5 * mm
                box(x, y, name, LINE, INK)
                canvas.setStrokeColor(COBALT)
                canvas.setLineWidth(1)
                start = x + box_w if x == 0 else x
                canvas.line(start, y + 5.5 * mm, edge, centre_y)

    return Board(80, draw)


story = [
    *h1("Sobre este documento"),
    p("Reconstruye el diseño electrónico descrito en el aporte de Andrés Gustavo Pinilla Martínez al documento de "
      "entrega final. Los esquemáticos, las placas, los Gerber y los modelos STEP originales de KiCad no están en este "
      "repositorio: pídanselos al autor y agréguenlos en esta carpeta. Lo que aquí figura como propuesta (pines, "
      "consumos) no sale de sus archivos y debe verificarse contra ellos."),
    *h1("Caja mecánica"),
    p("Un motor N20 con encoder hace girar un cilindro con pines sobre un peine de 18 notas. PCB de 52 x 36 mm."),
    diagram(["2 pilas AA", "Protección y 3,3 V", "Sensor de tapa (reed)", "Encoder del motor"], "ATtiny1616",
            ["MOSFET", "Motor N20", "Conector UPDI"]),
    *h2("Componentes"),
    *table([["Bloque", "Componente", "Función"],
            ["Control", "Microcontrolador ATtiny1616", "Arranca, regula y detiene el motor"],
            ["Potencia", "MOSFET y motor N20 con encoder", "Mueve el cilindro a unas 9,6 rpm (reducción 11:40)"],
            ["Alimentación", "2 pilas AA, fusible reseteable, diodo de protección, módulo elevador/reductor", "3,3 V estables"],
            ["Entrada", "Reed switch con imán en la tapa (a menos de 1 mm)", "Suena solo con la tapa abierta"],
            ["Programación", "Conector UPDI", "Carga del firmware"]], [30, 82, 58]),
    *h1("Caja eléctrica"),
    p("Reproductor de hasta 20 canciones cargadas por USB, con la tapa siempre cerrada."),
    diagram(["Batería LiPo", "Carga TP4056", "Interruptor", "5 pulsadores"], "Raspberry Pi Pico",
            ["Pantalla OLED", "MAX98357A", "Parlante", "USB (canciones)"]),
    *h2("Componentes"),
    *table([["Bloque", "Componente", "Función"],
            ["Control", "Raspberry Pi Pico (RP2040)", "Reproducción e interfaz"],
            ["Pantalla", "OLED por I2C", "Canción y volumen"],
            ["Audio", "Amplificador I2S MAX98357A y parlante", "Salida de sonido"],
            ["Controles", "Volumen -, anterior, play/pausa, siguiente, volumen +", "Selección"],
            ["Alimentación", "LiPo, módulo TP4056, interruptor", "Energía y recarga"]], [30, 82, 58]),
    *h2("Asignación de pines propuesta"),
    *table([["Señal", "Pin del Pico"],
            ["OLED SDA / SCL", "GP4 / GP5"],
            ["I2S DIN / BCLK / LRC", "GP9 / GP10 / GP11"],
            ["Pulsadores (con pull-up interno)", "GP16 a GP20"],
            ["Alimentación del amplificador", "VSYS y GND"]], [90, 80]),
    *h2("Por verificar antes de fabricar"),
    p("Módulo TP4056 con protección de batería; consumo del amplificador a volumen máximo frente a la capacidad de la "
      "LiPo; corriente de arranque del motor N20 frente al fusible; y el DRC de ambas placas en los archivos originales."),
]

build("electronica/Nexora_Electronica_Cajas_Musicales.pdf", "Electrónica", "Cajas musicales: versión mecánica y eléctrica",
      story)
