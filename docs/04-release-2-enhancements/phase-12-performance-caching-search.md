# Phase 12 — Performance, Caching & Search

> **Release:** 2 · **Depends on:** 11 · **Independent of:** 13–15 · **Size:** L
> **Rule:** measure first. Every optimization below must cite a measured baseline from `docs/deployment/load-baseline.md` and show a before/after number.

## 1. Goal
Reduce latency and database load on read-heavy paths and deliver a proper search experience.

## 2. Scope
**In:** Redis caching layer with explicit invalidation, query optimization & index review, N+1 elimination, ETag/conditional GET for catalog, permission caching, `search` module (index table, suggestions, trending, facets), related products & basic recommendations.
**Out:** OpenSearch/Elasticsearch (only if Phase 12 measurements prove PostgreSQL insufficient → new ADR), CDN edge caching (→15).

## 3. Work packages

### P12-WP1 — Profiling baseline
- [ ] Enable `pg_stat_statements` in compose; capture top queries by total time under load; add `EXPLAIN (ANALYZE, BUFFERS)` findings to `docs/development/performance-notes.md`
- [ ] Fix N+1s (selectinload/joinedload review), add missing/composite/partial indexes (each with the query that justifies it)

### P12-WP2 — Cache infrastructure
- [ ] `infrastructure/cache/` : typed `Cache` port, Redis adapter (JSON/msgpack), key builder in `keys.py` (`ecom:{env}:{module}:{entity}:{id}:v{schema}`), TTL policy, stampede protection (single-flight lock / early refresh), metrics (hit/miss)
- [ ] Cache decorator **only at application layer** via ports (`ProductCache`, `CategoryTreeCache`) — no caching inside repositories
- **Never cache:** inventory availability used for reservation, payment state, cart totals, authorization decisions longer than 60 s.

### P12-WP3 — What to cache (each with invalidation)

| Data | TTL | Invalidated by |
|---|---|---|
| Product detail (public) | 5 min | `ProductPublished/Updated/Archived`, `PriceChanged`, media events |
| Category tree | 10 min | any category write |
| Brand list | 10 min | brand write |
| Product listing first pages (no search) | 60 s | product events (coarse version key bump) |
| Role→permissions | 60 s | role/permission change |
| Rating summaries | 5 min | `ReviewModerated` |
| Shipping methods/zones | 10 min | shipping config write |

- [ ] Add ETag + `Cache-Control` on public catalog GETs; `304` support

### P12-WP4 — Search module (Lite)
- [ ] `product_search_index` table (denormalized: name, brand, categories path, attributes text, tsvector, min_price, in_stock, rating_avg, popularity score, status) populated by event handlers + backfill command `scripts/reindex_search.py`
- [ ] `SearchIndex` port with `PostgresSearchIndex` adapter (FTS + trigram + weights) — swap-ready for OpenSearch
- [ ] Routes: `GET /search/products` (filters, facets: brand/category/price buckets/attributes, sort relevance/price/rating/newest), `GET /search/suggestions` (prefix/trigram, ≤ 8, cached), `GET /search/trending` (from `search_queries` counters, privacy-safe aggregation)
- [ ] Search analytics: log queries + zero-result queries (aggregated, no PII)
- [ ] Switch `GET /products?search=` to delegate to `SearchContract` (keep behaviour)

### P12-WP5 — Related & recommended
- [ ] `GET /products/{id}/related`: same category/brand/attribute similarity + co-purchase counts (nightly job computing top-N from `order_items`), cached
- [ ] `popularity` sort becomes real (orders count last 30 days, nightly)

### P12-WP6 — Re-test & document
- [ ] Re-run load tests; record deltas; update `load-baseline.md`; keep cache-off feature flag (`CACHE_ENABLED`) and test both modes in CI

## 4. Definition of Done
Targets met with evidence (e.g. product detail p95 −50%, DB CPU at 50 RPS −40%) · invalidation tests prove no stale reads after writes · cache flag off still passes the full suite · `make check` green.

## 5. Open questions
_(agent appends here)_
