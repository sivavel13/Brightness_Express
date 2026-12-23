# Storefront Homepage (Brightness Express / EcoMart)

A responsive React + Vite e-commerce storefront application featuring promotional hero banners, category browsing, featured products, promotional offers, full product detail pages, multi-field search, a persistent shopping cart, and a wishlist with demo sign-in.

## Tech Stack

- **UI:** React (`^19.3.1`), React DOM (`^19.3.1`)
- **Routing:** React Router (`^7.18.8`, `HashRouter`)
- **Icons:** Lucide React (`^1.93.0`)
- **Build Tooling:** Vite (`^8.4.4`), `@vitejs/plugin-react` (`^6.3.1`), `vite-plugin-singlefile` (`^2.3.4`)

## Quick Start

```bash
npm install
npm run dev            # Start local dev server (default: http://localhost:5173/)
npm run build          # Production build output to dist/
npm run build:preview  # Self-contained single HTML build output to dist-preview/
npm run preview        # Preview the production build locally
```

## Project Structure

```text
storefront-homepage/
├── Banner Images/          # Source promotional banner PNGs
├── Product Details/        # Source product specifications (PDF & DOCX)
├── Product Images/         # Source product photography PNGs
├── docs/
│   └── PROJECT_DOCUMENTATION.md  # Detailed architecture, data & catalogue reference
├── index.html
├── package.json
├── vite.config.js          # Vite config + custom theme-breakpoints PostCSS plugin
└── src/
    ├── App.jsx             # Root layout and route definitions
    ├── main.jsx            # Theme initialization, title setup, HashRouter & StoreProvider
    ├── assets/             # Bundled hero banners and product PNGs
    ├── components/
    │   ├── Footer.jsx      # Footer columns (brand, nav, categories, policies, contact)
    │   ├── Header.jsx      # Announcement bar, sticky header, search, mobile drawer & bottom nav
    │   ├── cards.jsx       # ProductCard, ProductGrid, CategoryCard, Price
    │   ├── overlays.jsx    # Cart drawer (CartLines), demo LoginForm, toast region
    │   └── ui.jsx          # Reusable Button, IconButton, Section, Skeletons, Empty, ErrorState, Dialog
    ├── config/
    │   ├── applyTheme.js   # Converts theme.js into CSS custom properties and loads Google Fonts
    │   ├── site.js         # Brand name, currency, announcements, contact, nav, policy slugs
    │   └── theme.js        # Colors, typography, spacing, radii, shadows, button/card tokens, breakpoints
    ├── data/
    │   ├── art.js          # Theme-tinted SVG placeholder generator (used for Baylis & Harding fallback)
    │   └── mock.js         # 2 hero slides, 5 categories, and 14 products
    ├── pages/
    │   └── pages.jsx       # Page components for all routes
    ├── sections/
    │   └── Home.jsx        # Hero carousel, Categories, Featured, Offers, WhyUs, Newsletter
    ├── services/
    │   ├── api.js          # Simulated async API layer with in-memory caching
    │   └── catalog.js      # Pure business rules (currency formatting, discounts, search, cart qty, email)
    ├── state/
    │   ├── store.jsx       # React context for cart, wishlist, demo user (localStorage-backed) & UI state
    │   └── useData.js      # Generic async data-fetching hook with retry support
    └── styles/
        └── global.css      # Mobile-first CSS using theme variables and custom media queries
```

## Features

- **Hero Banner Carousel:** Supports full-bleed promotional banner images (`fullBanner: true`) as well as text-plus-artwork slides, with manual Previous/Next controls (no auto-rotation).
- **Catalogue & Categories:** 5 categories (`Home & Kitchen`, `Baby & Kids`, `Health & Personal Care`, `Beauty & Personal Care`, `Food & Beverages`) and 14 products.
- **Product Detail View (`/product/:id`):** Displays category breadcrumb link, brand, star rating, price and discount badge, short description, key features list, full description, and product specifications table.
- **Multi-Field Search (`/search?q=...`):** Matches all query words across product name, brand, category name, category path, description, and SEO keywords.
- **Cart & Wishlist:** Slide-over cart drawer and `/cart` page with quantity controls (`1`–`99`), subtotal calculation, and `localStorage` persistence; wishlist gated behind a demo email sign-in modal.
- **Accessible Responsive UI:** Skip-to-content link, keyboard-accessible native `<dialog>` modals, mobile bottom navigation bar, and reduced-motion support.

## Routes

| Route | View | Description |
|---|---|---|
| `/` | `HomePage` | Hero banner carousel, categories, featured products, offers, value props, newsletter |
| `/shop` | `ShopPage` | Full product listing (all 14 products) |
| `/offers` | `OffersPage` | Products where `offerActive` is `true` and `originalPrice > price` |
| `/categories` | `CategoriesPage` | All 5 categories |
| `/category/:id` | `CategoryPage` | Products filtered by category ID |
| `/product/:id` | `ProductPage` | Full product page with features and specifications |
| `/search` | `SearchPage` | Search results filtered by `?q=` query parameter |
| `/wishlist` | `WishlistPage` | Saved wishlist items (prompts sign-in if logged out) |
| `/account` | `AccountPage` | Demo sign-in / signed-in status and sign-out |
| `/cart` | `CartPage` | Full cart view (without checkout) |
| `/policy/:slug` | `PolicyPage` | Policy placeholders (`shipping`, `returns`, `privacy`, `terms`) |

## Where to Change Things

| Change | File |
|---|---|
| Colors, fonts, type sizes, spacing, buttons, cards, radius, shadows, breakpoints | `src/config/theme.js` |
| Brand name, announcements, contact, navigation, currency | `src/config/site.js` |
| Hero banners, categories, and product catalogue | `src/data/mock.js` |
| Backend calls (`getSlides`, `getCategories`, `getProducts`, `subscribe`) | `src/services/api.js` |
| Pricing, offer, search, and cart rules | `src/services/catalog.js` |

> **Note:** Restart the dev server after changing `breakpoints` in `src/config/theme.js`, as they are compiled into CSS by `vite.config.js`.

## Before Launch

- Replace placeholder brand/contact/policy text in `src/config/site.js` and `PolicyPage` (`src/pages/pages.jsx`), and confirm the "Why shop with us?" claims in `src/sections/Home.jsx`.
- Confirm product pricing and ratings in `src/data/mock.js` (sample INR values are currently used since source PDFs did not include prices or ratings).
- Add a product photo for **Baylis & Harding Royale Garden Manicure Gift Set** (currently uses placeholder SVG artwork) and confirm full product copy for **Nurofen Express 256mg Caplets** (currently populated from packaging text).
- Replace the simulated API in `src/services/api.js` and demo sign-in in `src/state/store.jsx` with real backend endpoints, server-side price recalculation, and checkout.
- Switch `HashRouter` to `BrowserRouter` in `src/main.jsx` (with server fallback routing) if clean URLs are desired.
- Self-host fonts if preferred instead of loading Poppins and Inter from Google Fonts in `src/config/applyTheme.js`.

For deeper technical details and the full catalogue inventory, see [docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md).
