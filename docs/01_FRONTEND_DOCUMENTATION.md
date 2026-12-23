# 1. Frontend Documentation (`storefront-homepage`)

## 1.1 Project Folder Structure

```text
storefront-homepage/
├── Banner Images/                    # Source promotional banner PNGs
├── Product Details/                  # Source product specification documents (PDF & DOCX)
├── Product Images/                   # Source product photography PNGs & PDF
├── docs/
│   ├── FRONTEND_REQUIREMENTS.md      # Runtime & npm dependency summary
│   └── PROJECT_DOCUMENTATION.md      # Storefront reference doc
├── index.html                        # HTML shell mounting #root and /src/main.jsx
├── package.json                      # Dependencies & npm scripts (dev, build, build:preview, preview)
├── package-lock.json                 # Locked npm dependency tree
├── README.md                         # Storefront overview & setup guide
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

## 1.2 Application Architecture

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

## 1.3 Pages, Screens, and Components

### Routes (`src/App.jsx` & `src/pages/pages.jsx`)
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

### Reusable Components
- **`src/components/ui.jsx`:** `Button`, `IconButton`, `Section`, `Skeletons`, `Empty`, `ErrorState`, `Dialog` (native HTML `<dialog>` using `showModal()`/`close()`).
- **`src/components/cards.jsx`:** `Price`, `ProductCard`, `ProductGrid`, `CategoryCard`.
- **`src/components/Header.jsx`:** `AnnouncementBar`, `Logo` (renders `Brightness_Express_Logo.png` + `site.name`), `SearchForm`, `Header`, `BottomNav`.
- **`src/components/Footer.jsx`:** `Footer` (fetches `api.getCategories` and renders Quick links, Categories, Policies, Contact, and Copyright).
- **`src/components/overlays.jsx`:** `CartLines`, `LoginForm`, `Overlays`.

## 1.4 Login and Authentication Flow

> **Current Implementation Status:** Client-side demo sign-in only (no password, no JWT, and no backend user registration/auth endpoint).

1. **Trigger:** Clicking Account (`/account`), Wishlist (`/wishlist` while logged out), or the heart icon on any `ProductCard` / `ProductPage` when `user === null`.
2. **Pending Wishlist Capture (`store.jsx`):** When triggered from `toggleWish(id)` while logged out, `pending.current = id` saves the product ID and `setLoginOpen(true)` opens `<Dialog>` containing `<LoginForm />`.
3. **Validation (`LoginForm` in `overlays.jsx`):** Validates email syntax using `isEmail(email)`. Invalid input displays an inline error (`role="alert"`, `aria-invalid="true"`).
4. **Sign-In (`store.login(email)`):** Stores `{ email }` in `localStorage` under `'demoUser'`, closes the dialog, adds any `pending.current` ID to `'wishlist'`, and shows a 3-second toast (`"Signed in"` or `"Signed in and saved to wishlist"`).
5. **Sign-Out (`store.logout()`):** Sets `user` to `null` (which clears exposed `wishlist` via `user ? wishlist : []`) and triggers `"Signed out"`.

## 1.5 Product Listing and Details

- **Listings (`Home.jsx` & `pages.jsx`):**
  - `Featured` filters `products.filter((p) => p.featured)` (12 items).
  - `Offers` filters `products.filter(onOffer)` and displays up to 3 on the homepage (`list.slice(0, 3)`), or all active offers on `/offers`.
  - `ShopPage`, `CategoryPage`, `SearchPage`, and `WishlistPage` share `Listing`, handling loading skeletons, error retries, and empty states uniformly.
- **Detail View (`ProductPage` in `pages.jsx`):**
  - Loads `api.getProducts()` and finds the item matching `x.id === id || x.productCode?.toUpperCase() === id?.toUpperCase()`.
  - Displays `categoryPath` link (`/category/:categoryId`), `name`, `brand`, `rating`, `Price`, short `description`, `Add to cart` / `Add to wishlist` buttons, `features` (`<ul>`), `fullDescription` (`<p>` list), and `specifications` (`<dl className="specs">`).

## 1.6 Category Management

- Categories are stored in SQLite (`categories` table) and fetched once via `api.getCategories()`.
- Active categories: `home-kitchen` (`Home & Kitchen`), `baby-kids` (`Baby & Kids`), `health-care` (`Health & Personal Care`), `beauty` (`Beauty & Personal Care`), and `food` (`Food & Beverages`).
- Rendered in `Categories` (`HomePage` & `CategoriesPage`) and `Footer`; clicking any category routes to `/category/:id`.
- *(Admin category CRUD UI is not implemented in this build.)*

## 1.7 Cart and Checkout Flow

- **State & Persistence:** Cart state is an object `{ [productId]: quantity }` persisted in `localStorage` under `'cart'`.
- **Adding Items (`store.add(product)`):** Calls `setQty(cart, p.id, (cart[p.id] || 0) + 1)` and opens the right-hand cart drawer (`setCartOpen(true)`).
- **Quantity Rules (`catalog.js`):** `setQty(cart, id, qty)` removes items at `qty <= 0` and caps quantity at `99`.
- **Cart UI (`CartLines` in `overlays.jsx`):** Fetches `api.getProducts()`, filters items present in `cart`, renders line-item totals (`money(p.price * cart[p.id])`), `-` / `+` / `Trash2` controls, and computes `Subtotal`.
- **Checkout Status:** Checkout and order submission are **not implemented** (`CartPage` displays `"Checkout is not part of this build."`).

## 1.8 API Integration with Backend (`src/services/api.js`)

- Uses `fetch()` against `BASE` (`import.meta.env.VITE_API_BASE_URL ?? ''`).
- `once(key, load)` caches promises in an in-memory `Map` so `Hero`, `Categories`, `Featured`, `Offers`, `Footer`, and `Listing` share single network requests per resource; rejected promises evict their cache key so `retry()` works.
- `resolveMedia(item)` prefixes `BASE` onto leading-slash `image` paths when `VITE_API_BASE_URL` is configured.
- `request(path, options)` parses JSON, extracts FastAPI error details (`detail` string or Pydantic `detail[]` validation messages), and throws an `Error` on non-2xx responses.

## 1.9 Frontend Functions and Responsibilities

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

## 1.10 State Management

- **Global App State (`StoreProvider`):** Holds `cart` (`localStorage`), `wishlist` (`localStorage`), `user` (`localStorage`), `cartOpen`, `loginOpen`, and `toast` (3s timeout).
- **Server/Catalogue State (`useData` + `api.js` `cache`):** Catalogue data is fetched once per session via `once()` and held in component state by `useData`.
- **Local Form/UI State:** Controlled inputs and ephemeral status flags (`status` in `Newsletter`, `error` in `LoginForm`, slide index `i` in `Hero`, `menu`/`searching` in `Header`).

## 1.11 Form Validation and Error Handling

- **`SearchForm` (`Header.jsx`):** Prevents submission if `q.trim()` is empty.
- **`LoginForm` (`overlays.jsx`):** Validates via `isEmail(email)` before calling `login(email)`; clears error on input change; sets `aria-invalid` and renders `<p className="msg msg--error" role="alert">`.
- **`Newsletter` (`Home.jsx`):** Validates email client-side via `isEmail(email)`, sets `status.type = 'loading'` during `await api.subscribe(email)`, displays `"Thank you for subscribing."` on success, or catches API `Error` (`err.message`) and displays it in `#news-msg`.
- **Data Fetch Failures:** `useData` captures rejected promises and renders `<ErrorState retry={retry} />` with a `"Try again"` button.

