"""The two music box circuits: single source for the PDF, the netlists and the KiCad projects."""

# Component: reference, value, column, top edge (mm), pins. A pin is (side, number, name, net); net None = not connected.


def part(ref, value, col, top, left=(), right=()):
    pins = [("L", *x) for x in left] + [("R", *x) for x in right]
    return ref, value, col, top, pins


MECHANICAL = [
    part("BT1", "2 pilas AA", 0, 4, right=[("+", "3 V", "BAT+"), ("-", "0 V", "GND")]),
    part("F1", "Fusible reseteable", 0, 24, left=[("1", "", "BAT+")], right=[("2", "", "VF")]),
    part("D1", "Schottky (polaridad)", 0, 40, left=[("A", "", "VF")], right=[("K", "", "VIN")]),
    part("PS1", "Elevador/reductor 3,3 V", 0, 56, left=[("1", "VIN", "VIN"), ("2", "GND", "GND")], right=[("3", "VOUT", "3V3")]),
    part("C1", "100 nF", 0, 80, left=[("1", "", "3V3")], right=[("2", "", "GND")]),
    part("U1", "ATtiny1616 (SOIC-20)", 1, 4,
         left=[("1", "VDD", "3V3"), ("20", "GND", "GND"), ("16", "UPDI", "UPDI")],
         right=[("11", "PB0", "PWM"), ("17", "PA1", "ENC_A"), ("18", "PA2", "ENC_B"), ("4", "PA6", "REED")]),
    part("J1", "Programación UPDI", 1, 44, left=[("1", "UPDI", "UPDI"), ("2", "VCC", "3V3"), ("3", "GND", "GND")]),
    part("S1", "Reed de la tapa", 1, 70, left=[("1", "", "REED")], right=[("2", "", "GND")]),
    part("R1", "100 ohm", 2, 4, left=[("1", "", "PWM")], right=[("2", "", "GATE")]),
    part("R2", "100 kohm", 2, 20, left=[("1", "", "GATE")], right=[("2", "", "GND")]),
    part("Q1", "MOSFET N lógico", 2, 36, left=[("G", "G", "GATE")], right=[("D", "D", "MOT-"), ("S", "S", "GND")]),
    part("M1", "Motor N20 con encoder", 2, 58,
         left=[("1", "M+", "3V3"), ("2", "M-", "MOT-"), ("3", "VCC", "3V3")],
         right=[("4", "GND", "GND"), ("5", "C1", "ENC_A"), ("6", "C2", "ENC_B")]),
    part("D2", "1N5819 (volante)", 2, 88, left=[("A", "", "MOT-")], right=[("K", "", "3V3")]),
]

ELECTRIC = [
    part("BT1", "LiPo 3,7 V", 0, 4, right=[("+", "", "BAT+"), ("-", "", "BAT-")]),
    part("U2", "TP4056 con protección", 0, 24, left=[("1", "B+", "BAT+"), ("2", "B-", "BAT-")],
         right=[("3", "OUT+", "OUT+"), ("4", "OUT-", "GND")]),
    part("SW1", "Interruptor", 0, 52, left=[("1", "", "OUT+")], right=[("2", "", "SW_OUT")]),
    part("D1", "Schottky", 0, 68, left=[("A", "", "SW_OUT")], right=[("K", "", "VSYS")]),
    part("DS1", "OLED I2C", 0, 84, left=[("1", "VCC", "3V3"), ("2", "GND", "GND")], right=[("3", "SDA", "SDA"), ("4", "SCL", "SCL")]),
    part("U1", "Raspberry Pi Pico", 1, 4,
         left=[("39", "VSYS", "VSYS"), ("36", "3V3", "3V3"), ("38", "GND", "GND"), ("6", "GP4", "SDA"), ("7", "GP5", "SCL")],
         right=[("12", "GP9", "DIN"), ("14", "GP10", "BCLK"), ("15", "GP11", "LRC"), ("21", "GP16", "B1"),
                ("22", "GP17", "B2"), ("24", "GP18", "B3"), ("25", "GP19", "B4"), ("26", "GP20", "B5")]),
    part("U3", "MAX98357A (módulo)", 2, 4, left=[("1", "Vin", "VSYS"), ("2", "GND", "GND"), ("3", "DIN", "DIN"),
                                                 ("4", "BCLK", "BCLK"), ("5", "LRC", "LRC")],
         right=[("6", "SPK+", "SPK+"), ("7", "SPK-", "SPK-")]),
    part("LS1", "Parlante 4-8 ohm", 2, 38, left=[("1", "", "SPK+")], right=[("2", "", "SPK-")]),
    *[part(f"S{i}", name, 2, 40 + 15 * i, left=[("1", "", f"B{i}")], right=[("2", "", "GND")])
      for i, name in enumerate(("Volumen -", "Anterior", "Play / pausa", "Siguiente", "Volumen +"), 1)],
]


def nets(circuit):
    found = {}
    for ref, _, _, _, pins in circuit:
        for _, number, _, net in pins:
            if net:
                found.setdefault(net, []).append(f"{ref}.{number}")
    return dict(sorted(found.items()))


def check(circuit):
    """Problems of the netlist: repeated references or pins, and nets that reach a single pin."""
    problems = []
    refs = [c[0] for c in circuit]
    problems += [f"referencia repetida: {r}" for r in sorted(set(refs)) if refs.count(r) > 1]
    for ref, _, _, _, pins in circuit:
        numbers = [x[1] for x in pins]
        problems += [f"pin repetido: {ref}.{n}" for n in sorted(set(numbers)) if numbers.count(n) > 1]
    problems += [f"red con un solo pin: {net}" for net, pins in nets(circuit).items() if len(pins) < 2]
    return problems
