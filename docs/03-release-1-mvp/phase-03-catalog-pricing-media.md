# Phase 03 — Catalog, Pricing & Media

> **Release:** MVP · **Depends on:** 02 · **Unlocks:** 04, 05 · **Size:** XL (split into three sub-streams)
> Read first: `05-domain-map.md` (catalog, pricing, media), `04-database-conventions.md` §1–3.

## 1. Goal
Admin can create products with variants, attributes, categories, brands, images and prices; customers can browse, filter, sort and full-text search the catalog.

## 2. Scope
**In:** products, variants, attributes, specs, brands, hierarchical categories, product↔category mapping, slugs, publish/archive lifecycle, featured flag, media upload (presigned + direct) and attachment, base/sale price + price history, public listing with filters/sorting/pagination and PostgreSQL full-text search.
**Out:** related products & recommendations (→12), price lists/regional/customer pricing (→13), image transformations/CDN (→15), videos beyond URL registration (stored as media of type VIDEO, no transcoding), search module & suggestions (→12), tax rates (→06).

## 3. Prerequisites
Phase 02 DoD. MinIO running in compose.

## 4. Work packages

### Stream A — Catalog (Lite)
**P03-WP1 — Models & migration**
- [ ] Tables: `brands, categories (parent_id, path/ltree-like materialized `path` TEXT, depth, sort_order), products, product_variants, product_attributes, product_attribute_values, product_categories, product_media`
- [ ] Product: `name, slug UNIQUE, description, status DRAFT|ACTIVE|ARCHIVED, brand_id, is_featured, specs JSONB, search_vector (generated tsvector, GIN), version, deleted_at`
- [ ] Variant: `product_id, sku UNIQUE, name, attributes JSONB (e.g. {"size":"M","color":"Red"}), weight_grams, barcode, status, deleted_at`
- [ ] Constraints: unique `(product_id, attribute-combination hash)`; `slug` unique among non-deleted
- [ ] Extensions: `pg_trgm`, `unaccent` in migration
- **Accept:** migration up/down; constraint tests.

**P03-WP2 — Brands & categories use cases**
- [ ] CRUD + archive; slug generation (unique, collision suffix); category tree reads (`GET /categories/tree`), cycle prevention, depth limit 5, move subtree updates `path`
- [ ] Archive category with active products → 409 unless `reassign_to` provided
- **Accept:** tree/move/cycle unit tests.

**P03-WP3 — Product & variant use cases**
- [ ] Create/update/archive product; create/update/archive variant (SKU rules: uppercase, `[A-Z0-9-]`, ≤ 64); `publish`/`unpublish` (a product can be ACTIVE only if ≥1 active variant with a price and ≥1 category)
- [ ] Attribute definitions (size, colour…) and values; variant attribute combination uniqueness
- [ ] Optimistic concurrency via `version` on PATCH (`If-Match`/body version → 409 `VERSION_CONFLICT`)
- [ ] Events: `ProductPublished`, `ProductArchived`, `VariantArchived`
- **Accept:** lifecycle tests.

**P03-WP4 — Listing, filtering, search**
- [ ] `GET /products` filters: `category_id` (includes descendants), `brand_id`, `min_price`, `max_price`, `in_stock`, `search`, `is_featured`, `status` (admin only); sort allowlist: `created_at, price, name, popularity(=created_at placeholder)`
- [ ] `search` = FTS (`websearch_to_tsquery`) ranked + trigram fallback on name
- [ ] Offset pagination default; cursor option for `created_at`
- [ ] `in_stock` via `InventoryContract` read (stubbed returning `True` until Phase 04 — **mark TODO(P04)**)
- [ ] `GET /products/slug/{slug}` for storefront
- **Accept:** query-plan sanity test (uses GIN index) on seeded data; filter combination tests.

### Stream B — Pricing (Lite)
**P03-WP5 — Pricing basics**
- [ ] Tables `product_prices (variant_id UNIQUE, currency, base_price, sale_price NULL, sale_starts_at, sale_ends_at)`, `price_history` (append-only)
- [ ] `PricingContract`: `get_effective_prices(variant_ids, currency, at) -> dict[UUID, EffectivePrice]`; `PriceWriter.set_price(variant_id, ...)`
- [ ] Rules: `sale_price < base_price`; sale window validity; price > 0; currency must equal store currency (MVP); every change writes history with actor
- [ ] Routes: `PUT /admin/pricing/variants/{variant_id}`, `GET /admin/pricing/variants/{variant_id}/history`
- [ ] Catalog variant create/update accepts optional initial price and calls `PriceWriter` **in the same UoW**
- [ ] Event `PriceChanged`
- **Accept:** effective price tests across sale window boundaries using `FakeClock`.