## 1.12 Image Upload and Display Flow

> **Current Implementation Status:** Runtime image upload from the browser is **not implemented**. All product and banner images are static assets served by the backend under `/static/images/...`.

- **Hero Banners (`.hero--banner`):** Rendered inside `<Link className="hero__link"><img /></Link>` at `width: 100%; height: auto;` so wide banners scale without cropping.
- **Product / Category / Detail / Cart Images:** `.category img`, `.product__media img`, `.lines img`, and `.detail > img` use `aspect-ratio: 1; object-fit: contain; background: #fff;` with padding so tall bottles and wide packages never clip.
- **Logo:** `.logo__img` renders `src/assets/Brightness_Express_Logo.png` at `44×44` (`object-fit: cover`).

## 1.13 Environment Variables and Configuration

- **`VITE_API_BASE_URL`** (optional, `.env`): Blank (`''`) by default in development so requests go through Vite's proxy; set to the deployed FastAPI origin when frontend and backend are hosted separately.
- **`vite.config.js`:**
  - Proxies `/api` and `/static` to `http://127.0.0.1:8000` (`changeOrigin: true`) in both `server` and `preview` modes.
  - Runs custom PostCSS plugin `theme-breakpoints` replacing `@media (--mobile)`, `@media (--tablet)`, and `@media (--desktop)` from `src/config/theme.js`.
  - Sets `build.outDir` to `'dist-preview'` in `preview` mode (with `viteSingleFile()`) and `'dist'` otherwise.
