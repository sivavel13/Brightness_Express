# Brightness Express — Complete Technical Documentation

> **Scope & Accuracy Note:** This documentation reflects the exact implemented codebase in `d:\Brightness Express\storefront-homepage` (React + Vite frontend) and `d:\Brightness Express\backend` (Python + FastAPI + SQLite backend). Where a topic from the standard e-commerce template (such as JWT authentication, user registration, admin product CRUD, runtime image upload, or checkout/order processing) is not yet implemented in this build, its current status and the existing mechanism are explicitly noted.

---

## 1. Frontend Documentation

### 1.1 Project Folder Structure (`d:\Brightness Express\storefront-homepage`)

```text
storefront-homepage/
├── Banner Images/                    # Source promotional banner PNGs
├── Product Details/                  # Source product specification documents (PDF & DOCX)
├── Product Images/                   # Source product photography PNGs & PDF
├── docs/
│   ├── FRONTEND_REQUIREMENTS.md      # Runtime & npm dependency summary
│   └── PROJECT_DOCUMENTATION.md      # Existing storefront reference doc
├── index.html                        # HTML shell mounting #root and /src/main.jsx
├── package.json                      # Dependencies & npm scripts (dev, build, build:preview, preview)
├── package-lock.json                 # Locked npm dependency tree
├── README.md                         # Project overview & setup guide
├── vite.config.js                    # Vite config, /api & /static proxy, theme-breakpoints PostCSS plugin
└── src/
    ├── App.jsx                       # Root layout shell & React Router <Routes>
    ├── main.jsx                      # Theme init, document title, HashRouter & StoreProvider mount
    ├── assets/                       # Local bundled assets (Brightness_Express_Logo.png, banners, products)
    ├── components/
    │   ├── Footer.jsx                # Multi-column site footer
    │   ├── Header.jsx                # AnnouncementBar, Logo, SearchForm, Header, BottomNav
    │   ├── cards.jsx                 # Price, ProductCard, ProductGrid, CategoryCard
    │   ├── overlays.jsx              # CartLines, LoginForm, Overlays (drawers/modals/toast)
    │   └── ui.jsx                    # Button, IconButton, Section, Skeletons, Empty, ErrorState, Dialog
    ├── config/
    │   ├── applyTheme.js             # Injects theme.js tokens as CSS custom properties & loads Google Fonts
    │   ├── site.js                   # Brand metadata, currency, announcements, contact, nav, policy slugs
    │   └── theme.js                  # Design tokens (colors, fonts, sizes, spacing, radii, shadows, breakpoints)
    ├── data/
    │   ├── art.js                    # SVG placeholder artwork generator (art, banner, tints)
    │   └── mock.js                   # Local reference/fallback catalogue data (2 slides, 5 categories, 14 products)
    ├── pages/
    │   └── pages.jsx                 # Route page components (HomePage, ShopPage, ProductPage, etc.)
    ├── sections/
    │   └── Home.jsx                  # Homepage sections (Hero, Categories, Featured, Offers, WhyUs, Newsletter)
    ├── services/
    │   ├── api.js                    # HTTP client connecting to FastAPI (/api/*) with in-memory once() cache
    │   └── catalog.js                # Pure business helpers (money, discount, onOffer, search, setQty, isEmail)
    ├── state/
    │   ├── store.jsx                 # StoreProvider context (cart, wishlist, demoUser, modals, toast)
    │   └── useData.js                # Async data-loading hook with loading/error/retry state
    └── styles/
        └── global.css                # Mobile-first stylesheet consuming CSS variables & custom media queries
```

### 1.2 Application Architecture

- **Framework & Tooling:** React `19.3.1`, React DOM `19.3.1`, React Router DOM `7.18.8` (`HashRouter`), Lucide React `1.93.0`, Vite `8.4.4`, `@vitejs/plugin-react` `6.3.1`, `vite-plugin-singlefile` `2.3.4`.
- **Startup Sequence (`src/main.jsx`):**
  1. `applyTheme()` writes all tokens from `src/config/theme.js` to `:root` CSS variables and appends the Google Fonts stylesheet (`Poppins` and `Inter`).
  2. `document.title` is set to `site.name` (`"Brightness Express"`).
  3. `<HashRouter>` wraps `<StoreProvider>`, which wraps `<App />`.
- **Layout Shell (`src/App.jsx`):**
  1. Skip-to-content link (`#main`).
  2. `<AnnouncementBar />` (auto-rotates every 5s unless hovered or `prefers-reduced-motion` is enabled).
  3. `<Header />` (sticky top bar with mobile menu drawer and expandable search bar).
  4. `<main id="main">` containing `<Routes>`.
  5. `<Footer />`, mobile `<BottomNav />`, and `<Overlays />` (cart drawer, login dialog, toast region).

### 1.3 Pages, Screens, and Components

#### Routes (`src/App.jsx` & `src/pages/pages.jsx`)
| Path | Component | Purpose |
|---|---|---|
| `/` | `HomePage` | Composes `Hero`, `Categories`, `Featured`, `Offers`, `WhyUs`, `Newsletter` |
| `/shop` | `ShopPage` | Uses `Listing` to display all 14 products |
| `/offers` | `OffersPage` | Uses `Listing` filtered by `onOffer` (`offerActive && discount > 0`) |
| `/categories` | `CategoriesPage` | Renders `<Categories title="All categories" />` |
| `/category/:id` | `CategoryPage` | Uses `Listing` filtered by `product.categoryId === id` |
| `/product/:id` | `ProductPage` | Matches `id` or `productCode` (`PROD-001` etc.); shows image, breadcrumb, brand, rating, `Price`, description, cart/wishlist buttons, `features`, `fullDescription`, and `specifications` |
| `/search` | `SearchPage` | Reads `?q=` query param; embeds `SearchForm` and filters with `search()` |
| `/wishlist` | `WishlistPage` | Renders `LoginForm` if signed out; otherwise lists saved wishlist products |
| `/account` | `AccountPage` | Displays signed-in email + links or renders `LoginForm` |
| `/cart` | `CartPage` | Renders `CartLines` with `"Checkout is not part of this build."` notice |
| `/policy/:slug` | `PolicyPage` | Renders placeholder policy text for `shipping`, `returns`, `privacy`, `terms`, or `NotFound` |
| `*` | `NotFound` | Fallback 404 screen |

