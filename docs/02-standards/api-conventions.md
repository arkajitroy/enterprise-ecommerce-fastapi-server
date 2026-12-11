# API Conventions

## 1. Basics
- Base path `/api/v1`. Plural nouns, kebab-case. Actions that aren't CRUD use `POST /{id}/<verb>`.
- JSON `snake_case`. Money as **string** decimals. Timestamps ISO-8601 UTC (`2026-12-11T10:00:00Z`). IDs UUID.
- OpenAPI: every route has `summary`, `tags=[module]`, explicit `response_model`, documented error responses.

## 2. Headers

| Header | Direction | Use |
|---|---|---|
| `Authorization: Bearer <jwt>` | in | authenticated calls |
| `X-Request-ID` | in/out | generated if absent; returned always; logged; propagated to workers |
| `Idempotency-Key` | in | required on checkout confirm, payment intent/retry, refund initiation |
| `X-Cart-Token` | in/out | guest cart identification (opaque token returned when cart is created) |
| `X-RateLimit-Limit/Remaining/Reset`, `Retry-After` | out | rate limiting |

## 3. Envelope

Success (single): `{ "success": true, "data": { ... }, "meta": { "request_id": "..." } }`
Success (list): `{ "success": true, "data": [ ... ], "meta": { "request_id":"...", "page":1, "page_size":20, "total":100, "total_pages":5 } }`
Cursor list `meta`: `{ "next_cursor": "...", "has_more": true, "page_size": 20 }`
Error:
```json
{ "success": false,
  "error": { "code": "PRODUCT_NOT_FOUND", "message": "The requested product does not exist.", "details": null },
  "meta": { "request_id": "..." } }
```
Validation errors: `code: "VALIDATION_ERROR"`, `details: [{ "field": "price", "message": "...", "type": "..." }]`.
204 responses have no body.

## 4. Status codes
200 OK · 201 Created (+`Location`) · 202 Accepted (async work) · 204 No Content · 400 invalid business request · 401 unauthenticated · 403 forbidden · 404 not found (also for "not yours") · 409 conflict/state transition/idempotency · 422 validation · 429 rate limit · 500 · 502 upstream failure · 503 unavailable.

## 5. Pagination, filtering, sorting
- Offset: `?page=1&page_size=20` (max 100). Default sort documented per endpoint.
- Cursor (large/append-heavy lists: orders, movements, audit logs): `?cursor=...&page_size=...`.
- Sort: `sort_by` and `sort_order` validated against a **per-endpoint allowlist enum**. Filters likewise — never pass user strings into `ORDER BY` / column names.

## 6. Error code catalog
Each module appends its codes to its phase file. Base codes (Phase 01): `INTERNAL_ERROR, VALIDATION_ERROR, NOT_FOUND, UNAUTHENTICATED, FORBIDDEN, CONFLICT, RATE_LIMITED, IDEMPOTENCY_KEY_REQUIRED, IDEMPOTENCY_KEY_REUSED, REQUEST_IN_PROGRESS, UPSTREAM_ERROR, SERVICE_UNAVAILABLE, INVALID_STATE_TRANSITION`.

## 7. Authorization semantics
- Missing/invalid token → 401. Valid token, missing permission → 403. Resource owned by someone else → **404**.

## 8. Webhooks
`POST /api/v1/payments/webhooks/{provider}` · no auth header; signature verification on raw body · always `200` for duplicates / unknown-but-valid events · `400` for bad signature · never leak details.

## 9. Versioning & deprecation
Breaking change → new `/v2`. Additive changes allowed in `/v1`. Deprecated fields marked in OpenAPI and removed only in the next major.
