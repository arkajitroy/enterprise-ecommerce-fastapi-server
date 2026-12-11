# Phase 15 — Integrations Expansion

> **Release:** 2 · **Depends on:** 11 · **Size:** L
> Every integration = a port + adapter + contract tests + sandbox doc. No integration logic in use cases.

## 1. Work packages
- [ ] **P15-WP1 Additional payment gateways:** Stripe, PayPal adapters behind `PaymentGateway`; provider selected per currency/region via `PaymentRouter`; webhook endpoints per provider already generic; per-provider reconciliation; test matrix of failure modes per adapter
- [ ] **P15-WP2 Courier integrations:** `CourierGateway` port (rates, create shipment, label, track, cancel); first adapter (e.g., Shiprocket/Delhivery/Shippo — choose by region, ADR); `POST /shipping/webhooks/{provider}` (signature verified, idempotent) updating `shipment_events`; label generation & storage; multi-shipment per order; delivery failure workflow; scheduled tracking poll as fallback
- [ ] **P15-WP3 SMS & push channels:** `SmsSender` (Twilio/MSG91 adapter), `PushSender` (FCM) behind notification channels; `notification_preferences` (per channel/category), preference endpoints `GET/PATCH /customers/me/notification-preferences`; DB-managed templates with versioning; i18n-ready templates
- [ ] **P15-WP4 Image pipeline & CDN:** async image processing (Pillow/pyvips) in `documents`/`media` queue: thumbnails (several sizes), WebP/AVIF, EXIF strip, content-hash dedupe; CDN base URL & cache headers; signed URLs for private media
- [ ] **P15-WP5 Address validation:** pincode/postal lookup port; city/state autofill; serviceability checks in shipping rates
- [ ] **P15-WP6 Outbound webhooks (optional):** merchants/ERP subscribe to order/stock events: `webhook_endpoints`, signed deliveries with retries via outbox
- [ ] **P15-WP7 Accounting/ERP export (optional):** daily CSV/JSON export of orders/refunds/tax for accountants

## 2. Definition of Done
Each adapter has RESPX contract tests + a sandbox smoke checklist · feature-flagged per environment · switching adapters requires config only · MVP e2e still green with `FakeGateway`/fake courier.

## 3. Open questions
_(agent appends here)_
