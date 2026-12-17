# Storefront homepage (React + Vite)

    npm install
    npm run dev            # local development
    npm run build          # production build in dist/
    npm run build:preview  # single self-contained HTML in dist-preview/

## Where to change things
| Change | File |
|---|---|
| Colours, fonts, type sizes, spacing, buttons, cards, radius, shadows, breakpoints | `src/config/theme.js` |
| Brand name, announcements, contact, navigation, currency | `src/config/site.js` |
| Backend calls (slides, categories, products, newsletter) | `src/services/api.js` |
| Pricing, offer, search and cart rules | `src/services/catalog.js` |

Restart the dev server after changing breakpoints. Components read theme values only through CSS variables.

## Structure
    config/     theme, brand content
    services/   data access and business rules (no UI)
    state/      cart, wishlist, demo sign-in, loading hook
    components/ buttons, dialogs, cards, header, footer, drawers
    sections/   homepage sections
    pages/      routes

## Before launch
- Replace sample data (`src/data/`) and placeholder art with real products and photos (WebP/AVIF, with `srcset`).
- Replace the demo sign-in in `state/store.jsx` with real authentication; store the wishlist and cart server-side.
- The newsletter call is a stub (an address ending `@fail.test` simulates an error).
- Checkout is not included. Recalculate prices on the server.
- Write the four policy pages; confirm the announcement and "Why shop with us" claims.
- `HashRouter` lets the preview open from a file. Switch to `BrowserRouter` (with a server fallback) for clean URLs.
- Fonts load from Google Fonts; self-host them if you prefer.
