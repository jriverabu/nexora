"""Loads the suppliers into a running Nexora and builds the manufacturing and cost report.

Usage (local installation only):  python docs/industrial/informe_manufactura.py <creds.json> [api_url]
creds.json holds {"admin": {"email", "password"}, "client": {"email", "password"}}.
It changes supplier data, material prices and pricing parameters of that installation.
"""

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_docs import BODY, SMALL, build, h1, h2, p, table  # noqa: E402

DATA = json.loads((HERE / "proveedores.json").read_text(encoding="utf-8"))
TRM = DATA["trm_cop_por_usd"]
CREDS = json.loads(Path(sys.argv[1]).read_text())
API = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "http://localhost:8200/api/v1"

# Business assumptions, to be confirmed by the industrial engineering team.
SMMLV, TRANSPORT_AID, BENEFITS, WORK_DAYS = 1_750_905, 249_095, 1.52, 24
DAY_COP = (SMMLV + TRANSPORT_AID) * BENEFITS / WORK_DAYS
MARGIN, OVERHEAD, TAX = 30, 10, 19

CASES = [
    ("MUSIC_BOX_3D", "Caja de música", {"diseno": "mandala", "tamano": "grande"}),
    ("INTERIOR_DESK_3D", "Mueble de estudio para corredor", {"largo": "140", "ancho": "60", "pasillo": "150", "tipo": "abatible", "cajon": "con", "acabado": "nogal", "accesorios": "luzusb"}),
    ("EXTERIOR_TABLE_3D", "Mesa de estudio exterior", {"forma": "rectangular", "capacidad": "6", "sombrilla": "abierta", "acabado": "madera"}),
    ("DRONE_FRAME_FPV", "Chasis de dron", {"configuracion": "hexa", "helice": "4", "brazos": "plegables", "bahia": "con"}),
]


