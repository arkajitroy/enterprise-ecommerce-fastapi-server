# Feature Coverage Matrix

Every feature listed in the original planning document (§5 modules, §6 routes, §7–§16 platform concerns) mapped to the phase that delivers it. **If a feature isn't here, it isn't planned** — add it before an agent starts.

Legend: **MVP** = Release 1 · **R2** = Release 2 · ➜ = delivered in the phase number shown · ✱ = architect change (see master plan §5)

## 5.1 Identity & authentication
| Feature | Phase |
|---|---|
| Customer registration · login/logout · access + refresh tokens · rotation & revocation | 02 |
| Password hashing (Argon2id) · forgot/reset password | 02 |
| Email verification | 02 |
| Account lockout · session management · RBAC · permission management | 02 |
| Device/session tracking (basic: ip + UA per session) | 02 |
| Phone verification | 14 |
| Multi-factor authentication | 14 |
| Social login | 14 |
| Login history · suspicious login detection · fuller device tracking | 14 |

## 5.2 Customers
| Feature | Phase |
|---|---|
| Profiles · update info · shipping & billing addresses · default address · preferences | 02 |
| Account deactivation / deletion requests (+ finalizer job) | 02 / 08 |
| Customer order history (read via orders) | 06 |
| Customer activity information | 16 (analytics) |

## 5.3 Catalog
| Feature | Phase |
|---|---|
| Create/update/archive products · listing · details · slug generation · status · featured | 03 |
| Variants · attributes · specifications · SKU management · brand management | 03 |
| Images · videos (registered as media) | 03 |
| Filtering · sorting · basic text search | 03 |
| Related products · recommendations · full search | 12 |

## 5.4 Categories ✱ (inside catalog)
| Feature | Phase |
|---|---|
| CRUD/archive · hierarchy · slug · images · sorting · category–product mapping | 03 |

## 5.5 Inventory
| Feature | Phase |
|---|---|
| Stock management · adjustments · reservations · release · deduction after confirmed order | 04 / 07 (commit on payment) |
| Warehouses · multiple-warehouse schema · movement history · inventory audit logs | 04 |
| Low-stock notifications | 04 (event) / 08 (email) |
| Stock transfer between warehouses | 04 |
| Backorder management · multi-warehouse allocation · reconciliation | 13 |

## 5.6 Pricing
| Feature | Phase |
|---|---|
| Base price · variant price · sale price · price history | 03 |
| Decimal money handling · single currency | 01 / 03 |
| Tax calculation (simple) | 06 |
| Currency support (multi) · price lists · regional · customer-specific pricing · tax provider integration | 13 |

## 5.7 Cart
| Feature | Phase |
|---|---|
| Create · add · update qty · remove · get · clear · expiry | 05 |
| Guest cart · authenticated cart · merge after login | 05 |
| Apply/remove coupon · subtotal · discounts | 05 |
| Estimated tax & shipping in cart | 05 (placeholder) / 06 (real at checkout) |

## 5.8 Checkout
| Feature | Phase |
|---|---|
| Initiation · address selection · shipping selection · pricing & coupon validation · tax · state management · expiration | 06 |
| Inventory reservation · order creation orchestration | 06 |
| Payment initiation | 06 (record) / 07 (gateway) |

## 5.9 Orders
| Feature | Phase |
|---|---|
| Get details · history · listing · status management · cancellation · timeline | 06 |
| Confirmation · item snapshots · address snapshots · admin order management | 06 |
| Tracking references | 07 |
| Invoices | 08 |
| `POST /orders` ✱ | removed (checkout confirm only) |

## 5.10 Payments
| Feature | Phase |
|---|---|
| Initiation · confirmation · failure handling · status · transaction history · idempotency | 07 |
| Authorization/capture states · webhook verification · retries · reconciliation | 07 |
| Razorpay | 07 |
| Stripe · PayPal | 15 |

## 5.11 Shipping
| Feature | Phase |
|---|---|
| Methods · fee calculation · shipment creation · tracking · status updates · delivery confirmation · delivery failure | 07 |
| Courier integration · courier webhooks · label generation · address validation | 15 |
| Multiple shipments per order | 15 (schema allows from 07) |

## 5.12 Promotions
| Feature | Phase |
|---|---|
| Coupons · % & fixed · min order · max discount · usage & per-customer limits · expiry | 05 |
| Product-specific · category-specific · first-order · campaign management | 05 |
| Buy-one-get-one · automatic promotions · segments | 13 |

## 5.13 Reviews
| Feature | Phase |
|---|---|
| Submit/update/delete · rating · moderation · verified purchase · reporting · aggregation | 09 |
| Review images | 13 |

## 5.14 Wishlist
| Feature | Phase |
|---|---|
| Add · remove · list · move to cart | 09 |
| Multiple wishlists · availability notification | 13 |

## 5.15 Returns & refunds ✱ (refund execution in payments)
| Feature | Phase |
|---|---|
| Return request · eligibility · reason · approval/rejection · receipt · inspection | 09 |
| Refund initiation · partial/full · processing · status · failure handling · reconciliation | 07 (execution) / 09 (flows) |
| Return pickup · exchange | 13 (+15 courier) |

## 5.16 Notifications
| Feature | Phase |
|---|---|
| Email · order/payment/shipping/delivery/password-reset notifications · history · retry | 08 |
| Notification preferences (marketing opt-in) | 02 / 08 |
| SMS · push · per-channel preferences · promotional campaigns | 15 |

## 5.17 Search & media
| Feature | Phase |
|---|---|
| Image upload · validation · object storage · deletion | 03 |
| Product search (FTS) | 03 |
| Facets · autocomplete · suggestions · trending · search analytics | 12 |
| Image transformation · compression · CDN | 15 |

## 5.18 Admin & analytics
| Feature | Phase |
|---|---|
| User/role mgmt | 02 |
| Product/order/inventory/promotion management | 03–09 (module admin routes) |
| Dashboard · operational reports · audit logs | 10 |
| Sales/revenue/inventory reports | 10 |
| Customer acquisition · product performance · conversion · abandoned cart analytics | 16 (basic customer/product reports in 10) |

## Platform concerns (§7–§16)
| Concern | Phase |
|---|---|
| Modular monolith · folder structure · layers · import rules | 01 |
| Config · logging · errors · response contracts · pagination | 01 |
| PostgreSQL · SQLAlchemy async · Alembic · UoW · constraints · indexes | 01 (+ each phase) |
| Transactional outbox (write) · idempotency · audit port | 01 |
| Outbox relay · Celery · Beat · retries · dead-letter | 08 |
| RBAC & permission catalog | 02 |
| Redis client · rate limiting | 01 |
| Redis caching & invalidation | 12 |
| Testing architecture · critical scenarios | 01 → 11 |
| Docker Compose (local) | 01 |
| CI | 01 |
| Production Docker · CD · backups · runbooks · security review · load test | 11 |
| Metrics · error monitoring | 11 |
| OpenTelemetry tracing · dashboards · SLOs | 16 |
| Health endpoints (live/ready/startup) | 01 |
| Graceful shutdown · timeouts | 01 (config) / 11 (verified) |
| AI-agent rules & docs (`AGENTS.md`, ADRs, standards) | 01 (this blueprint) |
| Service extraction | 17 |