#### Reusable Components
- **`src/components/ui.jsx`:** `Button` (renders `<Link>` when `to` prop is provided, `<button>` otherwise), `IconButton` (with optional numeric `badge`), `Section`, `Skeletons`, `Empty`, `ErrorState`, `Dialog` (native HTML `<dialog>` using `showModal()`/`close()`).
- **`src/components/cards.jsx`:** `Price`, `ProductCard` (with stretched link overlay, discount badge, wishlist toggle button, brand, rating, and Add to cart button), `ProductGrid`, `CategoryCard`.
- **`src/components/Header.jsx`:** `AnnouncementBar`, `Logo` (renders `Brightness_Express_Logo.png` + `site.name`), `SearchForm`, `Header`, `BottomNav`.
- **`src/components/Footer.jsx`:** `Footer` (fetches `api.getCategories` and renders Quick links, Categories, Policies, Contact, and Copyright).
- **`src/components/overlays.jsx`:** `CartLines`, `LoginForm`, `Overlays`.

### 1.4 Login and Authentication Flow

> **Current Implementation Status:** Client-side demo sign-in only (no password, no JWT, and no backend user registration/auth endpoint).

1. **Trigger:** Clicking the Account icon (`/account`), Wishlist (`/wishlist` while logged out), or the heart icon on any `ProductCard` / `ProductPage` when `user === null`.
2. **Pending Wishlist Capture (`store.jsx`):** If triggered from `toggleWish(id)` while logged out, `pending.current = id` stores the product ID and `setLoginOpen(true)` opens the `Dialog` containing `<LoginForm />`.
3. **Validation (`LoginForm` in `overlays.jsx`):** Validates the email using `isEmail(email)` (`^[^\s@]+@[^\s@]+\.[^\s@]{2,}$`). Invalid input sets an inline error (`role="alert"`, `aria-invalid="true"`).
4. **Sign-In (`store.login(email)`):** Persists `{ email }` in `localStorage` under `'demoUser'`, closes the login modal, adds any `pending.current` product ID to `'wishlist'`, and triggers a 3-second toast notification (`"Signed in"` or `"Signed in and saved to wishlist"`).
5. **Sign-Out (`store.logout()`):** Sets `user` to `null` (which hides `wishlist` via `user ? wishlist : []`) and shows `"Signed out"`.

### 1.5 Product Listing and Details

- **Listings (`Home.jsx` & `pages.jsx`):**
  - `Featured` filters `products.filter((p) => p.featured)` (12 items).
  - `Offers` filters `products.filter(onOffer)` and displays up to 3 on the homepage (`list.slice(0, 3)`), or all active offers on `/offers`.
  - `ShopPage`, `CategoryPage`, `SearchPage`, and `WishlistPage` share the `Listing` wrapper component, which handles loading skeletons, error retries, and empty states uniformly.
- **Detail View (`ProductPage` in `pages.jsx`):**
  - Loads `api.getProducts()` and finds the item matching `x.id === id || x.productCode?.toUpperCase() === id?.toUpperCase()`.
  - Displays `categoryPath` link (`/category/:categoryId`), `name`, `brand`, `rating`, `Price`, short `description`, `Add to cart` / `Add to wishlist` buttons, `features` (`<ul>`), `fullDescription` (`<p>` list), and `specifications` (`<dl className="specs">`).

### 1.6 Category Management

- Categories are stored in SQLite (`categories` table) and retrieved once via `api.getCategories()`.
- The 5 active categories are: `home-kitchen` (`Home & Kitchen`), `baby-kids` (`Baby & Kids`), `health-care` (`Health & Personal Care`), `beauty` (`Beauty & Personal Care`), and `food` (`Food & Beverages`).
- Displayed in `Categories` (`HomePage` and `CategoriesPage`) and dynamically in `Footer`. Clicking a category navigates to `/category/:id`.
- *(Admin category creation/editing UI is not implemented in this build.)*

### 1.7 Cart and Checkout Flow

- **State & Persistence:** Cart state is an object `{ [productId]: quantity }` persisted in `localStorage` under `'cart'`.
- **Adding Items (`store.add(product)`):** Calls `setQty(cart, p.id, (cart[p.id] || 0) + 1)` and automatically opens the right-hand cart drawer (`setCartOpen(true)`).
- **Quantity Rules (`catalog.js`):** `setQty(cart, id, qty)` deletes the item when `qty <= 0` and caps quantity at `99`.
- **Cart UI (`CartLines` in `overlays.jsx`):** Fetches `api.getProducts()`, filters items present in `cart`, renders line-item totals (`money(p.price * cart[p.id])`), `-` / `+` / `Trash2` controls, and computes `Subtotal`.
- **Checkout Status:** Checkout and order submission are **not implemented** (`CartPage` displays `"Checkout is not part of this build."`).

### 1.8 API Integration with Backend (`src/services/api.js`)

- Uses `fetch()` against `BASE` (`import.meta.env.VITE_API_BASE_URL ?? ''`).
- `once(key, load)` caches promises in an in-memory `Map` so `Hero`, `Categories`, `Featured`, `Offers`, `Footer`, and `Listing` share single network requests per resource; rejected promises delete their cache entry so `retry()` works.
- `resolveMedia(item)` prefixes `BASE` onto leading-slash `image` paths when `VITE_API_BASE_URL` is configured.
- `request(path, options)` parses JSON, extracts FastAPI error details (`detail` string or Pydantic `detail[]` validation messages), and throws an `Error` on non-2xx responses.

### 1.9 Frontend Functions and Responsibilities

