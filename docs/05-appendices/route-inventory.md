# Route Inventory

Every endpoint from the original draft plus architect additions (marked **+**). Base path `/api/v1` unless noted. Tick the box when implemented **and** tested. `Auth`: P = public, U = authenticated user, O = owner, perm = permission code.

## System (no prefix)
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/health/live` | 01 | P |
| ☐ | GET | `/health/ready` | 01 | P |
| ☐ | GET | `/health/startup` | 01 | P |
| ☐ | GET | `/metrics` | 11 | network-restricted |

## Auth — `identity`
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/auth/register` | 02 | P |
| ☐ | POST | `/auth/login` | 02 | P |
| ☐ | POST | `/auth/refresh` | 02 | refresh token |
| ☐ | POST | `/auth/logout` | 02 | U |
| ☐ | POST | `/auth/logout-all` | 02 | U |
| ☐ | GET | `/auth/me` | 02 | U |
| ☐ | POST | `/auth/verify-email` | 02 | token |
| ☐ | POST | `/auth/resend-verification` | 02 | P (rate-limited) |
| ☐ | POST | `/auth/forgot-password` | 02 | P |
| ☐ | POST | `/auth/reset-password` | 02 | token |
| ☐ | POST | `/auth/change-password` | 02 | U |
| ☐ | GET | `/auth/sessions` | 02 | U |
| ☐ | DELETE | `/auth/sessions/{session_id}` | 02 | O |
| ☐ | POST | `/auth/mfa/enable` | 14 | U |
| ☐ | POST | `/auth/mfa/verify` | 14 | U |
| ☐ | POST | `/auth/mfa/disable` | 14 | U |
| ☐ | GET | `/auth/oauth/{provider}/login` · `/callback` **+** | 14 | P |
| ☐ | POST | `/auth/phone/verify-request` · `/verify` **+** | 14 | U |
| ☐ | GET | `/auth/login-history` **+** | 14 | U |

## Customers
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/customers/me` | 02 | U |
| ☐ | PATCH | `/customers/me` | 02 | U |
| ☐ | DELETE | `/customers/me` | 02 | U (request deletion) |
| ☐ | GET | `/customers/me/addresses` | 02 | U |
| ☐ | POST | `/customers/me/addresses` | 02 | U |
| ☐ | GET | `/customers/me/addresses/{address_id}` | 02 | O |
| ☐ | PATCH | `/customers/me/addresses/{address_id}` | 02 | O |
| ☐ | DELETE | `/customers/me/addresses/{address_id}` | 02 | O |
| ☐ | PATCH | `/customers/me/addresses/{address_id}/default` | 02 | O |
| ☐ | GET | `/customers/me/preferences` | 02 | U |
| ☐ | PATCH | `/customers/me/preferences` | 02 | U |
| ☐ | GET/PATCH | `/customers/me/notification-preferences` **+** | 15 | U |

## Products — `catalog`
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/products` | 03 | P |
| ☐ | POST | `/products` | 03 | `products:create` |
| ☐ | GET | `/products/{product_id}` | 03 | P |
| ☐ | GET | `/products/slug/{slug}` **+** | 03 | P |
| ☐ | PATCH | `/products/{product_id}` | 03 | `products:update` |
| ☐ | DELETE | `/products/{product_id}` | 03 | `products:delete` |
| ☐ | POST | `/products/{product_id}/publish` · `/unpublish` **+** | 03 | `products:update` |
| ☐ | GET | `/products/{product_id}/variants` | 03 | P |
| ☐ | POST | `/products/{product_id}/variants` | 03 | `products:create` |
| ☐ | PATCH | `/products/{product_id}/variants/{variant_id}` | 03 | `products:update` |
| ☐ | DELETE | `/products/{product_id}/variants/{variant_id}` | 03 | `products:delete` |
| ☐ | POST/DELETE/PUT | `/products/{product_id}/media` (+`/{media_id}`, `/order`) **+** | 03 | `products:update` |
| ☐ | GET | `/products/{product_id}/reviews` | 09 | P |
| ☐ | GET | `/products/{product_id}/related` | 12 | P |