### Stream C — Media (Lite)
**P03-WP6 — Storage adapter & media**
- [ ] `infrastructure/storage/s3_storage.py` implementing `ObjectStorage` port (put, presign upload/download, head, delete); `InMemoryStorage` for tests
- [ ] `media_assets(id, owner_type, owner_id NULL, storage_key, content_type, size_bytes, width, height, checksum, status PENDING|READY|REJECTED, uploaded_by)`
- [ ] Use cases: request presigned upload (validates declared type/size), **confirm upload** (server `head`s object, verifies size/type, sniffs magic bytes/Pillow for images → READY), direct upload (≤ 5 MB admin), delete (deletes object + record, permission check), get metadata
- [ ] Attach/detach/reorder media on products and variants (`POST/DELETE /products/{id}/media`, `PUT /products/{id}/media/order`); one primary image
- [ ] `MediaContract.resolve_urls(asset_ids)` returns public/CDN URLs (`MEDIA_PUBLIC_BASE_URL`)
- **Accept:** rejects wrong MIME/oversize/spoofed extension; orphan cleanup job stub (executed in P08).

**P03-WP7 — Seed & docs**
- [ ] `scripts/seed_demo_data.py` (categories, brands, 30 products with variants & prices) — idempotent
- [ ] Update route inventory statuses

## 5. API endpoints

| Method | Path | Permission | Notes |
|---|---|---|---|
| GET | `/products` | public | filters/sort/search |
| POST | `/products` | `products:create` | |
| GET | `/products/{product_id}` | public (non-active → `products:read`) | includes variants, media, brand, categories, `in_stock` |
| GET | `/products/slug/{slug}` | public | |
| PATCH | `/products/{product_id}` | `products:update` | version check |
| DELETE | `/products/{product_id}` | `products:delete` | archive (soft) |
| POST | `/products/{product_id}/publish` · `/unpublish` | `products:update` | |
| GET/POST | `/products/{product_id}/variants` | public / `products:create` | |
| PATCH/DELETE | `/products/{product_id}/variants/{variant_id}` | `products:update` / `products:delete` | |
| POST/DELETE | `/products/{product_id}/media` (+`/{media_id}`) · PUT `/media/order` | `products:update` | |
| GET/POST | `/categories` · GET `/categories/tree` | public / `categories:create` | |
| GET/PATCH/DELETE | `/categories/{id}` | public / `categories:update` / `categories:delete` | |
| GET | `/categories/{id}/products` | public | |
| GET/POST | `/brands` | public / `brands:create` | |
| GET/PATCH/DELETE | `/brands/{id}` | public / `brands:update` / `brands:delete` | |
| POST | `/media/uploads` | `media:upload` | direct |
| POST | `/media/presigned-urls` | `media:upload` | |
| POST | `/media/{id}/confirm` | `media:upload` | |
| GET/DELETE | `/media/{id}` | `media:read` / `media:delete` | |
| PUT | `/admin/pricing/variants/{variant_id}` | `pricing:update` | |
| GET | `/admin/pricing/variants/{variant_id}/history` | `pricing:read` | |

`GET /products/{id}/reviews` → Phase 09. `GET /products/{id}/related` → Phase 12.

## 6. Business rules
- Only ACTIVE, non-deleted products/variants are visible publicly. Archived products stay resolvable by ID for historical orders (admin and internal contracts).
- A product with no active priced variant cannot be published.
- Slugs are immutable after publish unless explicitly regenerated (keep redirect table → R2).
- SKU globally unique including archived (never reused).
- Price display uses `PricingContract`; catalog does not store prices.

## 7. Events
`ProductPublished, ProductArchived, VariantArchived, PriceChanged, MediaUploaded, MediaDeleted`.

## 8. Error codes
`PRODUCT_NOT_FOUND, VARIANT_NOT_FOUND, SKU_ALREADY_EXISTS, SLUG_ALREADY_EXISTS, CATEGORY_NOT_FOUND, CATEGORY_CYCLE, CATEGORY_HAS_PRODUCTS, BRAND_NOT_FOUND, PRODUCT_NOT_PUBLISHABLE, VERSION_CONFLICT, INVALID_PRICE, MEDIA_NOT_FOUND, MEDIA_INVALID_TYPE, MEDIA_TOO_LARGE, MEDIA_NOT_READY`.

## 9. Tests required
Unit: slug/SKU rules, publish rules, price windows, category move/cycle. Integration: FTS & trigram queries, descendants filter, unique constraints, storage adapter against MinIO (marker `integration`). API: every route incl. 403 for customers on admin routes. Contract: S3 adapter (moto/MinIO).

## 10. Definition of Done
Admin creates a full product (brand, category, 2 variants, prices, image) and the public API lists/searches/filters it · all WPs ticked · seed script works · `make check` green · route inventory updated.

## 11. Open questions
_(agent appends here)_