| File | Symbol | Responsibility |
|---|---|---|
| `src/config/applyTheme.js` | `applyTheme(t)` | Converts `theme` nested objects into CSS custom properties and injects Google Fonts `<link>` |
| `src/services/api.js` | `api.getSlides()`, `getCategories()`, `getProducts()`, `subscribe(email)` | Cached `GET` fetches and `POST` newsletter subscription |
| `src/services/catalog.js` | `money(n)` | Formats numbers as `INR` (`en-IN`, 0 fraction digits) |
| `src/services/catalog.js` | `discount(p)` | Computes rounded percentage discount when `originalPrice > price` |
| `src/services/catalog.js` | `onOffer(p)` | Returns true if `p.offerActive && discount(p) > 0` |
| `src/services/catalog.js` | `search(products, categories, q)` | Multi-word case-insensitive search across `productCode`, `name`, `brand`, `categoryPath`, `description`, `keywords`, and category `name` |
| `src/services/catalog.js` | `setQty(cart, id, qty)` | Pure immutable cart update (deletes at `<= 0`, caps at `99`) |
| `src/services/catalog.js` | `isEmail(v)` | Regex validation for email addresses |
| `src/state/store.jsx` | `usePersisted(key, initial)` | React state synchronized to `localStorage` with `try/catch` guard |
| `src/state/store.jsx` | `StoreProvider`, `useStore()` | Provides cart, wishlist, demo auth, drawer/modal toggles, and toast state |
| `src/state/useData.js` | `useData(load)` | Executes async `load` function and returns `{ data, loading, error, retry }` |

### 1.10 State Management

- **Global App State (`StoreProvider`):** Holds `cart` (`localStorage`), `wishlist` (`localStorage`), `user` (`localStorage`), `cartOpen`, `loginOpen`, and `toast` (transient 3s timeout).
- **Server/Catalogue State (`useData` + `api.js` `cache`):** Catalogue data is fetched once per session via `once()` and held in component state by `useData`.
- **Local Form/UI State:** Controlled inputs and ephemeral status flags (`status` in `Newsletter`, `error` in `LoginForm`, slide index `i` in `Hero`, `menu`/`searching` in `Header`).

### 1.11 Form Validation and Error Handling

- **`SearchForm` (`Header.jsx`):** Prevents submission if `q.trim()` is empty.
- **`LoginForm` (`overlays.jsx`):** Validates via `isEmail(email)` before calling `login(email)`; clears error on input change; sets `aria-invalid` and renders `<p className="msg msg--error" role="alert">`.
- **`Newsletter` (`Home.jsx`):** Validates email client-side via `isEmail(email)`, sets `status.type = 'loading'` during `await api.subscribe(email)`, displays `"Thank you for subscribing."` on success, or catches API `Error` (`err.message`, e.g., for `@fail.test` or server `422`/`400`) and displays it in `#news-msg`.
- **Data Fetch Failures:** `useData` captures rejected promises and renders `<ErrorState retry={retry} />` with a `"Try again"` button.

### 1.12 Image Upload and Display Flow

> **Current Implementation Status:** Runtime image upload from the browser is **not implemented**. All product and banner images are static assets served by the backend under `/static/images/...`.

- **Display Rules (`src/styles/global.css`):**
  - **Hero Banners (`.hero--banner`):** Rendered inside `<Link className="hero__link"><img /></Link>` at `width: 100%; height: auto;` so wide banners scale without cropping on mobile, tablet, and desktop.
  - **Product / Category / Detail / Cart Images:** `.category img`, `.product__media img`, `.lines img`, and `.detail > img` use `aspect-ratio: 1; object-fit: contain; background: #fff;` with padding so tall bottles and wide packages never clip.
  - **Logo:** `.logo__img` renders `src/assets/Brightness_Express_Logo.png` at `44×44` (`object-fit: cover`).

### 1.13 Environment Variables and Configuration

- **`VITE_API_BASE_URL`** (optional, `.env`): Blank (`''`) by default in development so requests go through Vite's proxy; set to the deployed FastAPI origin (e.g. `https://api.example.com`) when frontend and backend are hosted separately.
- **`vite.config.js`:**
  - Proxies `/api` and `/static` to `http://127.0.0.1:8000` (`changeOrigin: true`) in both `server` (dev) and `preview` modes.
  - Runs custom PostCSS plugin `theme-breakpoints` replacing `@media (--mobile)`, `@media (--tablet)`, and `@media (--desktop)` from `src/config/theme.js`.
  - Sets `build.outDir` to `'dist-preview'` in `preview` mode (with `viteSingleFile()`) and `'dist'` otherwise.

---

## 2. Backend Documentation

### 2.1 FastAPI Project Architecture (`d:\Brightness Express\backend`)

- **Framework & Runtime:** Python `3.9.13`, FastAPI `0.128.8`, Uvicorn `0.39.0`, Pydantic `2.13.5`, `email-validator` `2.3.0`, `httpx` `0.28.1`, SQLite (`sqlite3` stdlib).
- **Lifecycle (`app/main.py`):**
  - Uses `@asynccontextmanager` `lifespan` to run `init_db()` (schema creation + additive column migrations) and `seed_if_empty()` (calls `sync_catalogue()`) on server startup.
  - Configures `CORSMiddleware` for localhost/127.0.0.1 origins on ports `5173` and `4173`.
  - Mounts `backend/static/` at `/static` via `StaticFiles`.
  - Registers `catalog_router` (`/api/slides`, `/api/categories`, `/api/products`, `/api/products/{product_id}`) and `newsletter_router` (`/api/newsletter/subscribe`), plus `/api/health`.

### 2.2 Folder and File Responsibilities

