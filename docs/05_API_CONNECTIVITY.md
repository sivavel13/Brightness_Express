# 5. API Connectivity

## 5.1 Frontend-to-Backend Architecture

```mermaid
flowchart LR
    B["React App in Browser\n(http://localhost:5173)"] -->|"fetch /api/* & /static/*"| V["Vite Dev Server Proxy\n(vite.config.js)"]
    V -->|"Forward /api & /static"| F["FastAPI + Uvicorn\n(http://127.0.0.1:8000)"]
    F -->|"db_session()"| DB[("SQLite\nstorefront.db")]
    F -->|"/static mount"| ST["Static Files\n(backend/static/images)"]
    X["All_Products_Ecommerce_Price_List.xlsx"] -->|"Startup sync_catalogue()"| F
```

## 5.2 API Request and Response Formats

### `GET /api/health`
- **Response (`200 OK`):**
  ```json
  { "status": "ok" }
  ```

### `GET /api/slides`
- **Response (`200 OK`):**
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

### `GET /api/categories`
- **Response (`200 OK`):**
  ```json
  [
    {
      "id": "home-kitchen",
      "name": "Home & Kitchen",
      "image": "/static/images/products/Bacofoil%20Non-Stick%20Baking%20Paper%20Box.png"
    }
  ]
  ```

### `GET /api/products` & `GET /api/products/{product_id}`
- **Optional Query Params on `/api/products`:** `category` (ID or name), `featured` (`true`/`false`), `offer` (`true`/`false`).
- **Response (`200 OK`, or `404 Not Found` on unknown `{product_id}`):**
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

### `POST /api/newsletter/subscribe`
- **Request Body:**
  ```json
  { "email": "shopper@example.com" }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "ok": true,
    "email": "shopper@example.com",
    "message": "Thank you for subscribing.",
    "alreadySubscribed": false
  }
  ```
- **Error Responses:**
  - `400 Bad Request` (`@fail.test`): `{ "detail": "We could not subscribe you. Please try again." }`
  - `422 Unprocessable Entity` (invalid email): `{ "detail": [{ "msg": "Value error, Enter a valid email address, like name@example.com.", ... }] }`

## 5.3 HTTP Methods, JWT, Validation, Response Handling & CORS

- **HTTP Methods Used:** `GET` (`/api/health`, `/api/slides`, `/api/categories`, `/api/products`, `/api/products/{product_id}`, `/static/...`), `POST` (`/api/newsletter/subscribe`), and `HEAD` (used by `check_endpoints.py` for `/static/images/...`).
- **JWT Authentication:** Not implemented in the current build (no token headers are issued or verified).
- **Request Validation:**
  - Frontend: `isEmail()` in `src/services/catalog.js` validates `LoginForm` and `Newsletter` before submitting.
  - Backend: Pydantic `NewsletterIn.validate_email` enforces email syntax and normalization; FastAPI validates query parameter types.
- **Response Handling (`src/services/api.js`):**
  - `request()` parses JSON via `res.json().catch(() => null)`, checks `res.ok`, normalizes string or array `detail` into an `Error(message)`, and returns parsed data.
  - `once()` caches resolved promises in memory and clears rejected keys so `useData().retry()` can re-attempt failed requests.
- **CORS Configuration (`backend/app/main.py`):**
  - `CORSMiddleware` allows `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:4173`, and `http://127.0.0.1:4173` with `allow_credentials=True`, `allow_methods=["*"]`, and `allow_headers=["*"]`.
