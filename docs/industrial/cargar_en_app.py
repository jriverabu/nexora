"""Loads suppliers and prices into a running Nexora (local installation only).

Usage:  python docs/industrial/cargar_en_app.py <creds.json> [api_url]
creds.json holds {"admin": {"email", "password"}}. It changes materials, prices and pricing parameters.
"""

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "proveedores.json").read_text(encoding="utf-8"))
TRM = DATA["trm_cop_por_usd"]
CREDS = json.loads(Path(sys.argv[1]).read_text())
API = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8200/api/v1"

A = json.loads((HERE / "supuestos.json").read_text(encoding="utf-8"))
DAY_COP = (A["salario_minimo"] + A["auxilio_transporte"]) * A["factor_prestacional"] / A["horas_mes"] * 8
MARGIN, OVERHEAD, TAX = (round(A[k] * 100, 2) for k in ("margen", "indirectos", "iva"))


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
        material = materials.get(code)
        if material is None:
            continue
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


if __name__ == "__main__":
    load_data(login("admin"))
    print("cargado")