```text
backend/
├── .venv/                         # Isolated Python 3.9 virtual environment
├── .gitignore                     # Ignores .venv/, __pycache__/, *.pyc, *.db, .pytest_cache/
├── api_tests.http                 # IDE REST Client test collection
├── check_endpoints.py             # Standalone httpx live/in-process endpoint verification script
├── requirements.txt               # Pinned/minimum Python package dependencies
├── storefront.db                  # SQLite database file (created/synced at runtime)
├── app/
│   ├── __init__.py                # Package marker
│   ├── main.py                    # FastAPI app, lifespan, CORS, /static mount, /api/health
│   ├── database.py                # SQLite path resolution, connection factory, db_session, init_db
│   ├── models.py                  # Pydantic v2 response & request schemas
│   ├── excel_loader.py            # Stdlib .xlsx parser reading All_Products_Ecommerce_Price_List.xlsx
│   ├── seed.py                    # Base slides, categories, 14 products, Excel merge & upsert sync
│   └── routes/
│       ├── __init__.py            # Routes package marker
│       ├── catalog.py             # Slides, categories, products list & detail route handlers
│       └── newsletter.py          # Newsletter subscription route handler
├── static/
│   └── images/
│       ├── banners/               # 2 Brightness Express banner PNGs
│       └── products/              # 13 product PNGs + baylis-harding-placeholder.svg
└── tests/
    ├── __init__.py                # Tests package marker
    └── test_api.py                # unittest integration suite using FastAPI TestClient & temp DB
```

### 2.3 API Routes and Endpoints

| Method | Path | Query / Body | Response Model | Purpose |
|---|---|---|---|---|
| `GET` | `/api/health` | — | `Dict[str, str]` | Returns `{"status": "ok"}` |
| `GET` | `/api/slides` | — | `List[SlideOut]` | Ordered hero carousel slides |
| `GET` | `/api/categories` | — | `List[CategoryOut]` | Ordered storefront categories |
| `GET` | `/api/products` | `?category=&featured=&offer=` | `List[ProductOut]` | Filtered & ordered products |
| `GET` | `/api/products/{product_id}` | Path: `product_id` | `ProductOut` | Single product by slug `id` or `productCode` (`PROD-001`) |
| `POST` | `/api/newsletter/subscribe` | JSON `{ "email": str }` | `NewsletterOut` | Validates and stores subscriber email |
| `GET`/`HEAD` | `/static/...` | — | Binary file | Serves static banner & product images |

### 2.4 Controllers / Route Handlers

- **`health_check()` (`app/main.py`):** Returns `{"status": "ok"}`.
- **`get_slides()` (`app/routes/catalog.py`):** Queries `slides` ordered by `sort_order, id` and maps `to_path` → `to` and `full_banner` → `bool`.
- **`get_categories()` (`app/routes/catalog.py`):** Queries `categories` ordered by `sort_order, id`.
- **`get_products(category, featured, offer)` (`app/routes/catalog.py`):** Dynamically builds parameterized `WHERE` clauses (`category` matches `p.category_id` or `categories.name` case-insensitively; `featured` filters `0`/`1`; `offer` checks `offer_active = 1 AND original_price IS NOT NULL AND original_price > price`) and maps rows via `_row_to_product()`.
- **`get_product(product_id)` (`app/routes/catalog.py`):** Queries `WHERE id = ? OR UPPER(product_code) = UPPER(?)`; raises `HTTPException(404)` if missing.
- **`subscribe_newsletter(payload)` (`app/routes/newsletter.py`):** Rejects `@fail.test` with `HTTPException(400)`, checks for existing subscriber to avoid duplicate error, otherwise inserts into `newsletter_subscribers`.

### 2.5 Service Layer and Business Logic

- **Row Mapping (`_row_to_product` in `catalog.py`):** Converts SQLite `Row` objects into `ProductOut` Pydantic models, parsing JSON string columns (`features_json`, `full_description_json`, `specifications_json`) and SQLite integer booleans (`offer_active`, `featured`).
- **Excel Sync & Seeding (`excel_loader.py` & `seed.py`):**
  - `load_excel_products()` parses `xl/sharedStrings.xml` and `xl/worksheets/sheet1.xml` inside `All_Products_Ecommerce_Price_List.xlsx` using `zipfile` and `xml.etree.ElementTree`, indexing cells by Excel column letters (`_col_index`).
  - `map_category_id()` translates Excel category strings (`Home & ...`, `Baby & ...`, `Health...`, `Beauty...`, `Food...`) into the 5 category IDs.
  - `_merged_products()` overlays Excel titles, brands, product types, category paths, sort order, `actual_price`, and `selling_price` onto the base `PRODUCTS` list. When `Actual Price` / `Selling Price` are blank in Excel, `actual_price` and `selling_price` remain `None` (`NULL`) while sample preview `price` / `original_price` remain populated for UI rendering.
  - `sync_catalogue()` upserts all slides, categories, and products (`ON CONFLICT(id) DO UPDATE`) so database rows stay aligned on startup.

### 2.6 Database Connectivity (`app/database.py`)

- `get_db_path()` reads `os.getenv("STOREFRONT_DB_PATH")`, defaulting to `backend/storefront.db`.
- `get_connection()` opens `sqlite3.connect(..., check_same_thread=False)`, sets `row_factory = sqlite3.Row`, and executes `PRAGMA foreign_keys = ON`.
- `db_session()` is a `@contextmanager` that commits on success, rolls back on exception, and always closes the connection in `finally`.
- `init_db()` runs `CREATE TABLE IF NOT EXISTS` for all 4 tables, checks `_existing_columns(conn, "products")` via `PRAGMA table_info(products)`, applies additive `ALTER TABLE` statements (`product_code`, `actual_price`, `selling_price`), and ensures `idx_products_code` unique index exists.

### 2.7 Models and Schemas (`app/models.py`)

