"""SELLER role: registration, publishing a product (inactive, owned) and its parameters."""

from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.users.models import User
from tests.cad.conftest import user_headers

from .conftest import BASE

PRODUCT = {
    "code": "SELLER_TABLE",
    "name": "Mesa del vendedor",
    "category": "MUEBLE_INTERIOR",
    "inventor_template_id": "interior-table",
    "inventor_template_version": "1",
}
PARAMETER = {
    "name": "largo",
    "display_name": "Largo (cm)",
    "data_type": "NUMBER",
    "default_value": "120",
    "min_value": "80",
    "max_value": "200",
    "unit": "cm",
}


def _seller(session: Session, name: str = "Seller") -> User:
    from tests.quotations.conftest import make_user

    user = make_user(session, name)
    user.role = "SELLER"
    session.commit()
    return user


def test_register_as_seller_and_never_as_admin(client: TestClient) -> None:
    body = {"name": "Vendedora", "email": "vendedora@example.com", "password": "A-long-password-2026"}
    created = client.post(f"{BASE}/auth/register", json={**body, "account_type": "SELLER"})
    assert created.status_code == 201 and created.json()["role"] == "SELLER"
    default = client.post(f"{BASE}/auth/register", json={**body, "email": "cliente@example.com"})
    assert default.json()["role"] == "CUSTOMER"
    admin = client.post(
        f"{BASE}/auth/register", json={**body, "email": "otro@example.com", "account_type": "ADMIN"}
    )
    assert admin.status_code == 422


def test_a_seller_publishes_an_inactive_product_that_they_own(
    client: TestClient, session: Session, cad_settings: Any
) -> None:
    seller = _seller(session)
    headers = user_headers(cad_settings, seller)

    created = client.post(f"{BASE}/seller/products", json={**PRODUCT, "is_active": True}, headers=headers)

    assert created.status_code == 201, created.text
    body = created.json()
    assert body["is_active"] is False and body["owner_id"] == str(seller.id)
    added = client.post(f"{BASE}/seller/products/{body['id']}/parameters", json=PARAMETER, headers=headers)
    assert added.status_code == 201 and added.json()["name"] == "largo"
    mine = client.get(f"{BASE}/seller/products", headers=headers).json()
    assert [p["code"] for p in mine] == ["SELLER_TABLE"]
    detail = client.get(f"{BASE}/seller/products/{body['id']}", headers=headers).json()
    assert [p["name"] for p in detail["parameters"]] == ["largo"]
    public = client.get(f"{BASE}/products").json()
    assert "SELLER_TABLE" not in [p["code"] for p in public]


def test_a_seller_cannot_see_or_change_another_sellers_product(
    client: TestClient, session: Session, cad_settings: Any
) -> None:
    first = user_headers(cad_settings, _seller(session, "First"))
    second = user_headers(cad_settings, _seller(session, "Second"))
    product_id = client.post(f"{BASE}/seller/products", json=PRODUCT, headers=first).json()["id"]

    assert client.get(f"{BASE}/seller/products/{product_id}", headers=second).status_code == 404
    assert (
        client.post(
            f"{BASE}/seller/products/{product_id}/parameters", json=PARAMETER, headers=second
        ).status_code
        == 404
    )
    assert client.get(f"{BASE}/seller/products", headers=second).json() == []


def test_customers_and_anonymous_users_cannot_publish(
    client: TestClient, customer_headers: dict[str, str]
) -> None:
    assert client.post(f"{BASE}/seller/products", json=PRODUCT, headers=customer_headers).status_code == 403
    assert client.post(f"{BASE}/seller/products", json=PRODUCT).status_code == 401
