# Brightness Express — Backend Documentation

Complete technical documentation for the Python + FastAPI + SQLite backend in `d:\Brightness Express\backend`.

---

## 1. FastAPI Project Architecture

- **Runtime & Stack:** Python `3.9.13`, FastAPI (`0.128.8`), Uvicorn (`0.39.0`), Pydantic (`2.13.5`), `email-validator` (`2.3.0`), `httpx` (`0.28.1`), SQLite (`sqlite3` standard library).
- **Application Entrypoint (`app/main.py`):**
  - Instantiates `app = FastAPI(title="Brightness Express Storefront API", version="1.0.0", lifespan=lifespan)`.
  - **Lifespan (`lifespan(_app)`):** On startup, invokes `init_db()` (creates tables and applies additive column migrations) and `seed_if_empty()` (syncs slides, categories, and products from `seed.py` + `All_Products_Ecommerce_Price_List.xlsx` into SQLite).
  - **CORS (`CORSMiddleware`):** Allows frontend requests from `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:4173`, and `http://127.0.0.1:4173`.
  - **Static Mounting:** Mounts `backend/static/` at `/static` via `StaticFiles` when `STATIC_DIR.exists()`.
  - **Routers:** Includes `catalog_router` (`app/routes/catalog.py`) and `newsletter_router` (`app/routes/newsletter.py`), plus `GET /api/health`.

```text
Client / Vite Proxy (:5173)
        │
        ▼
FastAPI App (app/main.py, :8000)
  ├── CORSMiddleware
  ├── /static ───────────────► backend/static/ (banners & product images)
  ├── /api/health ───────────► health_check()
  ├── catalog_router ────────► app/routes/catalog.py ──► app/database.py ──► storefront.db
  └── newsletter_router ─────► app/routes/newsletter.py ─► app/database.py ──► storefront.db
                                         ▲
Startup lifespan() ──► seed.py + excel_loader.py (All_Products_Ecommerce_Price_List.xlsx)
```

---

## 2. Folder and File Responsibilities

```text
backend/
├── .venv/                         # Isolated Python 3.9 virtual environment
├── .gitignore                     # Ignores .venv/, __pycache__/, *.pyc, *.db, .pytest_cache/
├── requirements.txt               # Python package dependencies
├── storefront.db                  # SQLite database file (initialized & synced on startup)
├── check_endpoints.py             # Standalone httpx live & --in-process endpoint verification tool
├── api_tests.http                 # IDE REST Client HTTP request collection
├── app/
│   ├── __init__.py                # Backend package marker
│   ├── main.py                    # FastAPI instance, lifespan startup, CORS, /static mount, /api/health
│   ├── database.py                # DB path lookup, SQLite connection, db_session context, init_db migrations
│   ├── models.py                  # Pydantic v2 schemas and email validation rules
│   ├── excel_loader.py            # Stdlib .xlsx XML parser for All_Products_Ecommerce_Price_List.xlsx
│   ├── seed.py                    # Initial slides, categories, 14 products, Excel merge & SQLite upsert
│   └── routes/
│       ├── __init__.py            # Routes package marker
│       ├── catalog.py             # Route handlers for /api/slides, /api/categories, /api/products
│       └── newsletter.py          # Route handler for /api/newsletter/subscribe
├── static/
│   └── images/
│       ├── banners/               # 2 Brightness Express banner PNGs
│       └── products/              # 13 product PNGs + baylis-harding-placeholder.svg
└── tests/
    ├── __init__.py                # Tests package marker
    └── test_api.py                # unittest integration suite using FastAPI TestClient & isolated temp DB
```

---

## 3. API Routes and Endpoints

| Method | Path | Query / Body Parameters | Response Schema | Status Codes |
|---|---|---|---|---|
| `GET` | `/api/health` | None | `Dict[str, str]` | `200` |
| `GET` | `/api/slides` | None | `List[SlideOut]` | `200` |
| `GET` | `/api/categories` | None | `List[CategoryOut]` | `200` |
| `GET` | `/api/products` | `category: Optional[str]`, `featured: Optional[bool]`, `offer: Optional[bool]` | `List[ProductOut]` | `200`, `422` |
| `GET` | `/api/products/{product_id}` | Path: `product_id: str` (slug ID or `PROD-001`–`PROD-014`) | `ProductOut` | `200`, `404` |
| `POST` | `/api/newsletter/subscribe` | JSON Body: `NewsletterIn` (`{"email": "..."}`) | `NewsletterOut` | `200`, `400`, `422` |
| `GET` / `HEAD` | `/static/{path}` | Path to static asset | File response | `200`, `404` |

Interactive OpenAPI documentation is served automatically at **`/docs`** (Swagger UI) and **`/redoc`**.

