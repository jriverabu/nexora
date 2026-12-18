"""Seller routes: a SELLER publishes products and their parameters (relative measures).

A product published by a seller is created INACTIVE and owned by the seller. It reaches customers only
after an admin reviews it and sets ``is_active`` (the same structure validation as any other product
applies). A seller can only see and change their own products, and only while they are inactive.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.clock import Clock, get_clock
from app.core.database import get_session
from app.core.exceptions import ConflictError, NotFoundError
from app.modules.admin import products
from app.modules.authentication.dependencies import require_seller
from app.modules.products.admin_schemas import (
    AdminParameterResponse,
    AdminProductDetail,
    AdminProductResponse,
    ParameterCreate,
    ProductCreate,
)
from app.modules.products.models import Product
from app.modules.users.models import User

router = APIRouter(prefix="/seller", tags=["seller"])

SessionDep = Annotated[Session, Depends(get_session)]
ClockDep = Annotated[Clock, Depends(get_clock)]
SellerDep = Annotated[User, Depends(require_seller)]


def _own_product(session: Session, seller: User, product_id: uuid.UUID) -> Product:
    row = session.get(Product, product_id)
    if row is None or row.owner_id != seller.id:
        raise NotFoundError("Product not found.")  # never reveals other sellers' products
    return row


@router.get("/products", response_model=list[AdminProductResponse], summary="Products published by me")
def list_my_products(seller: SellerDep, session: SessionDep) -> list[AdminProductResponse]:
    rows = session.scalars(
        select(Product).where(Product.owner_id == seller.id).order_by(Product.created_at, Product.id)
    )
    return [AdminProductResponse.from_model(row) for row in rows]


@router.post(
    "/products",
    status_code=201,
    response_model=AdminProductDetail,
    summary="Publish a product (created inactive, pending admin review)",
)
def publish_product(
    body: ProductCreate, seller: SellerDep, session: SessionDep, clock: ClockDep
) -> AdminProductDetail:
    reviewed = body.model_copy(update={"is_active": False, "product_type": "SELLABLE"})
    return products.create_product(session, seller, reviewed, clock(), owner_id=seller.id)


@router.get("/products/{product_id}", response_model=AdminProductDetail, summary="One of my products")
def get_my_product(product_id: uuid.UUID, seller: SellerDep, session: SessionDep) -> AdminProductDetail:
    _own_product(session, seller, product_id)
    return products.get_product(session, product_id)


@router.post(
    "/products/{product_id}/parameters",
    status_code=201,
    response_model=AdminParameterResponse,
    summary="Add a parameter (relative measure) to one of my inactive products",
)
def add_my_parameter(
    product_id: uuid.UUID, body: ParameterCreate, seller: SellerDep, session: SessionDep, clock: ClockDep
) -> AdminParameterResponse:
    row = _own_product(session, seller, product_id)
    if row.is_active:
        raise ConflictError("A published product can only be changed by an admin.", code="PRODUCT_PUBLISHED")
    return products.create_parameter(session, seller, product_id, body, clock())
