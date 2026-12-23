# 2. Backend Documentation (`backend`)

## 2.1 FastAPI Project Architecture

- **Runtime & Stack:** Python `3.9.13`, FastAPI (`0.128.8`), Uvicorn (`0.39.0`), Pydantic (`2.13.5`), `email-validator` (`2.3.0`), `httpx` (`0.28.1`), SQLite (`sqlite3` standard library).
- **Application Entrypoint (`app/main.py`):**
  - Instantiates `app = FastAPI(title="Brightness Express Storefront API", version="1.0.0", lifespan=lifespan)`.
  - **Lifespan (`lifespan(_app)`):** On startup, invokes `init_db()` (creates tables and applies additive column migrations) and `seed_if_empty()` (syncs slides, categories, and products from `seed.py` + `All_Products_Ecommerce_Price_List.xlsx` into SQLite).
  - **CORS (`CORSMiddleware`):** Allows requests from `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:4173`, and `http://127.0.0.1:4173`.
  - **Static Mounting:** Mounts `backend/static/` at `/static` via `StaticFiles` when `STATIC_DIR.exists()`.
  - **Routers:** Includes `catalog_router` (`app/routes/catalog.py`) and `newsletter_router` (`app/routes/newsletter.py`), plus `GET /api/health`.

## 2.2 Folder and File Responsibilities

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

## 2.3 API Routes and Endpoints

| Method | Path | Query / Body Parameters | Response Schema | Status Codes |
|---|---|---|---|---|
| `GET` | `/api/health` | None | `Dict[str, str]` | `200` |
| `GET` | `/api/slides` | None | `List[SlideOut]` | `200` |
| `GET` | `/api/categories` | None | `List[CategoryOut]` | `200` |
| `GET` | `/api/products` | `category: Optional[str]`, `featured: Optional[bool]`, `offer: Optional[bool]` | `List[ProductOut]` | `200`, `422` |
| `GET` | `/api/products/{product_id}` | Path: `product_id: str` (slug ID or `PROD-001`–`PROD-014`) | `ProductOut` | `200`, `404` |
| `POST` | `/api/newsletter/subscribe` | JSON Body: `NewsletterIn` (`{"email": "..."}`) | `NewsletterOut` | `200`, `400`, `422` |
| `GET` / `HEAD` | `/static/{path}` | Path to static asset | File response | `200`, `404` |

## 2.4 Controllers / Route Handlers

- **`health_check()` (`app/main.py`):** Returns `{"status": "ok"}`.
- **`get_slides()` (`app/routes/catalog.py`):** Queries `slides` ordered by `sort_order, id` and maps `to_path` → `to` and `full_banner` → `bool`.
- **`get_categories()` (`app/routes/catalog.py`):** Queries `categories` ordered by `sort_order, id`.
- **`get_products(category, featured, offer)` (`app/routes/catalog.py`):** Builds parameterized SQL `WHERE` clauses (`category` matches `p.category_id` or `categories.name` case-insensitively; `featured` filters `0`/`1`; `offer` checks `offer_active = 1 AND original_price IS NOT NULL AND original_price > price`) and maps rows via `_row_to_product()`.
- **`get_product(product_id)` (`app/routes/catalog.py`):** Queries `WHERE id = ? OR UPPER(product_code) = UPPER(?)`; raises `HTTPException(404)` when absent.
- **`subscribe_newsletter(payload)` (`app/routes/newsletter.py`):** Rejects `@fail.test` (`400`), checks for existing subscriber (`alreadySubscribed=True`), or inserts a new row into `newsletter_subscribers`.

## 2.5 Service Layer and Business Logic

- **Row Mapping (`_row_to_product` in `app/routes/catalog.py`):** Parses `features_json`, `full_description_json`, and `specifications_json` using `json.loads()`, casts integer flags to `bool`, and outputs camelCase `ProductOut` models.
- **Excel Sync & Seeding (`app/excel_loader.py` & `app/seed.py`):**
  - `load_excel_products()` parses `All_Products_Ecommerce_Price_List.xlsx` using `zipfile` and `xml.etree.ElementTree`, converting cell column letters via `_col_index()`.
  - `map_category_id()` translates Excel category strings into one of the 5 category IDs.
  - `_merged_products()` overlays Excel titles, brands, product types, category paths, `actual_price`, `selling_price`, and `sort_order` onto base `PRODUCTS`. Blank Excel prices remain `None` (`NULL`) while sample preview `price` / `original_price` remain populated.
  - `sync_catalogue()` upserts slides, categories, and products (`ON CONFLICT(id) DO UPDATE`).
