"""Business data for a real installation: admin, materials with suppliers, prices, processes and rates.

The values come from the manufacturing and cost report (``datos_negocio.json``). Run after ``scripts.seed``:

    python -m scripts.seed_business

It creates what is missing and never overwrites prices, rates, stock or suppliers that an admin edited. The
processes follow the file, like the catalog does.
"""

import json
import logging
import sys
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import load_settings_or_exit
from app.core.database import get_session_factory
from app.modules.materials.models import Material, TransportRate
from scripts import seed

DATA = json.loads((Path(__file__).with_name("datos_negocio.json")).read_text(encoding="utf-8"))
NOTE = "Informe de manufactura y costos"
PRODUCTION_DAYS_TRANSPORT = Decimal("3")
LEAD_TIME_DAYS = Decimal("3")
# An assumed opening inventory, to be replaced by a count: an order cannot be confirmed without stock.
INITIAL_STOCK = Decimal("500")


def _configure() -> None:
    """Points the seed functions at the business data."""
    seed.SEED_CURRENCY = DATA["moneda"]
    seed.MATERIALS[:] = [
        seed.MaterialSpec(m["code"], m["name"], m["unit"], INITIAL_STOCK, LEAD_TIME_DAYS, Decimal(str(m["unit_price"])))
        for m in DATA["materiales"]
    ]
    rate = Decimal(str(DATA["tarifa_dia"]))
    seed.PRICING_PARAMETERS[:] = [
        (f"labor_rate_per_day.{kind}", rate, f"{DATA['moneda']} per day", NOTE)
        for kind in ("FABRICATION", "ASSEMBLY", "PACKAGING")
    ] + [
        (key, Decimal(str(DATA[source])), "percent", NOTE)
        for key, source in (("overhead_percent", "indirectos_pct"), ("margin_percent", "margen_pct"), ("tax_percent", "iva_pct"))
    ]
    seed.OPERATIONS.clear()
    seed.DEPENDENCIES.clear()
    for code, steps in DATA["productos"].items():
        operations = [
            seed.OperationSpec(
                code, step["name"], step["type"], Decimal(str(step["days"])),
                materials=tuple((material, formula) for material, formula in step["materials"]),
                sequence_hint=10 * number,
            )
            for number, step in enumerate(steps, 1)
        ]
        transport = seed.OperationSpec(
            code, "Transporte", "TRANSPORTATION", None, duration_source="TRANSPORT_RATE", sequence_hint=100
        )
        names = [o.name for o in operations] + [transport.name]
        seed._procedure(code, [*operations, transport], list(zip(names, names[1:])))


def run(session: Session) -> None:
    settings = load_settings_or_exit()
    if settings.DEFAULT_CURRENCY != DATA["moneda"]:
        raise seed.SeedError(f"DEFAULT_CURRENCY must be {DATA['moneda']}")
    _configure()
    seed._seed_admin(session, settings)
    author = seed._author(session)
    new = not session.scalar(select(TransportRate.id).where(TransportRate.country_code == "CO"))
    existing = set(session.scalars(select(Material.code)))
    seed._seed_materials(session, author)
    for spec in DATA["materiales"]:
        if spec["code"] not in existing:
            material = session.scalar(select(Material).where(Material.code == spec["code"]))
            material.description = spec["description"]
            material.supplier_name = spec["supplier_name"]
            material.supplier_url = spec["supplier_url"]
    seed._seed_rates_and_parameters(session, author)
    session.flush()
    if new:
        # Transport is not part of the quoted price; only its duration is.
        rate = session.scalar(select(TransportRate).where(TransportRate.country_code == "CO"))
        rate.price, rate.currency, rate.duration_days = Decimal(0), DATA["moneda"], PRODUCTION_DAYS_TRANSPORT
    seed._seed_operations(session)
    session.commit()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        with get_session_factory()() as session:
            run(session)
    except seed.SeedError as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        return 1
    print("Business data ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