def call(path, data=None, token=None, method=None):
    headers = {"content-type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        return json.load(urllib.request.urlopen(request, timeout=90))
    except urllib.error.HTTPError as error:
        raise SystemExit(f"{method or ''} {path}: {error.code} {error.read()[:400].decode()}")


def login(who):
    return call("/auth/login", {k: CREDS[who][k] for k in ("email", "password")})["access_token"]


def items(result):
    return result["items"] if isinstance(result, dict) else result


def load_data(admin):
    now = (datetime.now(timezone.utc) - timedelta(seconds=30)).isoformat()
    materials = {m["code"]: m for m in items(call("/admin/materials?page_size=100", token=admin))}
    for code, row in DATA["materiales"].items():
        material = materials[code]
        call(f"/admin/materials/{material['id']}", {
            "name": material["name"].replace(" (PLACEHOLDER)", ""),
            "description": row["producto"],
            "supplier_name": row["proveedor"],
            "supplier_url": row["url"],
        }, admin, "PATCH")
        call("/admin/prices", {
            "material_id": material["id"],
            "unit_price": f"{row['precio'] / row['por'] / TRM:.4f}",
            "currency": "USD",
            "effective_from": now,
            "note": f"{row['proveedor']}, consultado {DATA['consulta']}",
        }, admin)
    rates = {"labor_rate_per_day." + k: (f"{DAY_COP / TRM:.4f}", "USD per day") for k in ("FABRICATION", "ASSEMBLY", "PACKAGING")}
    rates |= {f"{k}_percent": (str(v), "percent") for k, v in (("margin", MARGIN), ("overhead", OVERHEAD), ("tax", TAX))}
    for key, (value, unit) in rates.items():
        call("/admin/pricing-parameters", {"key": key, "value": value, "unit": unit, "effective_from": now,
                                           "description": "Supuesto del informe de manufactura"}, admin)


def reports(admin, client):
    products = {x["code"]: x["id"] for x in items(call("/products", token=client))}
    destination = {"country_code": "CO", "city": "Bogotá", "postal_code": "111321", "address_line": "Carrera 30 # 45-03"}
    for code, label, configuration in CASES:
        created = call("/quotations", {"product_id": products[code], "configuration": configuration, "destination": destination}, client)
        number = created.get("quotation_id") or created.get("id")
        for _ in range(40):
            state = call(f"/quotations/{number}/status", token=client)["status"]
            if state not in ("PENDING", "CALCULATING", "PROCESSING"):
                break
            time.sleep(3)
        yield label, configuration, call(f"/admin/quotations/{number}/manufacturing-report", token=admin)


def cop(usd):
    return "$ " + f"{float(usd) * TRM:,.0f}".replace(",", ".")


def amount(value):
    return value["amount"] if isinstance(value, dict) else value


STAGES = {"FABRICATION": "Fabricación", "ASSEMBLY": "Ensamble", "PACKAGING": "Empaque", "TRANSPORTATION": "Transporte"}


def story(results):
    out = [*h1("Alcance del informe"),
           p(f"Matriz de costos de materia prima con proveedores, hoja de tiempos y precio de venta de una configuración "
             f"de cada producto. Precios consultados en internet el {DATA['consulta']}. Las cantidades y los tiempos salen "
             f"de las fórmulas de producción cargadas en la aplicación, que todavía son estimaciones de diseño."),
           *h2("Supuestos que el equipo de Industrial debe confirmar")]
    out += table([["Supuesto", "Valor"],
                  ["Jornada de operario", f"$ {DAY_COP:,.0f}".replace(",", ".") + f" por día: (salario mínimo 2026 + auxilio de transporte) x {BENEFITS} de prestaciones / {WORK_DAYS} días"],
                  ["Costos indirectos", f"{OVERHEAD} %"], ["Margen de venta", f"{MARGIN} %"], ["IVA", f"{TAX} %"],
                  ["Tasa de cambio", f"$ {TRM:,.2f} por dólar (TRM del {DATA['consulta']}); la aplicación cotiza en dólares"],
                  ["Transporte", "Tarifa de ejemplo de la aplicación; no hay cotización de una transportadora"]], [45, 125])

    for label, configuration, report in results:
        out += [*h1(label), p("Configuración: " + ", ".join(f"{k} {v}" for k, v in configuration.items()), SMALL), *h2("Materia prima")]
        rows = [["Material", "Cantidad", "Precio unitario", "Costo"]]
        for line in report["materials"]:
            supplier = line["supplier_name"] or "sin proveedor"
            name = line["material_name"].replace(" (PLACEHOLDER)", "").replace("Fasteners", "Tornillería")
            rows.append([f"{name} ({supplier})", f"{float(line['required_quantity']):g} {line['unit']}",
                         cop(line["unit_price"]), cop(line["subtotal"])])
        rows.append(["Total de materiales", "", "", cop(amount(report["materials_total"]))])
        out += table(rows, [80, 30, 32, 28])
        out += h2("Hoja de tiempos")
        out += table([["Operación", "Etapa", "Días", "Inicio y fin", "Ruta crítica"]] + [
            [s["operation"], STAGES.get(s["stage"], s["stage"]), f"{float(s['duration_days']):g}", f"{float(s['start_day']):g} a {float(s['end_day']):g}",
             "Sí" if s["on_critical_path"] else "No"] for s in report["time_sheet"]], [70, 36, 16, 26, 22])
        out.append(p(f"Plazo total: {float(report['total_days']):g} días hábiles."))
        out += h2("Precio de venta")
        names = {"Materials": "Materiales", "Manufacturing": "Fabricación", "Assembly": "Ensamble", "Packaging": "Empaque",
                 "Transport": "Transporte", "Overhead": "Costos indirectos", "Margin": "Margen", "Tax": "IVA"}
        rows = [["Concepto", "Valor"]] + [[names.get(x["label"], x["label"]), cop(x["amount"])] for x in report["price_breakdown"]]
        rows.append(["<b>Precio de venta</b>", f"<b>{cop(amount(report['total_price']))}</b>"])
        out += table(rows, [120, 50])

    out += [*h1("Proveedores"),
            p("«Comprobado» significa que la página abrió y mostraba ese precio el día de la consulta. «Por confirmar» "
              "es un precio tomado del buscador que no se pudo comprobar en la página.")]
    rows = [["Material", "Proveedor y producto", "Precio publicado", "Estado"]]
    for code, row in DATA["materiales"].items():
        rows.append([code, f"<b>{row['proveedor']}</b>. {row['producto']}<br/><link href=\"{row['url']}\" color=\"#2b2fd9\">Ver página</link>",
                     "$ " + f"{row['precio']:,}".replace(",", "."), "Comprobado" if row["verificado"] else "Por confirmar"])
    out += table(rows, [40, 78, 26, 26])
    out.append(p("Sin proveedor todavía (conservan el precio de ejemplo de la aplicación): madera para mesa y silla, "
                 "tornillería de madera, madera fina para caja, madera maciza, pivote de brazo, tela y varillas de sombrilla "
                 "por separado.", BODY))
    return out


if __name__ == "__main__":
    saved = HERE / "cotizaciones.json"
    if "--reusar" in sys.argv and saved.exists():  # rebuild the PDF without asking for new quotations
        results = json.loads(saved.read_text(encoding="utf-8"))
    else:
        admin_token, client_token = login("admin"), login("client")
        load_data(admin_token)
        results = list(reports(admin_token, client_token))
        saved.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    build("industrial/Nexora_Informe_de_Manufactura_y_Costos.pdf", "Manufactura y costos",
          "Proveedores, tiempos de proceso y precio de venta", story(results))
