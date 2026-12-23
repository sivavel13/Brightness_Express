"""Standalone endpoint verification script for the Brightness Express FastAPI backend.

Usage:
    # Check a running FastAPI server (default: http://127.0.0.1:8000):
    python check_endpoints.py

    # Check through the Vite proxy:
    python check_endpoints.py --base-url http://localhost:5173

    # Run against FastAPI in-process without starting uvicorn:
    python check_endpoints.py --in-process
"""

import argparse
import sys
from typing import Callable, List, Optional, Tuple
import httpx


def run_checks(client: httpx.Client) -> int:
    """Execute endpoint checks sequentially and print a PASS/FAIL report."""
    passed = 0
    failed = 0

    def check(name: str, fn: Callable[[], str]) -> None:
        nonlocal passed, failed
        try:
            detail = fn()
            passed += 1
            print(f"[PASS] {name} -> {detail}")
        except Exception as exc:
            failed += 1
            print(f"[FAIL] {name} -> {exc}")

    def test_health() -> str:
        res = client.get("/api/health")
        assert res.status_code == 200, f"expected 200, got {res.status_code}"
        assert res.json() == {"status": "ok"}, f"unexpected body: {res.json()}"
        return "200 OK {'status': 'ok'}"

    slides_cache: List[dict] = []
    categories_cache: List[dict] = []
    products_cache: List[dict] = []
    created_customer_id: Optional[int] = None
    created_order_number: Optional[str] = None
    created_order_id: Optional[int] = None

    def test_slides() -> str:
        res = client.get("/api/slides")
        assert res.status_code == 200, f"expected 200, got {res.status_code}"
        data = res.json()
        assert len(data) == 2, f"expected 2 slides, got {len(data)}"
        slides_cache.extend(data)
        return f"200 OK ({len(data)} slides)"

    def test_categories() -> str:
        res = client.get("/api/categories")
        assert res.status_code == 200, f"expected 200, got {res.status_code}"
        data = res.json()
        assert len(data) == 5, f"expected 5 categories, got {len(data)}"
        categories_cache.extend(data)
        return f"200 OK ({len(data)} categories)"

    def test_products_all() -> str:
        res = client.get("/api/products")
        assert res.status_code == 200, f"expected 200, got {res.status_code}"
        data = res.json()
        assert len(data) == 14, f"expected 14 products, got {len(data)}"
        products_cache.extend(data)
        return f"200 OK ({len(data)} products)"

    def test_products_filters() -> str:
        checks: List[Tuple[str, int]] = [
            ("/api/products?featured=true", 12),
            ("/api/products?featured=false", 2),
            ("/api/products?offer=true", 8),
            ("/api/products?offer=false", 6),
            ("/api/products?category=beauty", 6),
            ("/api/products?category=Beauty%20%26%20Personal%20Care", 6),
            ("/api/products?category=home-kitchen", 3),
            ("/api/products?category=health-care", 2),
            ("/api/products?category=food", 2),
            ("/api/products?category=baby-kids", 1),
        ]
        for url, expected in checks:
            res = client.get(url)
            assert res.status_code == 200, f"{url} -> {res.status_code}"
            count = len(res.json())
            assert count == expected, f"{url} -> expected {expected}, got {count}"
        return f"200 OK ({len(checks)} filter combinations verified)"

    def test_product_detail() -> str:
        res_slug = client.get("/api/products/elastoplast-water-resistant-plasters")
        assert res_slug.status_code == 200, f"slug lookup -> {res_slug.status_code}"
        assert res_slug.json()["productCode"] == "PROD-003"

        res_code = client.get("/api/products/PROD-001")
        assert res_code.status_code == 200, f"code lookup -> {res_code.status_code}"
        assert res_code.json()["brand"] == "Duck"

        res_missing = client.get("/api/products/non-existent-item")
        assert res_missing.status_code == 404, f"missing -> {res_missing.status_code}"
        return "200 OK (slug & PROD-001) + 404 on unknown ID"

    def test_static_images() -> str:
        urls = [s["image"] for s in slides_cache] + [c["image"] for c in categories_cache] + [p["image"] for p in products_cache]
        assert urls, "no image URLs collected from catalogue"
        for url in urls:
            res = client.head(url)
            assert res.status_code == 200, f"image {url} -> {res.status_code}"
        return f"200 OK ({len(urls)}/{len(urls)} images reachable)"

    def test_newsletter() -> str:
        valid = client.post("/api/newsletter/subscribe", json={"email": "api-check@example.com"})
        assert valid.status_code == 200, f"valid -> {valid.status_code}"
        assert valid.json()["ok"] is True

        invalid = client.post("/api/newsletter/subscribe", json={"email": "bad-email"})
        assert invalid.status_code == 422, f"invalid -> {invalid.status_code}"

        fail = client.post("/api/newsletter/subscribe", json={"email": "check@fail.test"})
        assert fail.status_code == 400, f"@fail.test -> {fail.status_code}"
        return "200 OK (subscribe) + 422 (invalid) + 400 (@fail.test)"

    def test_customers() -> str:
        nonlocal created_customer_id
        create_res = client.post(
            "/api/customers",
            json={
                "full_name": "API Test Customer",
                "mobile": "9876543210",
                "email": "api-customer@example.com",
                "address": "10 Test Street, Chennai",
                "pincode": "600001",
            },
        )
        assert create_res.status_code == 201, f"create -> {create_res.status_code}: {create_res.text}"
        created = create_res.json()
        created_customer_id = created["id"]

        list_res = client.get("/api/customers")
        assert list_res.status_code == 200, f"list -> {list_res.status_code}"
        assert any(c["id"] == created_customer_id for c in list_res.json())

        get_res = client.get(f"/api/customers/{created_customer_id}")
        assert get_res.status_code == 200, f"get -> {get_res.status_code}"
        assert get_res.json()["email"] == "api-customer@example.com"

        missing_res = client.get("/api/customers/99999999")
        assert missing_res.status_code == 404, f"missing -> {missing_res.status_code}"

        bad_res = client.post(
            "/api/customers",
            json={
                "full_name": "Bad Mobile",
                "mobile": "12",
                "email": "bad@example.com",
                "address": "10 Test Street",
                "pincode": "600001",
            },
        )
        assert bad_res.status_code == 422, f"invalid -> {bad_res.status_code}"
        return f"201 Created (id={created_customer_id}) + GET list/detail + 404 + 422"

    def test_orders() -> str:
        nonlocal created_order_number, created_order_id
        assert created_customer_id is not None, "customer must exist before order check"

        create_res = client.post(
            "/api/orders",
            json={
                "customer_id": created_customer_id,
                "items": [
                    {"product_id": "PROD-001", "quantity": 1},
                    {"product_id": "pampers-fresh-clean-wipes", "quantity": 1},
                ],
                "payment_method": "cash_on_delivery",
            },
        )
        assert create_res.status_code == 201, f"create -> {create_res.status_code}: {create_res.text}"
        order = create_res.json()
        created_order_number = order["order_number"]
        created_order_id = order["id"]
        assert order["subtotal"] == 548.0, f"unexpected subtotal: {order['subtotal']}"
        assert order["delivery_charge"] == 49.0, f"unexpected delivery: {order['delivery_charge']}"
        assert order["total_amount"] == 597.0, f"unexpected total: {order['total_amount']}"
        assert order["payment"]["payment_status"] == "pending"

        list_res = client.get(f"/api/orders?customer_id={created_customer_id}")
        assert list_res.status_code == 200, f"list -> {list_res.status_code}"
        assert any(o["order_number"] == created_order_number for o in list_res.json())

        by_num = client.get(f"/api/orders/{created_order_number}")
        assert by_num.status_code == 200, f"get by order_number -> {by_num.status_code}"
        assert by_num.json()["id"] == created_order_id

        by_id = client.get(f"/api/orders/{created_order_id}")
        assert by_id.status_code == 200, f"get by id -> {by_id.status_code}"

        missing = client.get("/api/orders/BE-00000000-NONE")
        assert missing.status_code == 404, f"missing -> {missing.status_code}"

        bad_prod = client.post(
            "/api/orders",
            json={
                "customer_id": created_customer_id,
                "items": [{"product_id": "no-such-product", "quantity": 1}],
            },
        )
        assert bad_prod.status_code == 400, f"invalid product -> {bad_prod.status_code}"

        bad_qty = client.post(
            "/api/orders",
            json={
                "customer_id": created_customer_id,
                "items": [{"product_id": "PROD-001", "quantity": 0}],
            },
        )
        assert bad_qty.status_code == 422, f"invalid qty -> {bad_qty.status_code}"

        return f"201 Created ({created_order_number}, total={order['total_amount']}) + GET + 404 + 400 + 422"

    check("GET /api/health", test_health)
    check("GET /api/slides", test_slides)
    check("GET /api/categories", test_categories)
    check("GET /api/products", test_products_all)
    check("GET /api/products (filters)", test_products_filters)
    check("GET /api/products/{id}", test_product_detail)
    check("HEAD /static/images/...", test_static_images)
    check("POST /api/newsletter/subscribe", test_newsletter)
    check("POST/GET /api/customers", test_customers)
    check("POST/GET /api/orders", test_orders)

    print(f"\nSummary: {passed} passed, {failed} failed")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Brightness Express FastAPI endpoints.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
        help="Base URL of running server (default: http://127.0.0.1:8000)",
    )
    parser.add_argument(
        "--in-process",
        action="store_true",
        help="Run checks against FastAPI TestClient in-process instead of over HTTP.",
    )
    args = parser.parse_args()

    if args.in_process:
        from fastapi.testclient import TestClient
        from app.main import app

        print("Running endpoint checks in-process via FastAPI TestClient...\n")
        with TestClient(app) as client:
            return run_checks(client)

    print(f"Checking live server at {args.base_url} ...\n")
    try:
        with httpx.Client(base_url=args.base_url, timeout=10.0) as client:
            return run_checks(client)
    except httpx.ConnectError as exc:
        print(f"[ERROR] Could not connect to {args.base_url}: {exc}")
        print("Start FastAPI first or pass --in-process to test without a running server.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
