"""Manufacturing report of a quotation (material cost matrix with suppliers, time sheet, final price) and the
supplier contact of a material."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.workers.quotation_worker import QuotationWorker
from tests.quotations.conftest import new_quotation

from .conftest import ADMIN, FakeClock

SUPPLIER = {
    "supplier_name": "Maderas del Norte",
    "supplier_phone": "+57 601 555 0100",
    "supplier_address": "Cra 10 # 20-30, Bogota",
    "supplier_url": "https://proveedor.example/maderas/roble",
}


def _materials(client: TestClient, headers: dict[str, str]) -> list[dict[str, Any]]:
    return client.get(f"{ADMIN}/materials", params={"page_size": 100}, headers=headers).json()["items"]


def test_a_material_keeps_its_supplier_contact(client: TestClient, admin_headers: dict[str, str]) -> None:
    material = _materials(client, admin_headers)[0]
    assert material["supplier_name"] is None and material["supplier_url"] is None

    response = client.patch(f"{ADMIN}/materials/{material['id']}", json=SUPPLIER, headers=admin_headers)

    assert response.status_code == 200
    assert {key: response.json()[key] for key in SUPPLIER} == SUPPLIER
    cleared = client.patch(
        f"{ADMIN}/materials/{material['id']}", json={"supplier_url": None}, headers=admin_headers
    )
    assert cleared.json()["supplier_url"] is None and cleared.json()["supplier_name"] == "Maderas del Norte"


def test_the_supplier_link_and_phone_are_validated(client: TestClient, admin_headers: dict[str, str]) -> None:
    material = _materials(client, admin_headers)[0]
    for body in ({"supplier_url": "javascript:alert(1)"}, {"supplier_phone": "abc"}):
        response = client.patch(f"{ADMIN}/materials/{material['id']}", json=body, headers=admin_headers)
        assert response.status_code == 422, body


def test_the_report_has_the_cost_matrix_the_time_sheet_and_the_final_price(
    client: TestClient,
    admin_headers: dict[str, str],
    session: Session,
    cad_settings: Settings,
    clock: FakeClock,
    worker: QuotationWorker,
    customer: Any,
) -> None:
    quotation = new_quotation(session, cad_settings, clock, customer)
    assert worker.run_once() is True
    session.rollback()
    first = client.get(
        f"{ADMIN}/quotations/{quotation.id}/manufacturing-report", headers=admin_headers
    ).json()
    assert first["materials"], "the quotation uses materials"
    used = first["materials"][0]["material_code"]
    material = next(m for m in _materials(client, admin_headers) if m["code"] == used)
    client.patch(f"{ADMIN}/materials/{material['id']}", json=SUPPLIER, headers=admin_headers)

    report = client.get(
        f"{ADMIN}/quotations/{quotation.id}/manufacturing-report", headers=admin_headers
    ).json()

    line = next(row for row in report["materials"] if row["material_code"] == used)
    assert (
        line["supplier_url"] == SUPPLIER["supplier_url"]
        and line["supplier_phone"] == SUPPLIER["supplier_phone"]
    )
    assert Decimal(report["materials_total"]) == sum(Decimal(row["subtotal"]) for row in report["materials"])
    assert report["time_sheet"] and all(row["operation"] and row["stage"] for row in report["time_sheet"])
    assert any(row["on_critical_path"] for row in report["time_sheet"])
    assert report["price_breakdown"] and report["total_price"]["currency"] == report["currency"]
    assert Decimal(report["total_price"]["amount"]) == sum(
        Decimal(row["amount"]) for row in report["price_breakdown"]
    )


def test_the_report_of_an_unknown_quotation_is_404(client: TestClient, admin_headers: dict[str, str]) -> None:
    url = f"{ADMIN}/quotations/00000000-0000-0000-0000-000000000000/manufacturing-report"
    assert client.get(url, headers=admin_headers).status_code == 404
    assert client.get(url).status_code in (401, 403)