## Categories & Brands — `catalog`
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/categories` | 03 | P |
| ☐ | GET | `/categories/tree` **+** | 03 | P |
| ☐ | POST | `/categories` | 03 | `categories:create` |
| ☐ | GET | `/categories/{id}` | 03 | P |
| ☐ | PATCH | `/categories/{id}` | 03 | `categories:update` |
| ☐ | DELETE | `/categories/{id}` | 03 | `categories:delete` |
| ☐ | GET | `/categories/{id}/products` | 03 | P |
| ☐ | GET | `/brands` | 03 | P |
| ☐ | POST | `/brands` | 03 | `brands:create` |
| ☐ | GET | `/brands/{id}` | 03 | P |
| ☐ | PATCH | `/brands/{id}` | 03 | `brands:update` |
| ☐ | DELETE | `/brands/{id}` | 03 | `brands:delete` |

## Media
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/media/uploads` | 03 | `media:upload` |
| ☐ | POST | `/media/presigned-urls` | 03 | `media:upload` |
| ☐ | POST | `/media/{id}/confirm` **+** | 03 | `media:upload` |
| ☐ | GET | `/media/{id}` | 03 | `media:read` |
| ☐ | DELETE | `/media/{id}` | 03 | `media:delete` |

## Pricing
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | PUT | `/admin/pricing/variants/{variant_id}` **+** | 03 | `pricing:update` |
| ☐ | GET | `/admin/pricing/variants/{variant_id}/history` **+** | 03 | `pricing:read` |
| ☐ | CRUD | `/admin/pricing/price-lists` **+** | 13 | `pricing:manage` |
| ☐ | CRUD | `/admin/pricing/tax-rates` **+** | 06 | `pricing:manage` |

## Inventory
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/inventory/items` | 04 | `inventory:read` |
| ☐ | GET | `/inventory/items/{variant_id}` | 04 | `inventory:read` |
| ☐ | POST | `/inventory/adjustments` | 04 | `inventory:adjust` |
| ☐ | GET | `/inventory/movements` | 04 | `inventory:read` |
| ☐ | GET | `/inventory/reservations` | 04 | `inventory:read` |
| ☐ | GET | `/inventory/warehouses` | 04 | `inventory:read` |
| ☐ | POST | `/inventory/warehouses` | 04 | `inventory:manage_warehouses` |
| ☐ | GET | `/inventory/warehouses/{id}` | 04 | `inventory:read` |
| ☐ | PATCH | `/inventory/warehouses/{id}` | 04 | `inventory:manage_warehouses` |
| ☐ | GET | `/inventory/low-stock` | 04 | `inventory:read` |
| ☐ | POST | `/inventory/transfers` | 04 | `inventory:transfer` |

## Cart
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/cart` | 05 | U or cart token |
| ☐ | POST | `/cart/items` | 05 | U or token |
| ☐ | PATCH | `/cart/items/{item_id}` | 05 | U or token |
| ☐ | DELETE | `/cart/items/{item_id}` | 05 | U or token |
| ☐ | DELETE | `/cart/items` | 05 | U or token |
| ☐ | POST | `/cart/coupons` | 05 | U or token |
| ☐ | DELETE | `/cart/coupons/{coupon_code}` | 05 | U or token |
| ☐ | POST | `/cart/merge` | 05 | U + guest token |

## Promotions
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/promotions` | 05 | P |
| ☐ | GET | `/promotions/{id}` | 05 | P |
| ☐ | POST | `/promotions` | 05 | `promotions:create` |
| ☐ | PATCH | `/promotions/{id}` | 05 | `promotions:update` |
| ☐ | DELETE | `/promotions/{id}` | 05 | `promotions:delete` |
| ☐ | POST | `/promotions/validate-coupon` | 05 | P (rate-limited) |
| ☐ | GET | `/promotions/available-coupons` | 05 | U |
| ☐ | GET/POST/PATCH | `/promotions/{id}/coupons` **+** | 05 | `promotions:*` |

## Checkout
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/checkout/sessions` | 06 | U (verified) |
| ☐ | GET | `/checkout/sessions/{session_id}` | 06 | O |
| ☐ | PATCH | `/checkout/sessions/{session_id}/address` | 06 | O |
| ☐ | PATCH | `/checkout/sessions/{session_id}/shipping` | 06 | O |
| ☐ | POST | `/checkout/sessions/{session_id}/validate` | 06 | O |
| ☐ | POST | `/checkout/sessions/{session_id}/confirm` | 06 | O + Idempotency-Key |
| ☐ | DELETE | `/checkout/sessions/{session_id}` | 06 | O |