- `SlideOut`: `id: int`, `title: str`, `text: str`, `cta: str`, `to: str`, `image: str`, `fullBanner: bool`, `alt: str`.
- `CategoryOut`: `id: str`, `name: str`, `image: str`.
- `SpecificationOut`: `label: str`, `value: str`.
- `ProductOut`: `id: str`, `productCode: Optional[str]`, `name: str`, `brand: str`, `categoryId: str`, `categoryPath: str`, `productType: str`, `packSize`, `variant`, `fragrance`, `flavour`, `colour`, `shade` (all `Optional[str]`), `image: str`, `actualPrice: Optional[float]`, `sellingPrice: Optional[float]`, `price: float`, `originalPrice: Optional[float]`, `rating: Optional[float]`, `offerActive: bool`, `featured: bool`, `description: str`, `features: List[str]`, `fullDescription: List[str]`, `specifications: List[SpecificationOut]`, `keywords: str`.
- `NewsletterIn`: `email: str` validated by `@field_validator("email")` (`strip().lower()` + `EMAIL_PATTERN`).
- `NewsletterOut`: `ok: bool`, `email: str`, `message: str`, `alreadySubscribed: bool`.

### 2.8 Authentication and Authorization

> **Current Implementation Status:** **Not implemented** on the backend. All `/api/*` endpoints are publicly accessible without JWT tokens, sessions, or role checks. Origin access from browsers is governed by `CORSMiddleware`.

### 2.9 CRUD Functions

- **Read (Implemented):** `get_slides`, `get_categories`, `get_products` (with filters), `get_product` (by slug or code).
- **Create / Upsert (Implemented):** `sync_catalogue` (startup upsert for slides, categories, products) and `subscribe_newsletter` (insert new subscriber email).
- **Update / Delete API Endpoints (Not Implemented):** No HTTP `PUT`/`PATCH`/`DELETE` routes exist in this build.

### 2.10 File Upload and Storage

> **Current Implementation Status:** No multipart file-upload endpoint exists. Images are stored on disk in `backend/static/images/banners/` and `backend/static/images/products/` and served directly by FastAPI's `StaticFiles` mount at `/static`.

### 2.11 Error Handling and Validation

- Invalid `NewsletterIn.email` raises `ValueError` inside Pydantic validation → FastAPI returns HTTP `422 Unprocessable Entity` with structured `detail` list.
- Simulated subscription failure (`@fail.test`) raises `HTTPException(status_code=400, detail="We could not subscribe you. Please try again.")`.
- Missing product ID in `GET /api/products/{product_id}` raises `HTTPException(status_code=404, detail="Product not found")`.
- Any unhandled SQLite error inside `db_session()` triggers `conn.rollback()` before re-raising.

### 2.12 Environment Configuration

- **`STOREFRONT_DB_PATH`** (optional env var): Overrides the SQLite file path (used by `tests/test_api.py` to isolate tests in a temporary directory).
- **Workbook Path:** `excel_loader.py` resolves `../All_Products_Ecommerce_Price_List.xlsx` relative to `backend/`.
- **Dependencies (`backend/requirements.txt`):** `fastapi>=0.115.0,<1.0.0`, `uvicorn[standard]>=0.30.0,<1.0.0`, `pydantic>=2.7.0,<3.0.0`, `email-validator>=2.1.0,<3.0.0`, `httpx>=0.27.0,<1.0.0`.

---

## 3. Complete Application Flow

| Flow Area | Current Status & Step-by-Step Behaviour |
|---|---|
| **User Registration & Login** | **Frontend demo only:** No registration screen or backend endpoint. `LoginForm` validates email syntax, saves `{ email }` to `localStorage` (`demoUser`), unlocks the `localStorage` wishlist, and resolves any pending heart-icon click. |
| **Admin Product Creation** | **Not implemented as HTTP UI/API:** Products are managed via `backend/app/seed.py` and `All_Products_Ecommerce_Price_List.xlsx` and synced into SQLite at server startup. |
| **Product Image Upload** | **Not implemented as HTTP upload:** Product and banner PNGs are placed in `backend/static/images/` and referenced by URL paths stored in `slides`, `categories`, and `products`. |
| **Product Category Assignment** | Each product in `seed.py` has a `category_id` foreign key referencing `categories.id`. When `All_Products_Ecommerce_Price_List.xlsx` is present, `map_category_id()` assigns `category_id` from the Excel `Category` column (`home-kitchen`, `baby-kids`, `health-care`, `beauty`, `food`). |
| **Product Listing on Frontend** | `HomePage` / `Listing` calls `useData(api.getProducts)` → `api.js` caches and fetches `/api/products` → Vite proxy forwards to FastAPI `:8000` → `catalog.get_products()` queries SQLite → returns JSON → `ProductGrid` / `ProductCard` renders cards and `/static/images/...` thumbnails. |
| **Cart & Order Processing** | **Client-side cart only:** `add(product)` and `update(id, qty)` mutate `cart` in `StoreProvider` (`localStorage` key `'cart'`), clamp quantities `[1..99]`, and compute subtotals in `CartLines` using `money()`. Order creation/checkout is not implemented. |
| **Backend API Communication** | Browser requests `/api/*` and `/static/*` on `:5173` → Vite dev/preview proxy forwards to `http://127.0.0.1:8000` (or direct `VITE_API_BASE_URL` in separate deployments). |
| **Database Insertion & Retrieval** | On startup, `lifespan` runs `init_db()` + `seed_if_empty()` (`sync_catalogue()` upserts 2 slides, 5 categories, 14 products). On `POST /api/newsletter/subscribe`, `subscribe_newsletter()` checks existence and inserts into `newsletter_subscribers`. `GET` endpoints read via `db_session()`. |
| **File Storage & Retrieval** | Static images live in `backend/static/images/banners/` and `backend/static/images/products/`. FastAPI mounts `backend/static` at `/static`, so `<img src="/static/images/...">` loads via Vite proxy (`:5173/static/...` → `:8000/static/...`). |

---

## 4. Database Documentation

**Engine:** SQLite (`d:\Brightness Express\backend\storefront.db`) with `PRAGMA foreign_keys = ON`.

### 4.1 Table Structures

