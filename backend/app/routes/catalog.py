"""Catalogue API routes: slides, categories, and products."""

import json
import sqlite3
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from ..database import db_session
from ..models import CategoryOut, ProductOut, SlideOut

router = APIRouter(prefix="/api", tags=["catalogue"])


def _row_to_product(row: sqlite3.Row) -> ProductOut:
    """Map a SQLite products row into a camelCase ProductOut schema."""
    return ProductOut(
        id=row["id"],
        productCode=row["product_code"],
        name=row["name"],
        brand=row["brand"],
        categoryId=row["category_id"],
        categoryPath=row["category_path"],
        productType=row["product_type"],
        packSize=row["pack_size"],
        variant=row["variant"],
        fragrance=row["fragrance"],
        flavour=row["flavour"],
        colour=row["colour"],
        shade=row["shade"],
        image=row["image"],
        actualPrice=row["actual_price"],
        sellingPrice=row["selling_price"],
        price=row["price"],
        originalPrice=row["original_price"],
        rating=row["rating"],
        offerActive=bool(row["offer_active"]),
        featured=bool(row["featured"]),
        description=row["description"],
        features=json.loads(row["features_json"]),
        fullDescription=json.loads(row["full_description_json"]),
        specifications=json.loads(row["specifications_json"]),
        keywords=row["keywords"],
    )


@router.get("/slides", response_model=List[SlideOut])
def get_slides() -> List[SlideOut]:
    """Return all promotional hero slides ordered for display."""
    with db_session() as conn:
        rows = conn.execute(
            "SELECT id, title, text, cta, to_path, image, full_banner, alt FROM slides ORDER BY sort_order, id"
        ).fetchall()
    return [
        SlideOut(
            id=row["id"],
            title=row["title"],
            text=row["text"],
            cta=row["cta"],
            to=row["to_path"],
            image=row["image"],
            fullBanner=bool(row["full_banner"]),
            alt=row["alt"],
        )
        for row in rows
    ]


@router.get("/categories", response_model=List[CategoryOut])
def get_categories() -> List[CategoryOut]:
    """Return all storefront categories ordered for display."""
    with db_session() as conn:
        rows = conn.execute(
            "SELECT id, name, image FROM categories ORDER BY sort_order, id"
        ).fetchall()
    return [CategoryOut(id=row["id"], name=row["name"], image=row["image"]) for row in rows]


@router.get("/products", response_model=List[ProductOut])
def get_products(
    category: Optional[str] = Query(default=None),
    featured: Optional[bool] = Query(default=None),
    offer: Optional[bool] = Query(default=None),
) -> List[ProductOut]:
    """Return storefront products with optional category, featured, and offer filters."""
    clauses = []
    params: list = []
    if category and category.strip():
        cat = category.strip()
        clauses.append(
            "(LOWER(p.category_id) = LOWER(?) OR EXISTS ("
            "SELECT 1 FROM categories c WHERE c.id = p.category_id AND LOWER(c.name) = LOWER(?)"
            "))"
        )
        params.extend([cat, cat])
    if featured is not None:
        clauses.append("p.featured = ?")
        params.append(1 if featured else 0)
    if offer is True:
        clauses.append("p.offer_active = 1 AND p.original_price IS NOT NULL AND p.original_price > p.price")
    elif offer is False:
        clauses.append("(p.offer_active = 0 OR p.original_price IS NULL OR p.original_price <= p.price)")

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with db_session() as conn:
        rows = conn.execute(
            f"SELECT p.* FROM products p {where} ORDER BY p.sort_order, p.name",
            params,
        ).fetchall()
    return [_row_to_product(row) for row in rows]


@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: str) -> ProductOut:
    """Return a single product by slug ID or Product ID (e.g. PROD-001), or 404 if not found."""
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE id = ? OR UPPER(product_code) = UPPER(?)",
            (product_id, product_id),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return _row_to_product(row)