## Orders
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/orders` | 06 | U |
| ~~POST~~ | ~~`/orders`~~ | **removed** — orders are created only by checkout confirm | — | — |
| ☐ | GET | `/orders/{order_id}` | 06 | O / `orders:read` |
| ☐ | POST | `/orders/{order_id}/cancel` | 06 | O / `orders:cancel` |
| ☐ | GET | `/orders/{order_id}/timeline` | 06 | O / `orders:read` |
| ☐ | GET | `/orders/{order_id}/tracking` | 07 | O / `orders:read` |
| ☐ | GET | `/orders/{order_id}/invoice` | 08 | O / `orders:read` |
| ☐ | GET | `/admin/orders` · `/admin/orders/{id}` **+** | 06 | `orders:read` |
| ☐ | POST | `/admin/orders/{id}/transition` · `/cancel` **+** | 06 | `orders:update` / `orders:cancel` |

## Payments
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/payments/intent` | 07 | O + Idempotency-Key |
| ☐ | GET | `/payments/{payment_id}` | 07 | O / `payments:read` |
| ☐ | POST | `/payments/{payment_id}/confirm` | 07 | O |
| ☐ | POST | `/payments/{payment_id}/retry` | 07 | O + Idempotency-Key |
| ☐ | POST | `/payments/webhooks/{provider}` | 07 | signature |
| ☐ | GET | `/payments/{payment_id}/transactions` | 07 | O / `payments:read` |

## Shipping
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/shipping/methods` | 07 | P |
| ☐ | POST | `/shipping/rates` | 07 | P |
| ☐ | GET | `/shipping/shipments/{id}` | 07 | O / `shipping:read` |
| ☐ | GET | `/shipping/shipments/{id}/tracking` | 07 | O / `shipping:read` |
| ☐ | POST | `/shipping/shipments/{id}/cancel` | 07 | `shipping:update` |
| ☐ | POST | `/shipping/webhooks/{provider}` | 15 | signature |
| ☐ | GET | `/admin/shipments` **+** | 07 | `shipping:read` |
| ☐ | POST | `/admin/shipments/{id}/ship` · `/deliver` · `/fail` **+** | 07 | `shipping:update` |
| ☐ | CRUD | `/admin/shipping/methods` · `/zones` · `/rates` **+** | 07 | `shipping:manage` |

## Reviews & Wishlist
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/reviews` | 09 | U |
| ☐ | GET | `/reviews/{id}` | 09 | P |
| ☐ | PATCH | `/reviews/{id}` | 09 | O |
| ☐ | DELETE | `/reviews/{id}` | 09 | O |
| ☐ | POST | `/reviews/{id}/report` | 09 | U |
| ☐ | GET | `/admin/reviews` · POST `/admin/reviews/{id}/approve\|reject\|hide` **+** | 09 | `reviews:moderate` |
| ☐ | GET | `/wishlist` | 09 | U |
| ☐ | POST | `/wishlist/items` | 09 | U |
| ☐ | DELETE | `/wishlist/items/{item_id}` | 09 | O |
| ☐ | POST | `/wishlist/items/{item_id}/move-to-cart` | 09 | O |

## Returns & Refunds
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | POST | `/returns` | 09 | U |
| ☐ | GET | `/returns` | 09 | U |
| ☐ | GET | `/returns/{id}` | 09 | O / `returns:read` |
| ☐ | POST | `/returns/{id}/cancel` | 09 | O |
| ☐ | GET | `/refunds` | 09 | U / `payments:read` |
| ☐ | GET | `/refunds/{id}` | 09 | O / `payments:read` |
| ☐ | GET | `/admin/returns` · `/admin/returns/{id}` **+** | 09 | `returns:read` |
| ☐ | POST | `/admin/returns/{id}/approve\|reject\|receive\|inspect\|complete` **+** | 09 | `returns:manage` |
| ☐ | POST | `/admin/refunds` **+** | 09 | `orders:refund` + Idempotency-Key |

## Search
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET | `/search/products` | 12 | P |
| ☐ | GET | `/search/suggestions` | 12 | P (rate-limited) |
| ☐ | GET | `/search/trending` | 12 | P |

## Admin
| ☐ | Method | Path | Phase | Auth |
|---|---|---|---|---|
| ☐ | GET/PATCH | `/admin/users` · `/admin/users/{id}` | 02 | `users:read/update` |
| ☐ | POST/DELETE | `/admin/users/{id}/roles` **+** | 02 | `roles:assign` |
| ☐ | CRUD | `/admin/roles` | 02 | `roles:*` |
| ☐ | GET | `/admin/permissions` | 02 | `roles:read` |
| ☐ | GET | `/admin/customers` · `/admin/customers/{id}` | 02 | `customers:read` |
| ☐ | GET | `/admin/dashboard` | 10 | `dashboard:read` |
| ☐ | GET | `/admin/reports/sales\|revenue\|orders\|inventory\|customers\|products` | 10 | `reports:read` |
| ☐ | GET | `/admin/audit-logs` | 10 | `audit:read` |
| ☐ | GET/POST | `/admin/ops/*` **+** | 10 | `ops:manage` |
| ☐ | GET | `/admin/security/events` **+** | 14 | `security:read` |
| — | `/admin/products`, `/admin/inventory`, `/admin/promotions` | covered by the guarded routes on `/products`, `/inventory`, `/promotions` (ADR-009) | | |
