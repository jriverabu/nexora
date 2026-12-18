"""Manufacturing and cost report from the measured CAD models. Run from the repository root:

    python docs/industrial/costos.py

Quantities come from docs/cad/paquetes/medidas.json, prices from proveedores.json. Times are computed with the
process rates declared below; they are engineering assumptions, not shop measurements.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_docs import SMALL, build, h1, h2, p, table  # noqa: E402

DATA = json.loads((HERE / "proveedores.json").read_text(encoding="utf-8"))
MEASURES = json.loads((HERE.parent / "cad/paquetes/medidas.json").read_text(encoding="utf-8"))
PRICES = DATA["materiales"]

ASSUMED = json.loads((HERE / "supuestos.json").read_text(encoding="utf-8"))
SMMLV, TRANSPORT_AID, BENEFITS = ASSUMED["salario_minimo"], ASSUMED["auxilio_transporte"], ASSUMED["factor_prestacional"]
HOUR = (SMMLV + TRANSPORT_AID) * BENEFITS / ASSUMED["horas_mes"]
OVERHEAD, MARGIN, TAX, WASTE = (ASSUMED[k] for k in ("indirectos", "margen", "iva", "desperdicio"))
MEASURED = ASSUMED["tiempos_medidos"]


def money(value):
    return "$ " + f"{value:,.0f}".replace(",", ".")


def unit(code):
    """Price of one unit of the material (m, m2, l or piece)."""
    return PRICES[code]["precio"] / PRICES[code]["por"]


def per_m3(code, thickness_m):
    return unit(code) / thickness_m


def parts(family, *prefixes):
    found = [x for x in MEASURES[family]["piezas"] if x["nombre"].startswith(prefixes)]
    if not found:
        raise SystemExit(f"{family}: no parts named {prefixes}")
    return found


def volume(items):
    return sum(x["volumen"] for x in items) / 1e9


def surface(items):
    return sum(x["area"] for x in items) / 1e6


def outline(items):
    """Length to cut, in metres: the rectangle of the two largest sides of every part."""
    return sum(2 * (x["dims"][1] + x["dims"][2]) for x in items) / 1000


def line(name, code, quantity, measure, price, basis):
    supplier = PRICES[code]["proveedor"] if code in PRICES else "Cotización del equipo de drones"
    return {"material": name, "proveedor": supplier, "cantidad": quantity, "unidad": measure, "precio": price, "base": basis}


def music():
    family = "cajas_musicales"
    wood = parts(family, "Caja", "Tapa")
    board = volume(wood) / 0.003 * (1 + WASTE)
    materials = [
        line("MDF 3 mm (caja y tapas)", "MDF_3", board, "m2", unit("MDF_3"), "volumen de las piezas / 3 mm, con desperdicio"),
        line("Mecanismo musical de 18 notas", "MUSIC_MECHANISM", 1, "und", unit("MUSIC_MECHANISM"), "un mecanismo"),
        line("Motorreductor N20 con encoder", "N20_MOTOR", 1, "und", unit("N20_MOTOR"), "diseño de la versión mecánica"),
        line("Barniz", "VARNISH", surface(wood) * 2 / 10, "l", unit("VARNISH"), "2 manos, 10 m2 por litro"),
    ]
    cut = sum(x["contorno"] for x in wood) / 1000
    times = [("Corte láser", cut / 0.6 + 3 * len(wood), f"{cut:.1f} m de contorno a 0,6 m/min + 3 min por pieza"),
             ("Grabado del diseño", 30, "estimado fijo"),
             ("Lijado y barniz", surface(wood) * 28, "28 min por m2 (lijado y 2 manos)"),
             ("Ensamble de la caja", 8 * len(wood), "8 min por pieza"),
             ("Mecanismo, electrónica y afinación", 60, "estimado fijo"),
             ("Empaque", 20, "estimado fijo")]
    return "Caja de música", materials, times


def furniture_times(boards, hardware, pack):
    return [("Corte de tableros o madera", outline(boards) / 3 + 5 * len(boards), f"{outline(boards):.1f} m a 3 m/min + 5 min por pieza"),
            ("Lijado y acabado", surface(boards) * 28, f"{surface(boards):.1f} m2 a 28 min por m2"),
            ("Ensamble de la estructura", 8 * len(boards), "8 min por pieza"),
            ("Instalación de herrajes", 4 * hardware, f"{hardware} herrajes a 4 min"),
            ("Revisión y empaque", pack, "estimado fijo")]


def desk():
    family = "muebles_interior"
    boards = parts(family, "Panel_Pared", "Tablero", "Frente", "Estructura", "Caja_Cajon")
    arms = parts(family, "Brazo")
    faces = sum(x["dims"][1] * x["dims"][2] for x in parts(family, "Panel_Pared", "Tablero")) / 1e6
    tube = sum(x["dims"][2] for x in arms) / 1000
    strip = parts(family, "Tira")[0]["dims"][2] / 1000
    materials = [
        line("MDF (tableros y cajón)", "WOOD_BOARD", volume(boards) * (1 + WASTE), "m3", per_m3("WOOD_BOARD", 0.015), "volumen de las piezas, precio por volumen del tablero de 15 mm"),
        line("Fórmica blanca", "WHITE_LAMINATE", faces * 2 * (1 + WASTE), "m2", unit("WHITE_LAMINATE"), "dos caras de panel y tablero"),
        line("Tubo para brazos plegables", "STEEL_TUBE", tube, "m", unit("STEEL_TUBE"), "largo de los brazos"),
        line("Bisagra", "HINGE_INDUSTRIAL", 2, "und", unit("HINGE_INDUSTRIAL"), "modelo"),
        line("Pistón a gas", "GAS_DAMPER", 2, "und", unit("GAS_DAMPER"), "modelo"),
        line("Corredera de cajón", "DRAWER_RUNNER", 1, "und", unit("DRAWER_RUNNER"), "ficha técnica"),
        line("Tirador", "DRAWER_HANDLE", 1, "und", unit("DRAWER_HANDLE"), "modelo"),
        line("Tira LED", "LED_STRIP", strip, "m", unit("LED_STRIP"), "largo en el modelo"),
        line("Puerto de carga USB-C", "USB_C_MODULE", 1, "und", unit("USB_C_MODULE"), "modelo"),
        line("Tornillos para madera", "WOOD_SCREWS", 40, "und", unit("WOOD_SCREWS"), "estimado"),
    ]
    return "Mueble de estudio para corredor", materials, furniture_times(boards, 10, 30)


def outdoor():
    family = "muebles_exterior"
    wood = parts(family, "Tablero", "Asiento", "Base_")
    bolts = len(parts(family, "Tornillo"))
    materials = [
        line("Pino inmunizado", "TREATED_TIMBER", volume(wood) * (1 + WASTE), "m3", per_m3("TREATED_TIMBER", 0.025 * 0.085), "volumen de las piezas de madera"),
        line("Barniz", "VARNISH", surface(wood) * 2 / 10, "l", unit("VARNISH"), "2 manos, 10 m2 por litro"),
        line("Perno M10 con tuerca", "BOLT_M10", bolts, "und", unit("BOLT_M10"), "tornillos del modelo"),
        line("Anclaje al piso", "ANCHOR", 4, "und", unit("ANCHOR"), "estimado"),
        line("Sombrilla completa", "UMBRELLA_POLE", 1, "und", unit("UMBRELLA_POLE"), "comercial, no se fabrica"),
    ]
    return "Mesa de estudio exterior", materials, furniture_times(wood, bolts + 4, 45)


def drone():
    materials = [
        line("Chasis impreso en PETG-CF", "DRONE_PRINT", 1, "und", 65_300, "cotización en empresa de impresión 3D"),
        line("Tornillería del chasis, acero inoxidable", "DRONE_HW", 1, "und", 20_500, "cotización del equipo"),
    ]
    times = [("Ensamble y revisión", 4 * len(MEASURES["drones"]["piezas"]), "4 min por pieza"), ("Empaque", 15, "estimado fijo")]
    return "Chasis de dron True X 5 pulgadas", materials, times


def timed(name, times):
    """Replaces calculated minutes with the ones measured in the workshop."""
    return [(n, MEASURED[name][n], "cronometrado") if n in MEASURED.get(name, {}) else (n, m, why) for n, m, why in times]


def price(materials, times, margin=MARGIN, waste_factor=1.0, time_factor=1.0):
    material = sum(x["cantidad"] * x["precio"] for x in materials) * waste_factor
    labor = sum(t[1] for t in times) / 60 * HOUR * time_factor
    return (material + labor) * (1 + OVERHEAD) * (1 + margin) * (1 + TAX)


def costed(materials, times):
    material = sum(x["cantidad"] * x["precio"] for x in materials)
    labor = sum(t[1] for t in times) / 60 * HOUR
    overhead = (material + labor) * OVERHEAD
    margin = (material + labor + overhead) * MARGIN
    tax = (material + labor + overhead + margin) * TAX
    return [("Materia prima", material), ("Mano de obra", labor), ("Costos indirectos", overhead),
            ("Margen", margin), ("IVA", tax)]


def calculate():
    out = []
    for key, function in (("cajas_musicales", music), ("muebles_interior", desk), ("muebles_exterior", outdoor),
                          ("drones", drone)):
        name, materials, times = function()
        out.append((name, materials, timed(name, times), MEASURES[key]["clave"]))
    return out


def story():
    results = calculate()
    out = [*h1("Resumen"), p("Costo y precio de venta de la configuración de cada familia que está en el paquete CAD/CAM. "
                             f"Precios consultados el {DATA['consulta']}, en pesos colombianos, sin transporte.")]
    summary = [["Producto", "Materia prima", "Tiempo", "Precio de venta con IVA"]]
    for name, materials, times, _ in results:
        values = costed(materials, times)
        summary.append([name, money(values[0][1]), f"{sum(t[1] for t in times) / 60:.1f} h".replace(".", ","),
                        money(sum(v for _, v in values))])
    out += table(summary, [68, 34, 24, 44])
    out += h2("Supuestos")
    out += table([["Supuesto", "Valor"],
                  ["Hora de operario", f"{money(HOUR)}: (salario mínimo 2026 + auxilio de transporte) x {BENEFITS} / {ASSUMED['horas_mes']} h (semana de 42 h, Ley 2101 de 2021)"],
                  ["Indirectos, margen, IVA", f"{OVERHEAD:.0%}, {MARGIN:.0%}, {TAX:.0%}"],
                  ["Desperdicio de material", f"{WASTE:.0%}"],
                  ["Tiempos", "Calculados con las tasas de cada hoja; los cronometrados se marcan como tales"],
                  ["Estado", ASSUMED["confirmado_por"] or "Estimado, pendiente de que Industrial lo confirme"]], [45, 125])
    why = ASSUMED["justificacion"]
    out += h2("De dónde salen")
    out += table([["Valor", "Respaldo"],
                  ["Salario mínimo y auxilio", "<link href=\"https://normograma.mintic.gov.co/mintic/compilacion/docs/decreto_0159_2026.htm\" color=\"#2b2fd9\">Decreto 0159 de 2026</link> (fijación transitoria: revisar que siga vigente)"],
                  ["Factor prestacional", why["factor_prestacional"] + ". <link href=\"https://www.gerencie.com/porcentajes-prestaciones-sociales.html\" color=\"#2b2fd9\">Porcentajes</link>. Con la exoneración del art. 114-1 del Estatuto Tributario sería cerca de 1,38"],
                  ["Horas al mes", why["horas_mes"] + " (Ley 2101 de 2021)"], ["IVA", why["iva"]]] +
                 [[label, why[key] + ". Estimación sin fuente"] for label, key in (
                     ("Indirectos", "indirectos"), ("Margen", "margen"), ("Desperdicio", "desperdicio"),
                     ("Tiempos de proceso", "tiempos"))], [45, 125])
    out += h2("Sensibilidad del precio de venta")
    out += table([["Producto", "Margen 20 %", "Margen 40 %", "Tiempos +50 %", "Material +10 %"]] + [
        [n, money(price(m, t, margin=0.2)), money(price(m, t, margin=0.4)), money(price(m, t, time_factor=1.5)),
         money(price(m, t, waste_factor=1.1))] for n, m, t, _ in results], [58, 28, 28, 28, 28])
    for name, materials, times, key in results:
        out += [*h1(name), p(f"Configuración: {key}", SMALL), *h2("Matriz de materia prima")]
        out += table([["Material y proveedor", "Cantidad", "Precio unitario", "Costo", "De dónde sale la cantidad"]] + [
            [f"{x['material']}<br/>{x['proveedor']}", f"{x['cantidad']:.3g} {x['unidad']}", money(x["precio"]),
             money(x["cantidad"] * x["precio"]), x["base"]] for x in materials], [52, 20, 28, 24, 46])
        out += h2("Hoja de tiempos")
        out += table([["Proceso", "Minutos", "Cálculo"]] + [[n, f"{m:.0f}", why] for n, m, why in times], [62, 20, 88])
        values = costed(materials, times)
        out += h2("Precio de venta")
        out += table([["Concepto", "Valor"]] + [[n, money(v)] for n, v in values] +
                     [["<b>Precio de venta</b>", f"<b>{money(sum(v for _, v in values))}</b>"]], [120, 50])
    out += [*h1("Proveedores"), p("«Comprobado»: la página mostraba ese precio el día de la consulta. «Por confirmar»: "
                                  "precio del buscador que la página no permitió comprobar.")]
    used = {x["proveedor"] for _, m, _, _ in results for x in m}
    out += table([["Proveedor y producto", "Precio publicado", "Estado"]] + [
        [f"<b>{r['proveedor']}</b>. {r['producto']}<br/><link href=\"{r['url']}\" color=\"#2b2fd9\">Ver página</link>",
         money(r["precio"]), "Comprobado" if r["verificado"] else "Por confirmar"]
        for r in PRICES.values() if r["proveedor"] in used and r.get("usado", True)], [112, 30, 28])
    out += [*h2("No incluido"), p("Microcontrolador, PCB y demás electrónica de la caja de música; fuente, sensor y cerradura "
                                  "opcionales del escritorio; panel solar y batería de la mesa exterior; motores y electrónica "
                                  "del dron; transporte. La cotización del dron es la del equipo y no tiene enlace.")]
    return out


build("industrial/Nexora_Informe_de_Manufactura_y_Costos.pdf", "Manufactura y costos",
      "Materia prima, tiempos de proceso y precio de venta", story())


def forms():
    """Blank sheets for the people who have to confirm, time and review."""
    labels = {"salario_minimo": "Salario mínimo", "auxilio_transporte": "Auxilio de transporte",
              "factor_prestacional": "Factor prestacional", "horas_mes": "Horas al mes", "indirectos": "Costos indirectos",
              "margen": "Margen", "iva": "IVA", "desperdicio": "Desperdicio"}
    out = [*h1("Confirmación de supuestos"),
           p("Escriban el valor confirmado, pásenlo a docs/industrial/supuestos.json y vuelvan a generar el informe.")]
    out += table([["Supuesto", "Usado", "Confirmado"]] +
                 [[v, str(ASSUMED[k]).replace(".", ","), ""] for k, v in labels.items()], [80, 45, 45])
    out += h2("Precios por confirmar")
    out += table([["Producto", "Usado", "Precio visto", "Fecha"]] +
                 [[f"{r['proveedor']}. {r['producto']}", money(r["precio"]), "", ""]
                  for r in PRICES.values() if not r["verificado"] and r.get("usado", True)], [95, 25, 28, 22])
    out += [p("Nombre y firma: ______________________________   Fecha: ______________")]
    out += [*h1("Hoja de cronometraje"),
            p("Tres repeticiones por proceso, en minutos. El promedio va en tiempos_medidos de supuestos.json.")]
    for name, _, times, _ in calculate():
        out += h2(name)
        out += table([["Proceso", "Calculado", "Toma 1", "Toma 2", "Toma 3"]] +
                     [[n, f"{m:.0f}", "", "", ""] for n, m, _ in times], [74, 24, 24, 24, 24])
    out += [*h1("Revisión de planos"),
            p("Para quien revisa antes de fabricar. Planos generales y de taladros en docs/cad/paquetes.")]
    out += table([["Qué revisar", "Cumple", "Observación"]] + [[x, "", ""] for x in (
        "Rótulo completo: nombre, escala, unidades, material, tolerancia",
        "Símbolo de primer diedro y vistas coherentes", "Cotas generales iguales a las del modelo STEP",
        "Cada pieza tiene su vista acotada", "Diámetros y posiciones de los taladros",
        "Ajustes y tolerancias de las piezas que encajan", "Lista de piezas igual al despiece",
        "Material y acabado fabricables")], [95, 20, 55])
    for data in MEASURES.values():
        out += [p(f"{data['clave']}. Revisó ______________________  Firma ______________  Fecha ________")]
    return out


build("industrial/Nexora_Hojas_de_Confirmacion.pdf", "Hojas de confirmación",
      "Supuestos, cronometraje y revisión de planos", forms())