#### Table: `slides`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY` | Slide ID (`1`, `2`) |
| `title` | `TEXT` | `NOT NULL` | Promotional heading |
| `text` | `TEXT` | `NOT NULL` | Supporting copy |
| `cta` | `TEXT` | `NOT NULL` | Call-to-action label |
| `to_path` | `TEXT` | `NOT NULL` | Target frontend route (`/shop`, `/offers`) |
| `image` | `TEXT` | `NOT NULL` | `/static/images/banners/...` URL |
| `full_banner` | `INTEGER` | `NOT NULL DEFAULT 0` | `1` for full-bleed banner artwork |
| `alt` | `TEXT` | `NOT NULL DEFAULT ''` | Accessible image alt text |
| `sort_order` | `INTEGER` | `NOT NULL DEFAULT 0` | Display ordering |

#### Table: `categories`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `TEXT` | `PRIMARY KEY` | Category slug (`home-kitchen`, `baby-kids`, `health-care`, `beauty`, `food`) |
| `name` | `TEXT` | `NOT NULL` | Display name |
| `image` | `TEXT` | `NOT NULL` | Category thumbnail URL |
| `sort_order` | `INTEGER` | `NOT NULL DEFAULT 0` | Display ordering |

#### Table: `products`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `TEXT` | `PRIMARY KEY` | URL slug identifier |
| `product_code` | `TEXT` | `UNIQUE` (`idx_products_code`) | Excel Product ID (`PROD-001`–`PROD-014`) |
| `name` | `TEXT` | `NOT NULL` | Product title |
| `brand` | `TEXT` | `NOT NULL DEFAULT ''` | Brand name |
| `category_id` | `TEXT` | `NOT NULL`, `REFERENCES categories(id) ON DELETE RESTRICT` | Foreign key to `categories.id` |
| `category_path` | `TEXT` | `NOT NULL DEFAULT ''` | Full breadcrumb hierarchy |
| `product_type` | `TEXT` | `NOT NULL DEFAULT ''` | Product classification |
| `pack_size` | `TEXT` | Nullable | Pack size/count |
| `variant` | `TEXT` | Nullable | Product variant |
| `fragrance` | `TEXT` | Nullable | Scent/fragrance |
| `flavour` | `TEXT` | Nullable | Flavour |
| `colour` | `TEXT` | Nullable | Colour |
| `shade` | `TEXT` | Nullable | Hair colour shade |
| `image` | `TEXT` | `NOT NULL` | `/static/images/products/...` URL |
| `actual_price` | `REAL` | Nullable | Verified MRP from Excel (`NULL` when blank) |
| `selling_price` | `REAL` | Nullable | Verified selling price from Excel (`NULL` when blank) |
| `price` | `REAL` | `NOT NULL` | Active display price (`selling_price` or sample price) |
| `original_price` | `REAL` | Nullable | Strike-through original price |
| `rating` | `REAL` | Nullable | Rating out of 5 |
| `offer_active` | `INTEGER` | `NOT NULL DEFAULT 0` | Boolean flag (`0`/`1`) |
| `featured` | `INTEGER` | `NOT NULL DEFAULT 0` | Boolean flag (`0`/`1`) |
| `description` | `TEXT` | `NOT NULL` | Short description |
| `features_json` | `TEXT` | `NOT NULL DEFAULT '[]'` | JSON array of key feature strings |
| `full_description_json` | `TEXT` | `NOT NULL DEFAULT '[]'` | JSON array of description paragraphs |
| `specifications_json` | `TEXT` | `NOT NULL DEFAULT '[]'` | JSON array of `{label, value}` objects |
| `keywords` | `TEXT` | `NOT NULL DEFAULT ''` | Search/SEO keywords |
| `sort_order` | `INTEGER` | `NOT NULL DEFAULT 0` | Ordering from Excel workbook |

#### Table: `newsletter_subscribers`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Subscriber record ID |
| `email` | `TEXT` | `NOT NULL UNIQUE` | Lowercased subscriber email |
| `created_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | UTC subscription timestamp |

### 4.2 Relationships & Indexes

- **One-to-Many:** `categories (1) ──< products (N)` via `products.category_id → categories.id` (`ON DELETE RESTRICT`).
- **Standalone Tables:** `slides` (homepage promotions) and `newsletter_subscribers` (email signups).
- **Indexes:**
  - Implicit primary key indexes on `slides(id)`, `categories(id)`, `products(id)`, `newsletter_subscribers(id)`.
  - Explicit unique index `idx_products_code` on `products(product_code)`.
  - Implicit unique index on `newsletter_subscribers(email)`.

### 4.3 ER Diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ PRODUCTS : contains
    CATEGORIES {
        TEXT id PK
        TEXT name
        TEXT image
        INTEGER sort_order
    }
    PRODUCTS {
        TEXT id PK
        TEXT product_code UK
        TEXT name
        TEXT brand
        TEXT category_id FK
        TEXT category_path
        TEXT product_type
        TEXT image
        REAL actual_price
        REAL selling_price
        REAL price
        REAL original_price
        REAL rating
        INTEGER offer_active
        INTEGER featured
        INTEGER sort_order
    }
    SLIDES {
        INTEGER id PK
        TEXT title
        TEXT text
        TEXT cta
        TEXT to_path
        TEXT image
        INTEGER full_banner
        TEXT alt
        INTEGER sort_order
    }
    NEWSLETTER_SUBSCRIBERS {
        INTEGER id PK
        TEXT email UK
        TEXT created_at
    }
```

### 4.4 Sample SQL & Data Flow Between Tables

```sql
-- 1. List products joined with their category display name
SELECT p.product_code, p.name, p.brand, c.name AS category_name, p.price, p.selling_price
FROM products p
JOIN categories c ON c.id = p.category_id
ORDER BY p.sort_order;

-- 2. Retrieve active offers
SELECT id, product_code, name, price, original_price
FROM products
WHERE offer_active = 1 AND original_price IS NOT NULL AND original_price > price
ORDER BY sort_order;

-- 3. Insert a newsletter subscriber
INSERT INTO newsletter_subscribers (email) VALUES ('shopper@example.com');
```

