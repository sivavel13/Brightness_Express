# 4. Database Documentation

**Database Engine:** SQLite (`d:\Brightness Express\backend\storefront.db`), opened with `PRAGMA foreign_keys = ON`.

## 4.1 Table Structures

### Table: `slides`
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

### Table: `categories`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `TEXT` | `PRIMARY KEY` | Category slug (`home-kitchen`, `baby-kids`, `health-care`, `beauty`, `food`) |
| `name` | `TEXT` | `NOT NULL` | Display name |
| `image` | `TEXT` | `NOT NULL` | Category thumbnail URL |
| `sort_order` | `INTEGER` | `NOT NULL DEFAULT 0` | Display ordering |

### Table: `products`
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

### Table: `newsletter_subscribers`
| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Subscriber record ID |
| `email` | `TEXT` | `NOT NULL UNIQUE` | Lowercased subscriber email |
| `created_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | UTC subscription timestamp |

## 4.2 Relationships & Indexes

- **One-to-Many:** `categories (1) ──< products (N)` via `products.category_id → categories.id` (`ON DELETE RESTRICT`).
- **Standalone Tables:** `slides` and `newsletter_subscribers`.
- **Indexes:**
  - Implicit primary key indexes on `slides(id)`, `categories(id)`, `products(id)`, `newsletter_subscribers(id)`.
  - Explicit unique index `idx_products_code` on `products(product_code)`.
  - Implicit unique index on `newsletter_subscribers(email)`.

## 4.3 ER Diagram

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

## 4.4 Sample SQL & Data Flow Between Tables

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
- `categories` is inserted/upserted before `products` because `PRAGMA foreign_keys = ON` enforces `products.category_id` → `categories.id`.
- `slides` maps to frontend routes (`/shop`, `/offers`), while `products` joins logically to `categories` for `/category/:id` and `GET /api/products?category=...` filtering.