---

## 4. Controllers / Route Handlers

| Handler Function | Location | Responsibility |
|---|---|---|
| `health_check()` | `app/main.py` | Returns `{"status": "ok"}` to confirm the API process is up. |
| `get_slides()` | `app/routes/catalog.py` | Queries `slides` ordered by `sort_order, id` and maps `to_path` → `to` and `full_banner` → `bool`. |
| `get_categories()` | `app/routes/catalog.py` | Queries `categories` ordered by `sort_order, id` and returns `List[CategoryOut]`. |
| `get_products(category, featured, offer)` | `app/routes/catalog.py` | Builds parameterized SQL `WHERE` clauses for `category` (matches `p.category_id` or `categories.name` case-insensitively), `featured`, and `offer`, ordered by `p.sort_order, p.name`. |
| `get_product(product_id)` | `app/routes/catalog.py` | Queries `WHERE id = ? OR UPPER(product_code) = UPPER(?)`; raises `HTTPException(404)` when absent. |
| `subscribe_newsletter(payload)` | `app/routes/newsletter.py` | Rejects `@fail.test` (`400`), checks if `payload.email` already exists (`alreadySubscribed=True`), or inserts a new row into `newsletter_subscribers`. |

---

## 5. Service Layer and Business Logic

Rather than separate service classes, business logic is organized into focused helper modules:

- **Row-to-Schema Mapping (`_row_to_product` in `app/routes/catalog.py`):**
  - Parses JSON columns (`features_json`, `full_description_json`, `specifications_json`) with `json.loads()`.
  - Converts SQLite integer flags (`offer_active`, `featured`) into Python `bool`s.
  - Exposes camelCase fields (`productCode`, `categoryId`, `categoryPath`, `actualPrice`, `sellingPrice`, `originalPrice`, `offerActive`, `fullDescription`).
- **Excel Workbook Parsing (`app/excel_loader.py`):**
  - `load_excel_products(excel_path)` reads `All_Products_Ecommerce_Price_List.xlsx` using stdlib `zipfile` and `xml.etree.ElementTree` (no `openpyxl`/`pandas` dependency).
  - `_col_index(cell_ref)` converts Excel column letters (`A`, `B`, ...) to zero-based indices so omitted blank XML cells stay aligned.
  - `_parse_optional_float(value)` converts blank cells to `None`.
  - `map_category_id(category_path, fallback)` maps Excel category prefixes (`Home`, `Baby`, `Health`, `Beauty`, `Food`) to the 5 category IDs.
- **Catalogue Merge & Seeding (`app/seed.py`):**
  - `_merged_products()` overlays Excel `Product Title`, `Brand`, `Product Type`, `Category`, `Actual Price`, `Selling Price`, and `sort_order` onto base `PRODUCTS`. When Excel prices are blank (`None`), `actual_price` and `selling_price` stay `None` (`NULL`) while sample preview values in `price`/`original_price` remain available for storefront rendering.
  - `sync_catalogue()` upserts `SLIDES`, `CATEGORIES`, and `_merged_products()` into SQLite via `INSERT ... ON CONFLICT(id) DO UPDATE`.
- **Newsletter Logic (`app/routes/newsletter.py`):**
  - Simulates failure for `@fail.test` domains (matching the frontend spec).
  - Handles duplicate signups idempotently (`alreadySubscribed: True`) instead of raising a unique-constraint error.

---

## 6. Database Connectivity (`app/database.py`)

- **Engine:** SQLite via Python `sqlite3` stdlib.
- **`get_db_path()`:** Returns `Path(os.getenv("STOREFRONT_DB_PATH"))` if set, otherwise `backend/storefront.db`.
- **`get_connection()`:** Connects with `check_same_thread=False`, assigns `sqlite3.Row` as `row_factory`, and runs `PRAGMA foreign_keys = ON`.
- **`db_session()`:** Context manager that yields a connection, commits on clean exit, rolls back on any exception, and always closes the connection in `finally`.
- **`init_db()`:** Creates `slides`, `categories`, `products`, and `newsletter_subscribers` (`CREATE TABLE IF NOT EXISTS`), inspects existing `products` columns with `_existing_columns()` (`PRAGMA table_info(products)`), applies additive `ALTER TABLE` migrations (`product_code`, `actual_price`, `selling_price`), and creates unique index `idx_products_code`.

---

## 7. Models and Schemas (`app/models.py`)