**Data Flow Between Tables:**
- `categories` must be seeded before `products` because `PRAGMA foreign_keys = ON` enforces `products.category_id` → `categories.id`.
- `slides` links to frontend routes (`/shop`, `/offers`) rather than foreign keys, while `products` references `categories.id` so `/category/:id` and `GET /api/products?category=...` resolve consistently across both frontend and backend.

---

## 5. API Connectivity

### 5.1 Frontend-to-Backend Architecture

```mermaid
flowchart LR
    B["React App in Browser\n(http://localhost:5173)"] -->|"fetch /api/* & /static/*"| V["Vite Dev Server Proxy\n(vite.config.js)"]
    V -->|"Forward /api & /static"| F["FastAPI + Uvicorn\n(http://127.0.0.1:8000)"]
    F -->|"db_session()"| DB[("SQLite\nstorefront.db")]
    F -->|"/static mount"| ST["Static Files\n(backend/static/images)"]
    X["All_Products_Ecommerce_Price_List.xlsx"] -->|"Startup sync_catalogue()"| F
```

### 5.2 API Request & Response Formats

- **`GET /api/health`** → `200 OK`
  ```json
  { "status": "ok" }
  ```
- **`GET /api/slides`** → `200 OK`
  ```json
  [
    {
      "id": 1,
      "title": "Everyday Essentials at Unbeatable Prices",
      "text": "Home, Baby, Beauty, Health & More — Save up to 50% off.",
      "cta": "Shop now",
      "to": "/shop",
      "image": "/static/images/banners/Brightness%20Express%20Everyday%20Essentials%20Banner.png",
      "fullBanner": true,
      "alt": "Brightness Express — Everyday Essentials at Unbeatable Prices..."
    }
  ]
  ```
- **`GET /api/categories`** → `200 OK`
  ```json
  [
    {
      "id": "home-kitchen",
      "name": "Home & Kitchen",
      "image": "/static/images/products/Bacofoil%20Non-Stick%20Baking%20Paper%20Box.png"
    }
  ]
  ```
- **`GET /api/products`** (and `GET /api/products/{product_id}`) → `200 OK` (or `404` on unknown ID):
  ```json
  {
    "id": "duck-fresh-discs-marine-wave",
    "productCode": "PROD-001",
    "name": "Duck Fresh Discs Toilet Cleaner – Marine Wave Starter Pack",
    "brand": "Duck",
    "categoryId": "home-kitchen",
    "categoryPath": "Home & Household → Cleaning Supplies → Toilet Cleaners",
    "productType": "Toilet Cleaner / Toilet Freshener",
    "packSize": null,
    "variant": null,
    "fragrance": "Marine Wave",
    "flavour": null,
    "colour": null,
    "shade": null,
    "image": "/static/images/products/Duck%20Marine%20Wave%20Toilet%20Cleaner%20Kit.png",
    "actualPrice": null,
    "sellingPrice": null,
    "price": 349.0,
    "originalPrice": 429.0,
    "rating": 4.6,
    "offerActive": true,
    "featured": true,
    "description": "Keep your toilet fresh and clean with Duck Fresh Discs Marine Wave Starter Pack...",
    "features": ["Powerful toilet cleaning."],
    "fullDescription": ["Enjoy a fresher bathroom..."],
    "specifications": [{ "label": "Product ID", "value": "PROD-001" }],
    "keywords": "PROD-001, Duck Fresh Discs..."
  }
  ```
- **`POST /api/newsletter/subscribe`**
  - Request: `{ "email": "shopper@example.com" }`
  - `200 OK`: `{ "ok": true, "email": "shopper@example.com", "message": "Thank you for subscribing.", "alreadySubscribed": false }`
  - `400 Bad Request` (`@fail.test`): `{ "detail": "We could not subscribe you. Please try again." }`
  - `422 Unprocessable Entity` (invalid email): `{ "detail": [{ "msg": "Value error, Enter a valid email address, like name@example.com.", ... }] }`

### 5.3 HTTP Methods, JWT, Validation, Response Handling & CORS

- **HTTP Methods Used:** `GET` (catalogue & health), `POST` (newsletter), `HEAD` (image availability check in `check_endpoints.py`).
- **JWT Authentication:** Not implemented in the current version (no `Authorization: Bearer` header is issued or checked).
- **Request Validation:** Client-side pre-check (`isEmail` in `catalog.js`) + server-side Pydantic `NewsletterIn` validator (`models.py`) and FastAPI query parameter typing (`Optional[bool]`, `Optional[str]`).
- **Response Handling (`api.js`):** `request()` awaits `res.json().catch(() => null)`, checks `res.ok`, normalizes string or array `detail` errors into an `Error` instance, and returns parsed JSON on success.
- **CORS Configuration (`main.py`):** Allows `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:4173`, and `http://127.0.0.1:4173` with `allow_credentials=True`, `allow_methods=["*"]`, and `allow_headers=["*"]`.

---

## 6. File Flow and Function-Level Documentation

### 6.1 Frontend File & Function Reference

1. **`src/main.jsx`** — Bootstraps app: calls `applyTheme()`, sets `document.title`, mounts React tree.
2. **`src/config/applyTheme.js`** — `applyTheme(t = theme)`: iterates `theme` groups, sets CSS variables via `kebab()`, appends Google Fonts `<link>`, updates `<meta name="theme-color">`.
3. **`src/services/api.js`**:
   - `once(key, load)` → returns cached Promise or invokes `load()`, evicting on catch.
   - `resolveMedia(item)` → prepends `BASE` to relative `image` paths if `BASE` is set.
   - `request(path, options)` → calls `fetch`, normalizes HTTP errors, returns JSON.
   - `api.getSlides()`, `api.getCategories()`, `api.getProducts()`, `api.subscribe(email)` → called by `Home.jsx`, `pages.jsx`, `Footer.jsx`, and `overlays.jsx`.
