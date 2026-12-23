# 6. File Flow and Function-Level Documentation

## 6.1 Frontend File & Function Reference (`storefront-homepage/src/`)

| File | Function / Symbol | Inputs | Outputs / Side Effects | Calls / Called By |
|---|---|---|---|---|
| `main.jsx` | Module entry | — | Calls `applyTheme()`, sets `document.title`, mounts React tree | Calls `applyTheme`; mounts `HashRouter`, `StoreProvider`, `App` |
| `config/applyTheme.js` | `kebab(s)` | `string` | Kebab-case CSS key string | Called by `applyTheme()` |
| `config/applyTheme.js` | `applyTheme(t = theme)` | `theme` object | Writes `--*` CSS variables to `document.documentElement.style`, injects Google Fonts `<link>`, sets `<meta name="theme-color">` | Called by `main.jsx` |
| `services/api.js` | `once(key, load)` | `key: string`, `load: () => Promise` | Cached `Promise` from `cache` `Map` (deleted on catch) | Called by `api.getSlides`, `getCategories`, `getProducts` |
| `services/api.js` | `resolveMedia(item)` | `{ image?: string }` | Object with `BASE` prepended to relative `image` if `BASE` is set | Called by `api.getSlides`, `getCategories`, `getProducts` |
| `services/api.js` | `request(path, options)` | `path: string`, `RequestInit` | Parsed JSON, or throws `Error(message)` | Called by all `api.*` methods |
| `services/api.js` | `api.getSlides()`, `getCategories()`, `getProducts()`, `subscribe(email)` | `email` for `subscribe` | Promises for slides, categories, products, subscription response | Called by `Home.jsx`, `pages.jsx`, `Footer.jsx`, `overlays.jsx` |
| `services/catalog.js` | `money(n)` | `number` | Formatted INR currency string (`₹...`) | Called by `cards.jsx`, `overlays.jsx` |
| `services/catalog.js` | `discount(p)` | `product` | Rounded `%` off (`0` if not discounted) | Called by `onOffer()`, `cards.jsx` |
| `services/catalog.js` | `onOffer(p)` | `product` | `boolean` (`p.offerActive && discount(p) > 0`) | Called by `Home.jsx`, `pages.jsx` |
| `services/catalog.js` | `search(products, categories, q)` | `products[]`, `categories[]`, `q: string` | Filtered `products[]` matching all query words | Called by `SearchPage` (`pages.jsx`) |
| `services/catalog.js` | `setQty(cart, id, qty)` | `cart`, `id: string`, `qty: number` | New cart object (`<= 0` deletes, max `99`) | Called by `StoreProvider.add`, `StoreProvider.update` |
| `services/catalog.js` | `isEmail(v)` | `string` | `boolean` | Called by `Newsletter` (`Home.jsx`), `LoginForm` (`overlays.jsx`) |
| `state/useData.js` | `useData(load)` | `load: () => Promise` | `{ data, loading, error, retry }` | Calls `load()`; called by `Hero`, `Categories`, `Featured`, `Offers`, `Footer`, `Listing`, `ProductPage`, `CartLines` |
| `state/store.jsx` | `usePersisted(key, initial)` | `key: string`, `initial` | `[value, setValue]` synced with `localStorage` | Called by `StoreProvider` |
| `state/store.jsx` | `StoreProvider` / `useStore()` | `children` | Context with `cart`, `add(p)`, `update(id, qty)`, `count`, `wishlist`, `toggleWish(id)`, `user`, `login(email)`, `logout()`, `loginOpen`, `openLogin()`, `closeLogin()`, `cartOpen`, `setCartOpen`, `toast` | Calls `setQty`; consumed by `Header`, `BottomNav`, `ProductCard`, `ProductPage`, `WishlistPage`, `AccountPage`, `CartLines`, `LoginForm`, `Overlays` |
| `sections/Home.jsx` | `Hero()` | — | Renders carousel slides (`hero--banner` full-width link or text+img slide) + controls | Calls `useData(api.getSlides)` |
| `sections/Home.jsx` | `Categories({ title })` | `title?: string` | Renders `CategoryCard` grid | Calls `useData(api.getCategories)` |
| `sections/Home.jsx` | `Featured()` | — | Filters `p.featured` and renders `ProductGrid` | Calls `useData(api.getProducts)` |
| `sections/Home.jsx` | `Offers()` | — | Filters `onOffer`, renders up to 3 items | Calls `useData(api.getProducts)` |
| `sections/Home.jsx` | `Newsletter()` | — | Email form calling `api.subscribe(email)` | Calls `isEmail`, `api.subscribe` |
| `pages/pages.jsx` | `Listing({ title, filter, empty, header })` | filter fn & UI props | Shared filtered product listing page | Calls `useData(api.getProducts)`, `useData(api.getCategories)`; used by `ShopPage`, `OffersPage`, `CategoryPage`, `SearchPage`, `WishlistPage` |
| `pages/pages.jsx` | `ProductPage()` | Route `:id` | Finds product by `id` or `productCode` and renders details/features/specs | Calls `useData(api.getProducts)`, `useStore()` |

## 6.2 Backend File & Function Reference (`backend/app/`)