- **`SlideOut`:** `id: int`, `title: str`, `text: str`, `cta: str`, `to: str`, `image: str`, `fullBanner: bool = False`, `alt: str = ""`
- **`CategoryOut`:** `id: str`, `name: str`, `image: str`
- **`SpecificationOut`:** `label: str`, `value: str`
- **`ProductOut`:** `id: str`, `productCode: Optional[str]`, `name: str`, `brand: str`, `categoryId: str`, `categoryPath: str`, `productType: str`, `packSize`, `variant`, `fragrance`, `flavour`, `colour`, `shade` (`Optional[str]`), `image: str`, `actualPrice: Optional[float]`, `sellingPrice: Optional[float]`, `price: float`, `originalPrice: Optional[float]`, `rating: Optional[float]`, `offerActive: bool = False`, `featured: bool = False`, `description: str`, `features: List[str]`, `fullDescription: List[str]`, `specifications: List[SpecificationOut]`, `keywords: str = ""`
- **`NewsletterIn`:** `email: str` with `@field_validator("email")` (`value.strip().lower()` checked against `EMAIL_PATTERN = r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$"`).
- **`NewsletterOut`:** `ok: bool = True`, `email: str`, `message: str`, `alreadySubscribed: bool = False`

---

## 8. Authentication and Authorization

- **Current Status:** **Not implemented.** All API routes are public read endpoints (`GET /api/*`) plus public newsletter signup (`POST /api/newsletter/subscribe`). There is no JWT issuance, password hashing, user table, or role-based access control on the backend.
- **Browser Access Control:** `CORSMiddleware` restricts cross-origin browser requests to the configured local frontend origins (`localhost:5173`, `127.0.0.1:5173`, `localhost:4173`, `127.0.0.1:4173`).

---

## 9. CRUD Functions

| Operation | Implemented Functions | Target Table(s) |
|---|---|---|
| **Create / Upsert (Seed)** | `sync_catalogue()` (`app/seed.py`) | `slides`, `categories`, `products` |
| **Create (API)** | `subscribe_newsletter()` (`app/routes/newsletter.py`) | `newsletter_subscribers` |
| **Read (API)** | `get_slides()`, `get_categories()`, `get_products()`, `get_product()` (`app/routes/catalog.py`) | `slides`, `categories`, `products` |
| **Update / Delete (HTTP API)** | *Not implemented* (updates to products/banners occur on startup via `seed.py` and `All_Products_Ecommerce_Price_List.xlsx`) | — |

---

## 10. File Upload and Storage

- **Current Status:** No multipart file-upload endpoint (`UploadFile`) is implemented.
- **Static Storage:** Images are stored on disk inside:
  - `backend/static/images/banners/` (2 Brightness Express promotional banner PNGs)
  - `backend/static/images/products/` (13 product PNGs + `baylis-harding-placeholder.svg`)
- **URL Resolution:** `seed.py` generates percent-encoded URLs via `_banner_url()` and `_product_url()` (`urllib.parse.quote`), stored in SQLite and served by FastAPI's `StaticFiles` mount at `/static`.

---

## 11. Error Handling and Validation

- **Request Body Validation (`422 Unprocessable Entity`):** Handled automatically by Pydantic when `NewsletterIn.validate_email` raises `ValueError` for malformed email strings or missing `email`.
- **Query Parameter Validation (`422`):** FastAPI validates `featured: Optional[bool]` and `offer: Optional[bool]` query types on `GET /api/products`.
- **Business/Resource Errors:**
  - `GET /api/products/{product_id}` raises `HTTPException(status_code=404, detail="Product not found")` if neither `id` nor `product_code` matches.
  - `POST /api/newsletter/subscribe` raises `HTTPException(status_code=400, detail="We could not subscribe you. Please try again.")` when `email.endswith("@fail.test")`.
- **Database Transaction Safety:** `db_session()` catches exceptions, issues `conn.rollback()`, and closes the connection before propagating the error.

---

## 12. Environment Configuration

| Setting / File | Default / Behavior | Notes |
|---|---|---|
| `STOREFRONT_DB_PATH` (env var) | `backend/storefront.db` | Overridden in `tests/test_api.py` to isolate tests in a `TemporaryDirectory` |
| Excel Source Path | `../All_Products_Ecommerce_Price_List.xlsx` | Configured in `app/excel_loader.py` (`DEFAULT_EXCEL_PATH`) |
| Static Directory | `backend/static/` | Configured in `app/main.py` (`STATIC_DIR`) |
| Python Dependencies | `backend/requirements.txt` | `fastapi`, `uvicorn[standard]`, `pydantic`, `email-validator`, `httpx` |

### Running & Testing Locally

```powershell
cd "d:\Brightness Express\backend"

# Start FastAPI dev server
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Run isolated unit test suite
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Check all live endpoints (server must be running)
.\.venv\Scripts\python.exe check_endpoints.py
```
