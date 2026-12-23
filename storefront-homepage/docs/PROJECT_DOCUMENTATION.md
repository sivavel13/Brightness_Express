# Project Documentation

This document provides the technical reference for the **Storefront Homepage** React + Vite application, covering its architecture, theming pipeline, state management, service layer, and complete product/banner catalogue.

---

## 1. Application Architecture & Boot Flow

1. **`index.html`** mounts `#root` and loads `/src/main.jsx` as an ES module.
2. **`src/main.jsx`**:
   - Calls `applyTheme()` from `src/config/applyTheme.js` to inject CSS custom properties (`--color-*`, `--text-*`, `--space-*`, `--radius-*`, `--shadow-*`, `--button-*`, `--card-*`, `--layout-*`, `--motion-*`, `--weight-*`, `--font-heading`, `--font-body`) onto `document.documentElement.style`, load Google Fonts (`Poppins` and `Inter`), and set `<meta name="theme-color">`.
   - Sets `document.title` to `site.name` from `src/config/site.js`.
   - Renders `<HashRouter><StoreProvider><App /></StoreProvider></HashRouter>`.
3. **`src/App.jsx`**:
   - Scrolls to top on `pathname` changes.
   - Renders a skip link (`#main`), `AnnouncementBar`, sticky `Header`, `<main>` route switch, `Footer`, mobile `BottomNav`, and `Overlays` (cart drawer, login modal, toast notification).

---

## 2. Styling & Breakpoint Compilation

- **`src/config/theme.js`** defines design tokens, including `breakpoints: { tablet: 768, desktop: 1024 }`.
- **`vite.config.js`** configures a custom PostCSS plugin (`theme-breakpoints`) that rewrites `@media (--mobile)`, `@media (--tablet)`, and `@media (--desktop)` in `src/styles/global.css` into pixel media queries:
  - `(--mobile)` -> `(max-width: 767.98px)`
  - `(--tablet)` -> `(min-width: 768px)`
  - `(--desktop)` -> `(min-width: 1024px)`
- **`src/styles/global.css`** uses a mobile-first layout:
  - **Mobile (`< 768px`):** Fixed bottom navigation bar (`.bottom-nav`), 2-column category/product grids, collapsible menu drawer.
  - **Tablet (`>= 768px`):** Hides `.bottom-nav`, switches category grid to 3 columns, `.detail` view to 2 columns, and footer to 3 columns.
  - **Desktop (`>= 1024px`):** Shows inline header nav, 5-column category row, 3-column product grid, 4-column "Why shop with us?" grid, and 5-column footer grid.
- **Image presentation:** Category cards, product cards, cart thumbnails, and detail page images use `object-fit: contain` on a `#fff` background so tall bottles and wide packages render without cropping. Full-bleed hero banner slides (`.hero--banner`) render at full width with `height: auto`.

---

## 3. State Management & Persistence (`src/state/`)

### `StoreProvider` (`src/state/store.jsx`)
Wraps the app and exposes `useStore()` with:

| Property / Method | Description |
|---|---|
| `cart` | Map of `{ [productId]: quantity }`, persisted in `localStorage` under key `'cart'` |
| `add(product)` | Increments item quantity by `1` (max `99`) and opens the cart drawer |
| `update(id, qty)` | Sets quantity via `setQty`; values `<= 0` remove the item |
| `count` | Total quantity of items in `cart` |
| `wishlist` | Array of product IDs persisted under `localStorage` key `'wishlist'`; returns `[]` when signed out |
| `toggleWish(id)` | Prompts demo sign-in modal if logged out (saving `id` to add on login); otherwise toggles `id` and displays a 3-second toast |
| `user`, `login(email)`, `logout()` | Demo user object `{ email }`, persisted under `localStorage` key `'demoUser'` |
| `cartOpen`, `setCartOpen` | Controls the slide-over cart `<Dialog>` |
| `loginOpen`, `openLogin()`, `closeLogin()` | Controls the sign-in `<Dialog>` |
| `toast` | Current toast message string or `null` |

### `useData(load)` (`src/state/useData.js`)
Manages `{ data, loading, error, retry }` state for async service calls, guarding against updates after unmount and supporting manual retries.

---

## 4. Services & Business Rules (`src/services/`)

### `api` (`src/services/api.js`)
All data fetches use an in-memory `Map` cache (`once(key, load)`) that clears the entry on rejection so retries work cleanly:
- `api.getSlides()` — Resolves `slides` after a 350 ms delay.
- `api.getCategories()` — Resolves `categories` after a 350 ms delay.
- `api.getProducts()` — Resolves `products` after a 350 ms delay.
- `api.subscribe(email)` — Simulates a 700 ms POST; throws an error if `email.endsWith('@fail.test')`.

