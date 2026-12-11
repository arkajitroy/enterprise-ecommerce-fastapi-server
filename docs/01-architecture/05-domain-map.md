# 05 — Domain Map

For each module: tier · owned tables · what it **exposes** (`contracts.py`) · what it **consumes** (other modules' contracts) · events it **emits**. Agents must not exceed this map without asking.

| Module | Tier | Phase | Owns tables | Exposes (contracts) | Consumes | Emits events |
|---|---|---|---|---|---|---|
| `identity` | Full | 02 | users, roles, permissions, user_roles, role_permissions, refresh_tokens, user_sessions, verification_tokens, password_reset_tokens, login_attempts | `IdentityContract` (get user basics), `Actor` resolution | — | UserRegistered, EmailVerified, PasswordChanged, UserLockedOut |
| `customers` | Lite | 02 | customers, customer_addresses, customer_preferences | `CustomerContract` (get customer, get address snapshot) | identity events | CustomerCreated, CustomerDeletionRequested |
| `catalog` | Lite | 03 | products, product_variants, product_attributes, product_attribute_values, product_media, brands, categories, product_categories | `CatalogContract` (variant info, product info, purchasability) | `PricingContract`, `MediaContract`, `InventoryContract` (availability flag) | ProductPublished, ProductArchived, VariantArchived |
| `pricing` | Lite | 03 (tax 06) | product_prices, price_history, tax_rates (later: price_lists, regional_prices) | `PricingContract` (effective prices, tax calc), `PriceWriter` | `CatalogContract` (variant exists) | PriceChanged |
| `media` | Lite | 03 | media_assets | `MediaContract` (resolve URLs, validate asset) | storage port | MediaUploaded, MediaDeleted |
| `inventory` | Full | 04 | warehouses, inventory_items, stock_movements, inventory_reservations | `InventoryContract` (availability, reserve, commit, release) | `CatalogContract` | StockReserved, StockCommitted, StockReleased, StockLow, StockAdjusted |
| `promotions` | Full | 05 | promotions, coupons, coupon_redemptions | `PromotionContract` (validate, apply, redeem, release) | `CatalogContract`(category/product targeting), `CustomerContract`(first order) | CouponRedeemed, CouponReleased |
| `cart` | Full | 05 | carts, cart_items, cart_coupons | `CartContract` (get cart snapshot, mark converted) | `CatalogContract`, `PricingContract`, `InventoryContract`, `PromotionContract` | CartAbandoned, CartConverted |
| `checkout` | Full | 06 | checkout_sessions, checkout_items | — (orchestrator; called only by its router) | `CartContract`, `CustomerContract`, `PricingContract`, `PromotionContract`, `InventoryContract`, `ShippingContract`, `OrdersContract`, `PaymentsContract` | CheckoutStarted, CheckoutExpired |
| `orders` | Full | 06 | orders, order_items, order_addresses, order_status_history | `OrdersContract` (create from snapshot, mark paid/cancelled, purchase verification, get order summary) | — (receives commands from checkout/payments via contract) | OrderCreated, OrderPaid, OrderCancelled, OrderShipped, OrderDelivered, OrderCompleted |
| `payments` | Full | 07 | payments, payment_transactions, payment_webhook_events, refunds, refund_transactions | `PaymentsContract` (create payment, get status, refund) | `OrdersContract`, gateway port | PaymentCaptured, PaymentFailed, RefundSucceeded, RefundFailed |
| `shipping` | Lite | 07 | shipping_methods, shipping_zones, shipments, shipment_items | `ShippingContract` (rates, create shipment) | `OrdersContract` | ShipmentCreated, ShipmentShipped, ShipmentDelivered, ShipmentFailed |
| `notifications` | Lite | 08 | notifications, notification_templates (R2: preferences) | — | `CustomerContract`, `OrdersContract`; events only | NotificationSent, NotificationFailed |
| `returns` | Full | 09 | return_requests, return_items | `ReturnsContract` | `OrdersContract`, `PaymentsContract` | ReturnRequested, ReturnApproved, ReturnRejected, ReturnReceived, ReturnCompleted |
| `reviews` | Lite | 09 | reviews, review_reports, product_rating_stats (R2: review_media) | `ReviewsContract` (rating summary) | `OrdersContract` (verified purchase) | ReviewSubmitted, ReviewModerated |
| `wishlist` | Lite | 09 | wishlists, wishlist_items | — | `CatalogContract`, `CartContract` | — |
| `admin` | Lite | 10 | audit_logs (read side), dashboard queries | — | read contracts of others | — |
| `search` | Lite | 12 | product_search_index | `SearchContract` | catalog events | — |
| `analytics` | Lite | 16 | read-model tables, report_snapshots | — | events | — |

## Shared (non-module) tables
`outbox_events`, `processed_events`, `idempotency_keys`, `audit_logs` (write side via `AuditLogger` port) — owned by `infrastructure/`.

## Allowed contract dependencies (authoritative graph)
```
identity       →  —
customers      →  identity(events)
media          →  —
catalog        →  pricing, media, inventory(read)
pricing        →  catalog(read)          # note: catalog↔pricing are read contracts; writes flow catalog → PriceWriter only
inventory      →  catalog(read)
promotions     →  catalog(read), customers(read)
cart           →  catalog, pricing, inventory(read), promotions
shipping       →  orders(read)
orders         →  —                       # orders is a leaf: others call it, it calls nobody
payments       →  orders
checkout       →  cart, customers, pricing, promotions, inventory, shipping, orders, payments
returns        →  orders, payments
reviews        →  orders(read)
wishlist       →  catalog, cart
notifications  →  customers, orders (read) + events
admin/analytics→  read contracts only
```
If catalog↔pricing creates an import cycle, move the shared read DTO into `shared/types` or invert one direction with an event. Ask before deciding.
