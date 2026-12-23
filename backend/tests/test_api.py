"""Integration tests for catalogue, static assets, and newsletter endpoints."""

import os
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.database import dispose_engines, sa_session
from app.db_models import Order
from app.main import app


class StorefrontApiTests(unittest.TestCase):
    """Verify FastAPI endpoints and SQLite seeding using an isolated temp DB."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._prev_db = os.environ.get("STOREFRONT_DB_PATH")
        os.environ["STOREFRONT_DB_PATH"] = str(Path(self._tmp.name) / "test.db")
        self._ctx = TestClient(app)
        self.client = self._ctx.__enter__()

    def tearDown(self) -> None:
        self._ctx.__exit__(None, None, None)
        dispose_engines()
        if self._prev_db is None:
            os.environ.pop("STOREFRONT_DB_PATH", None)
        else:
            os.environ["STOREFRONT_DB_PATH"] = self._prev_db
        self._tmp.cleanup()

    def test_health(self) -> None:
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"status": "ok"})

    def test_catalogue_endpoints_and_static_images(self) -> None:
        slides = self.client.get("/api/slides")
        self.assertEqual(slides.status_code, 200)
        slides_data = slides.json()
        self.assertEqual(len(slides_data), 2)
        self.assertTrue(all(s["fullBanner"] for s in slides_data))

        categories = self.client.get("/api/categories")
        self.assertEqual(categories.status_code, 200)
        self.assertEqual(len(categories.json()), 5)

        products = self.client.get("/api/products")
        self.assertEqual(products.status_code, 200)
        products_data = products.json()
        self.assertEqual(len(products_data), 14)

        for product in products_data:
            img_res = self.client.get(product["image"])
            self.assertEqual(img_res.status_code, 200, f"Missing image {product['image']}")

        for slide in slides_data:
            img_res = self.client.get(slide["image"])
            self.assertEqual(img_res.status_code, 200, f"Missing slide {slide['image']}")

    def test_product_filters_and_detail(self) -> None:
        featured = self.client.get("/api/products?featured=true")
        self.assertEqual(featured.status_code, 200)
        self.assertEqual(len(featured.json()), 12)

        non_featured = self.client.get("/api/products?featured=false")
        self.assertEqual(non_featured.status_code, 200)
        self.assertEqual(len(non_featured.json()), 2)

        offers = self.client.get("/api/products?offer=true")
        self.assertEqual(offers.status_code, 200)
        self.assertEqual(len(offers.json()), 8)

        non_offers = self.client.get("/api/products?offer=false")
        self.assertEqual(non_offers.status_code, 200)
        self.assertEqual(len(non_offers.json()), 6)

        expected_category_counts = {
            "home-kitchen": 3,
            "baby-kids": 1,
            "health-care": 2,
            "beauty": 6,
            "food": 2,
        }
        for cat_id, expected_count in expected_category_counts.items():
            cat_res = self.client.get(f"/api/products?category={cat_id}")
            self.assertEqual(cat_res.status_code, 200)
            self.assertEqual(len(cat_res.json()), expected_count)

        detail = self.client.get("/api/products/elastoplast-water-resistant-plasters")
        self.assertEqual(detail.status_code, 200)
        body = detail.json()
        self.assertEqual(body["productCode"], "PROD-003")
        self.assertEqual(body["name"], "Elastoplast Water Resistant Plasters – 40 Pack")
        self.assertEqual(body["brand"], "Elastoplast")
        self.assertIsNone(body["actualPrice"])
        self.assertIsNone(body["sellingPrice"])
        self.assertGreater(len(body["features"]), 0)
        self.assertGreater(len(body["specifications"]), 0)

        by_code = self.client.get("/api/products/PROD-001")
        self.assertEqual(by_code.status_code, 200)
        self.assertEqual(by_code.json()["brand"], "Duck")
        self.assertEqual(
            by_code.json()["name"],
            "Duck Fresh Discs Toilet Cleaner – Marine Wave Starter Pack",
        )

        nurofen = self.client.get("/api/products/PROD-014")
        self.assertEqual(nurofen.status_code, 200)
        self.assertEqual(
            nurofen.json()["name"],
            "Nurofen Express 256mg Ibuprofen Sodium Caplets – 12 Pack",
        )
        self.assertEqual(nurofen.json()["categoryId"], "health-care")

        missing = self.client.get("/api/products/does-not-exist")
        self.assertEqual(missing.status_code, 404)

    def test_newsletter_subscribe(self) -> None:
        first = self.client.post("/api/newsletter/subscribe", json={"email": "Shopper@Example.com"})
        self.assertEqual(first.status_code, 200)
        self.assertFalse(first.json()["alreadySubscribed"])
        self.assertEqual(first.json()["email"], "shopper@example.com")

        dup = self.client.post("/api/newsletter/subscribe", json={"email": "shopper@example.com"})
        self.assertEqual(dup.status_code, 200)
        self.assertTrue(dup.json()["alreadySubscribed"])

        bad = self.client.post("/api/newsletter/subscribe", json={"email": "not-an-email"})
        self.assertEqual(bad.status_code, 422)

        fail_test = self.client.post("/api/newsletter/subscribe", json={"email": "user@fail.test"})
        self.assertEqual(fail_test.status_code, 400)

    def test_sqlite_foreign_keys_enforced(self) -> None:
        with sa_session() as db:
            fk_state = db.execute(text("PRAGMA foreign_keys")).scalar()
            self.assertEqual(fk_state, 1)

        with self.assertRaises(IntegrityError):
            with sa_session() as db:
                db.add(
                    Order(
                        order_number="BE-TEST-FK-FAIL",
                        customer_id=999999,
                        subtotal=100,
                        delivery_charge=49,
                        total_amount=149,
                        order_status="pending",
                    )
                )
                db.flush()

    def test_customer_crud_and_validation(self) -> None:
        res = self.client.post(
            "/api/customers",
            json={
                "full_name": "  Arun Kumar  ",
                "mobile": "+91 9876543210",
                "email": "Arun@Example.com",
                "address": "12 Gandhi Road, Chennai",
                "pincode": "600001",
            },
        )
        self.assertEqual(res.status_code, 201)
        customer = res.json()
        self.assertEqual(customer["full_name"], "Arun Kumar")
        self.assertEqual(customer["email"], "arun@example.com")

        fetched = self.client.get(f"/api/customers/{customer['id']}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["mobile"], "+91 9876543210")

        listed = self.client.get("/api/customers")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()), 1)

        bad_mobile = self.client.post(
            "/api/customers",
            json={
                "full_name": "Test User",
                "mobile": "123",
                "email": "test@example.com",
                "address": "123 Main Street",
                "pincode": "600001",
            },
        )
        self.assertEqual(bad_mobile.status_code, 422)

    def test_order_creation_trusted_totals_and_rollback(self) -> None:
        # 1. Create order with existing customer below free-delivery threshold (₹999)
        cust_res = self.client.post(
            "/api/customers",
            json={
                "full_name": "Priya S",
                "mobile": "9876501234",
                "email": "priya@example.com",
                "address": "45 Anna Nagar, Chennai",
                "pincode": "600040",
            },
        )
        self.assertEqual(cust_res.status_code, 201)
        cust_id = cust_res.json()["id"]

        # PROD-001 (Duck) is 349, PROD-002 (Pampers) is 199 -> 349 + 199 = 548 + 49 delivery = 597
        order_res = self.client.post(
            "/api/orders",
            json={
                "customer_id": cust_id,
                "items": [
                    {"product_id": "PROD-001", "quantity": 1},
                    {"product_id": "pampers-fresh-clean-wipes", "quantity": 1},
                ],
                "payment_method": "cash_on_delivery",
            },
        )
        self.assertEqual(order_res.status_code, 201)
        order = order_res.json()
        self.assertTrue(order["order_number"].startswith("BE-"))
        self.assertEqual(order["subtotal"], 548.0)
        self.assertEqual(order["delivery_charge"], 49.0)
        self.assertEqual(order["total_amount"], 597.0)
        self.assertEqual(order["order_status"], "pending")
        self.assertEqual(len(order["items"]), 2)
        self.assertEqual(order["payment"]["payment_status"], "pending")
        self.assertEqual(order["payment"]["amount"], 597.0)
        self.assertIsNone(order["payment"]["transaction_reference"])

        # Lookup by order_number and by integer ID
        by_num = self.client.get(f"/api/orders/{order['order_number']}")
        self.assertEqual(by_num.status_code, 200)
        self.assertEqual(by_num.json()["id"], order["id"])

        # 2. Inline customer order above ₹999 gets free delivery (0.0) & merges duplicate lines
        free_res = self.client.post(
            "/api/orders",
            json={
                "customer": {
                    "full_name": "Karthik R",
                    "mobile": "9123456789",
                    "email": "karthik@example.com",
                    "address": "78 MG Road, Bengaluru",
                    "pincode": "560001",
                },
                "items": [
                    {"product_id": "PROD-001", "quantity": 2},
                    {"product_id": "duck-fresh-discs-marine-wave", "quantity": 1},
                ],
            },
        )
        self.assertEqual(free_res.status_code, 201)
        free_order = free_res.json()
        self.assertEqual(free_order["subtotal"], 1047.0)
        self.assertEqual(free_order["delivery_charge"], 0.0)
        self.assertEqual(free_order["total_amount"], 1047.0)
        self.assertEqual(len(free_order["items"]), 1)
        self.assertEqual(free_order["items"][0]["quantity"], 3)
        self.assertNotEqual(free_order["order_number"], order["order_number"])

        # 3. Invalid product ID rolls back inline customer creation cleanly
        before_customers = len(self.client.get("/api/customers").json())
        before_orders = len(self.client.get("/api/orders").json())
        bad_order = self.client.post(
            "/api/orders",
            json={
                "customer": {
                    "full_name": "Should Rollback",
                    "mobile": "9998887776",
                    "email": "rollback@example.com",
                    "address": "99 Test Lane, Mumbai",
                    "pincode": "400001",
                },
                "items": [{"product_id": "nonexistent-sku", "quantity": 1}],
            },
        )
        self.assertEqual(bad_order.status_code, 400)
        self.assertEqual(len(self.client.get("/api/customers").json()), before_customers)
        self.assertEqual(len(self.client.get("/api/orders").json()), before_orders)

        # 4. Invalid quantity rejected by Pydantic
        bad_qty = self.client.post(
            "/api/orders",
            json={
                "customer_id": cust_id,
                "items": [{"product_id": "PROD-001", "quantity": 0}],
            },
        )
        self.assertEqual(bad_qty.status_code, 422)


if __name__ == "__main__":
    unittest.main()