### `catalog.js` (`src/services/catalog.js`)
Pure utility functions:
- `money(n)` — Formats currency using `site.currency` (`en-IN`, `INR`, `maximumFractionDigits: 0`).
- `discount(p)` — Returns rounded percentage off when `p.originalPrice > p.price`, otherwise `0`.
- `onOffer(p)` — Returns `true` when `p.offerActive` is truthy and `discount(p) > 0`.
- `search(products, categories, q)` — Splits `q` by whitespace and requires every word to match in `name`, `brand`, `categoryPath`, `description`, `keywords`, or the parent category `name`.
- `setQty(cart, id, qty)` — Deletes entry if `qty <= 0`, otherwise caps at `99`.
- `isEmail(v)` — Basic email format validation regex.

---

## 5. Catalogue Inventory (`src/data/mock.js`)

### Hero Slides (`slides`)
1. **Slide 1 (`fullBanner: true`, links to `/shop`):** `src/assets/EcoMart Everyday Essentials Sale.png`
2. **Slide 2 (`fullBanner: true`, links to `/offers`):** `src/assets/EcoMart Home and Baby Care Deals.png`

### Categories (`categories`)
| ID | Name | Thumbnail Source |
|---|---|---|
| `home-kitchen` | Home & Kitchen | `Bacofoil Non-Stick Baking Paper Box.png` |
| `baby-kids` | Baby & Kids | `Pampers Fresh & Clean Wipes Pack.png` |
| `health-care` | Health & Personal Care | `Elastoplast Water-Resistant Plasters Package.png` |
| `beauty` | Beauty & Personal Care | `Head & Shoulders Itchy Scalp Shampoo.png` |
| `food` | Food & Beverages | `Cadbury Brunch Crunchy Peanut Bars.png` |

### Products (`products` — 14 total)
| ID | Product Name | Brand | Category | Featured | On Offer | Image Asset |
|---|---|---|---|---|---|---|
| `elastoplast-water-resistant-plasters` | Elastoplast Water Resistant Plasters – 40 Pieces | Elastoplast | `health-care` | Yes | Yes | `Elastoplast Water-Resistant Plasters Package.png` |
| `duck-fresh-discs-marine-wave` | Duck Fresh Discs Toilet Cleaner – Marine Wave Starter Kit | Duck (SC Johnson) | `home-kitchen` | Yes | Yes | `Duck Marine Wave Toilet Cleaner Kit.png` |
| `pampers-fresh-clean-wipes` | Pampers Fresh & Clean Baby Wipes – 52 Wipes Pack | Pampers | `baby-kids` | Yes | Yes | `Pampers Fresh & Clean Wipes Pack.png` |
| `another-thing-transparent-hair-claws` | & Another Thing Transparent Hair Claw Clips – 3 Pack | & Another Thing | `beauty` | Yes | No | `Clear Hair Claws 3-Pack.png` |
| `another-thing-thick-bobbles` | & Another Thing Thick Bobbles – Beige Hair Ties (15 Pack) | & Another Thing | `beauty` | No | No | `Thick Bobbles Hair Accessory Pack.png` |
| `head-and-shoulders-itchy-scalp` | Head & Shoulders Itchy Scalp Anti-Dandruff Shampoo | Head & Shoulders | `beauty` | Yes | Yes | `Head & Shoulders Itchy Scalp Shampoo.png` |
| `cadbury-brunch-crunchy-peanuts` | Cadbury Brunch Crunchy Peanuts Cereal Bars – 4 Pack | Cadbury | `food` | Yes | No | `Cadbury Brunch Crunchy Peanut Bars.png` |
| `bacofoil-non-stick-baking-paper` | Bacofoil Non-Stick Baking Paper – 10 Metre Roll | Bacofoil | `home-kitchen` | No | No | `Bacofoil Non-Stick Baking Paper Box.png` |
| `andrex-complete-clean-toilet-rolls` | Andrex Complete Clean Toilet Rolls – 4 Pack | Andrex | `home-kitchen` | Yes | Yes | `Andrex Complete Clean Toilet Rolls (3).png` |
| `baylis-harding-royale-garden-manicure-set` | Baylis & Harding Royale Garden Rose, Poppy & Vanilla Manicure Gift Set | Baylis & Harding | `beauty` | Yes | Yes | Placeholder SVG (`art('jar', tints.amber)`) |
| `costa-creamy-cappuccino` | Costa Coffee Barista Creations Creamy Cappuccino – 6 Sachets | Costa Coffee | `food` | Yes | Yes | `Costa Creamy Cappuccino Box Product Shot (3).png` |
| `dermav10-salon-fashion-4-5` | Dermav10 Salon Fashion Permanent Hair Colour – 4.5 Deep Golden Brown | Dermav10 | `beauty` | Yes | No | `Dermav10 Salon Fashion Hair Colour Box.png` |
| `lynx-cherry-spritz-body-spray` | Lynx Fine Fragrance Collection Cherry Spritz Deodorant Body Spray | Lynx | `beauty` | Yes | Yes | `Lynx Cherry Spritz Deodorant Can.png` |
| `nurofen-express-256mg-caplets` | Nurofen Express 256mg Caplets – 12 Caplets | Nurofen | `health-care` | Yes | No | `Nurofen Express Pain Relief Packaging.png` |