4. **`src/services/catalog.js`**:
   - `money(n)` → formatted currency string.
   - `discount(p)` → integer percent off (`0` if not discounted).
   - `onOffer(p)` → boolean (`p.offerActive && discount(p) > 0`).
   - `search(products, categories, q)` → filtered `Product[]`.
   - `setQty(cart, id, qty)` → updated cart map (`0` removes, max `99`).
   - `isEmail(v)` → boolean.
5. **`src/state/useData.js`**:
   - `useData(load)` → calls `load()` inside `useEffect([load, attempt])`, manages `{ data, loading, error }`, returns `{ ...state, retry }`.
6. **`src/state/store.jsx`**:
   - `usePersisted(key, initial)` → reads/writes `localStorage`.
   - `StoreProvider({ children })` → provides `add(p)` (calls `setQty`, opens cart drawer), `update(id, qty)`, `toggleWish(id)` (prompts login or toggles wishlist + calls `notify`), `login(email)`, `logout()`, `openLogin()`, `closeLogin()`.
7. **`src/sections/Home.jsx`**:
   - `Hero()` → calls `useData(api.getSlides)`, handles slide index `i` via `go(d)`.
   - `Categories({ title })` → calls `useData(api.getCategories)`, renders `CategoryCard` grid.
   - `Featured()` → calls `useData(api.getProducts)`, filters `p.featured`, renders `ProductGrid`.
   - `Offers()` → calls `useData(api.getProducts)`, filters `onOffer`, renders top 3.
   - `Newsletter()` → validates with `isEmail`, calls `api.subscribe(email)`.
8. **`src/pages/pages.jsx`**:
   - `Listing({ title, filter, empty, header })` → loads `api.getProducts` & `api.getCategories`, applies `filter(products, categories)`, renders `ProductGrid`.
   - `ShopPage`, `OffersPage`, `CategoryPage`, `SearchPage`, `WishlistPage` → configure `Listing`.
   - `ProductPage` → loads `api.getProducts`, resolves product by `id` or `productCode`, renders detail sections and calls `store.add`/`store.toggleWish`.

### 6.2 Backend File & Function Reference

1. **`app/main.py`**:
   - `lifespan(_app)` → calls `init_db()` then `seed_if_empty()`.
   - `health_check()` → returns `{"status": "ok"}`.
2. **`app/database.py`**:
   - `get_db_path()` → returns `Path` from `STOREFRONT_DB_PATH` or `DEFAULT_DB_PATH`.
   - `get_connection()` → returns configured `sqlite3.Connection`.
   - `db_session()` → context manager handling commit/rollback/close.
   - `_existing_columns(conn, table)` → returns column name set via `PRAGMA table_info`.
   - `init_db()` → creates 4 tables and runs additive `ALTER TABLE` migrations + `idx_products_code`.
3. **`app/excel_loader.py`**:
   - `_col_index(cell_ref)` → converts Excel column letters (e.g. `"G"`) to zero-based index (`6`).
   - `_parse_optional_float(value)` → converts non-empty numeric strings to `float`, else `None`.
   - `map_category_id(category_path, fallback)` → maps category prefix to category ID.
   - `load_excel_products(excel_path)` → parses `All_Products_Ecommerce_Price_List.xlsx` and returns `Dict[product_code, dict]`.
4. **`app/seed.py`**:
   - `_banner_url(filename)`, `_product_url(filename)` → URL-encode paths under `/static/images/...`.
   - `_merged_products()` → calls `load_excel_products()` and merges Excel attributes into `PRODUCTS`.
   - `sync_catalogue()` → upserts `SLIDES`, `CATEGORIES`, and `_merged_products()` into SQLite via `db_session()`.
   - `seed_if_empty()` → delegates to `sync_catalogue()`.
5. **`app/routes/catalog.py`**:
   - `_row_to_product(row)` → converts `sqlite3.Row` + JSON strings into `ProductOut`.
   - `get_slides()`, `get_categories()`, `get_products(category, featured, offer)`, `get_product(product_id)` → query SQLite via `db_session()` and return Pydantic models.
6. **`app/routes/newsletter.py`**:
   - `subscribe_newsletter(payload)` → rejects `@fail.test` (`400`), checks existing row (`alreadySubscribed=True`), or inserts new subscriber into `newsletter_subscribers`.
7. **`app/models.py`**:
   - `NewsletterIn.validate_email(value)` → strips, lowercases, and validates against `EMAIL_PATTERN`.

### 6.3 End-to-End Call Chains

1. **API → Service → Database Flow (Catalogue):**
   `React Component (Home.jsx / pages.jsx)` → `useData(api.getProducts)` → `api.js:request('/api/products')` → `Vite proxy` → `catalog.py:get_products()` → `database.py:db_session()` → `sqlite3 SELECT * FROM products` → `catalog.py:_row_to_product()` → `ProductOut` JSON → `ProductGrid` / `ProductPage`.
2. **Image Storage & Display Flow:**
   `Static PNGs in backend/static/images/` → `seed.py:_banner_url() / _product_url()` stored in SQLite → returned in `image` field by `/api/slides`, `/api/categories`, `/api/products` → `<img src="/static/images/...">` → `Vite /static proxy` → `FastAPI StaticFiles('/static')` → rendered in `Hero`, `CategoryCard`, `ProductCard`, `ProductPage`, and `CartLines`.
3. **Error & Exception Flow:**
   - *Backend Validation/HTTP Error:* `NewsletterIn` fails regex → FastAPI returns `422` JSON (`detail[]`); `@fail.test` or missing product raises `HTTPException(400/404)` → FastAPI returns `detail` string; SQLite exception triggers `db_session()` `rollback()`.
   - *Frontend Handling:* `api.js:request()` parses `detail` and throws `Error(message)` → `useData` stores `error` and renders `<ErrorState retry={retry} />`, or `Newsletter` catches `err.message` and renders `.msg--error` in `#news-msg`.