| File | Function / Symbol | Inputs | Outputs / Side Effects | Calls / Called By |
|---|---|---|---|---|
| `main.py` | `lifespan(_app)` | `FastAPI` | Calls `init_db()` and `seed_if_empty()` on startup | Registered on `FastAPI(..., lifespan=lifespan)` |
| `main.py` | `health_check()` | — | `{"status": "ok"}` | Endpoint `GET /api/health` |
| `database.py` | `get_db_path()` | — | `Path` from `STOREFRONT_DB_PATH` or `DEFAULT_DB_PATH` | Called by `get_connection()` |
| `database.py` | `get_connection()` | — | Configured `sqlite3.Connection` (`Row` factory, `foreign_keys = ON`) | Called by `db_session()` |
| `database.py` | `db_session()` | — | Context manager yielding connection; commits or rolls back and closes | Called by `init_db()`, `seed.py`, `catalog.py`, `newsletter.py` |
| `database.py` | `_existing_columns(conn, table)` | `conn`, `table: str` | `Set[str]` of column names | Called by `init_db()` |
| `database.py` | `init_db()` | — | Creates 4 tables + runs additive `ALTER TABLE` & `idx_products_code` | Calls `db_session()`, `_existing_columns()`; called by `lifespan()` |
| `excel_loader.py` | `_col_index(cell_ref)` | `str` (e.g. `"G2"`) | Zero-based column `int` | Called by `load_excel_products()` |
| `excel_loader.py` | `_parse_optional_float(value)` | `str` | `Optional[float]` | Called by `load_excel_products()` |
| `excel_loader.py` | `map_category_id(category_path, fallback)` | `str`, `str` | Category ID (`home-kitchen`, `baby-kids`, `health-care`, `beauty`, `food`) | Called by `_merged_products()` |
| `excel_loader.py` | `load_excel_products(excel_path)` | `Path` | `Dict[product_code, dict]` parsed from `.xlsx` | Called by `_merged_products()` |
| `seed.py` | `_banner_url(filename)`, `_product_url(filename)` | `str` | URL-encoded `/static/images/...` path | Used to build `SLIDES`, `CATEGORIES`, `PRODUCTS` |
| `seed.py` | `_merged_products()` | — | `list` of merged product dicts (base + Excel) | Calls `load_excel_products()`, `map_category_id()`; called by `sync_catalogue()` |
| `seed.py` | `sync_catalogue()` | — | Upserts slides, categories, products into SQLite | Calls `db_session()`, `_merged_products()`; called by `seed_if_empty()` |
| `seed.py` | `seed_if_empty()` | — | Delegates to `sync_catalogue()` | Called by `lifespan()` |
| `routes/catalog.py` | `_row_to_product(row)` | `sqlite3.Row` | `ProductOut` | Called by `get_products()`, `get_product()` |
| `routes/catalog.py` | `get_slides()` | — | `List[SlideOut]` | Endpoint `GET /api/slides` |
| `routes/catalog.py` | `get_categories()` | — | `List[CategoryOut]` | Endpoint `GET /api/categories` |
| `routes/catalog.py` | `get_products(category, featured, offer)` | Optional query filters | `List[ProductOut]` | Calls `db_session()`, `_row_to_product()`; endpoint `GET /api/products` |
| `routes/catalog.py` | `get_product(product_id)` | `product_id: str` | `ProductOut` or raises `404` | Calls `db_session()`, `_row_to_product()`; endpoint `GET /api/products/{product_id}` |
| `routes/newsletter.py` | `subscribe_newsletter(payload)` | `NewsletterIn` | `NewsletterOut` or raises `400` | Calls `db_session()`; endpoint `POST /api/newsletter/subscribe` |
| `models.py` | `NewsletterIn.validate_email(value)` | `str` | Lowercased email or raises `ValueError` | Invoked by Pydantic on `POST /api/newsletter/subscribe` |

## 6.3 End-to-End Flow Traces

### API → Service → Database Flow
`Home.jsx` / `pages.jsx` → `useData(api.getProducts)` → `api.js:request('/api/products')` → `Vite /api proxy` → `catalog.py:get_products()` → `database.py:db_session()` → `sqlite3 SELECT p.* FROM products p` → `catalog.py:_row_to_product()` → `ProductOut` JSON → `ProductGrid` / `ProductPage`.

### Image Storage & Display Flow
`backend/static/images/{banners,products}/*` → URLs generated by `seed.py` and stored in SQLite (`slides.image`, `categories.image`, `products.image`) → returned in JSON responses → `<img src="/static/images/...">` → `Vite /static proxy` → `FastAPI StaticFiles('/static')` → displayed in `Hero`, `CategoryCard`, `ProductCard`, `ProductPage`, and `CartLines`.

### Error & Exception Flow
- **Backend Validation (`422`):** `NewsletterIn.validate_email` raises `ValueError` → FastAPI returns `422` JSON (`detail[]`).
- **Backend Domain/Missing Errors (`400` / `404`):** `subscribe_newsletter` (`@fail.test`) raises `HTTPException(400)`; `get_product` (not found) raises `HTTPException(404)`.
- **Database Safety:** Any exception inside `db_session()` triggers `conn.rollback()` and closes the SQLite connection.
- **Frontend Handling:** `api.js:request()` parses `detail` and throws `Error(message)` → `useData` renders `<ErrorState retry={retry} />`, or `Newsletter` catches `err.message` and renders `.msg--error` inside `#news-msg`.