- **Newsletter Logic (`app/routes/newsletter.py`):** Enforces email normalization, `@fail.test` error simulation, and idempotent duplicate handling.

## 2.6 Database Connectivity (`app/database.py`)

- `get_db_path()` reads `os.getenv("STOREFRONT_DB_PATH")`, defaulting to `backend/storefront.db`.
- `get_connection()` connects via `sqlite3.connect(..., check_same_thread=False)`, sets `row_factory = sqlite3.Row`, and executes `PRAGMA foreign_keys = ON`.
- `db_session()` yields a connection, commits on success, rolls back on exception, and always closes the connection.
- `init_db()` creates all 4 tables, checks `_existing_columns(conn, "products")` (`PRAGMA table_info(products)`), runs additive `ALTER TABLE` migrations (`product_code`, `actual_price`, `selling_price`), and creates unique index `idx_products_code`.

## 2.7 Models and Schemas (`app/models.py`)

- `SlideOut`: `id`, `title`, `text`, `cta`, `to`, `image`, `fullBanner`, `alt`.
- `CategoryOut`: `id`, `name`, `image`.
- `SpecificationOut`: `label`, `value`.
- `ProductOut`: `id`, `productCode`, `name`, `brand`, `categoryId`, `categoryPath`, `productType`, `packSize`, `variant`, `fragrance`, `flavour`, `colour`, `shade`, `image`, `actualPrice`, `sellingPrice`, `price`, `originalPrice`, `rating`, `offerActive`, `featured`, `description`, `features`, `fullDescription`, `specifications`, `keywords`.
- `NewsletterIn`: `email: str` validated by `@field_validator("email")` (`strip().lower()` + `EMAIL_PATTERN`).
- `NewsletterOut`: `ok`, `email`, `message`, `alreadySubscribed`.

## 2.8 Authentication and Authorization

- **Current Status:** **Not implemented.** All `/api/*` routes are public endpoints without JWT tokens, sessions, or roles. Browser origin access is restricted by `CORSMiddleware`.

## 2.9 CRUD Functions

- **Create / Upsert (Seed):** `sync_catalogue()` (`app/seed.py`) upserts `slides`, `categories`, and `products`.
- **Create (API):** `subscribe_newsletter()` (`app/routes/newsletter.py`) inserts into `newsletter_subscribers`.
- **Read (API):** `get_slides()`, `get_categories()`, `get_products()`, `get_product()` (`app/routes/catalog.py`).
- **Update / Delete (HTTP API):** *Not implemented* (updates to products/banners occur on startup via `seed.py` and `All_Products_Ecommerce_Price_List.xlsx`).

## 2.10 File Upload and Storage

- **Current Status:** No multipart file-upload endpoint (`UploadFile`) exists.
- **Static Storage:** Images are stored on disk under `backend/static/images/banners/` and `backend/static/images/products/`, URL-encoded by `_banner_url()` / `_product_url()`, and served via FastAPI's `/static` `StaticFiles` mount.

## 2.11 Error Handling and Validation

- `422 Unprocessable Entity`: Returned automatically by Pydantic on malformed `NewsletterIn.email` or invalid query boolean types.
- `404 Not Found`: Raised via `HTTPException(404)` when `GET /api/products/{product_id}` does not match any `id` or `product_code`.
- `400 Bad Request`: Raised via `HTTPException(400)` in `subscribe_newsletter()` for `@fail.test` emails.
- `db_session()` automatically runs `conn.rollback()` if any SQLite error occurs.

## 2.12 Environment Configuration

- **`STOREFRONT_DB_PATH`** (env var): Optional override for the SQLite file path (used by `tests/test_api.py`).
- **Excel Source:** `../All_Products_Ecommerce_Price_List.xlsx` (`DEFAULT_EXCEL_PATH` in `app/excel_loader.py`).
- **Static Directory:** `backend/static/` (`STATIC_DIR` in `app/main.py`).
- **Dependencies (`backend/requirements.txt`):** `fastapi>=0.115.0,<1.0.0`, `uvicorn[standard]>=0.30.0,<1.0.0`, `pydantic>=2.7.0,<3.0.0`, `email-validator>=2.1.0,<3.0.0`, `httpx>=0.27.0,<1.0.0`.
