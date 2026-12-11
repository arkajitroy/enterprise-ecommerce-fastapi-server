# Glossary & Open Questions

## Glossary
- **Actor** — the authenticated (or anonymous) caller passed into every use case; carries user ID, roles, permissions.
- **Aggregate** — consistency boundary (Order, Cart, Payment…) mutated only through its methods.
- **Contract** — `modules/<m>/contracts.py`: the only thing other modules may import.
- **Full / Lite tier** — see `01-system-overview.md` §4.
- **Idempotency key** — client-supplied key making a money/order-creating request safe to retry.
- **Outbox** — table written in the same transaction as business changes; relay delivers events at-least-once.
- **Port / Adapter** — Protocol defined by inner layers / implementation in infrastructure.
- **Reservation** — time-boxed hold on stock created at checkout confirm.
- **Snapshot** — copied data (names, prices, addresses) stored on the order so history never changes.
- **UoW** — Unit of Work: one DB transaction + collected events.
- **WP** — Work package inside a phase (e.g., `P03-WP2`).

## Open decisions (confirm or override)

| ID | Question | Default | Decide before |
|---|---|---|---|
| D-01 | Primary payment gateway | Razorpay (adapter), FakeGateway for dev | Phase 07 |
| D-02 | Currencies | Single (`INR`), multi-currency in Phase 13 | Phase 03 |
| D-03 | Tax model | Simple rate table, tax-exclusive prices | Phase 06 |
| D-04 | Token delivery | Bearer + refresh in body; cookies optional (Phase 14) | Phase 02 |
| D-05 | Email provider | SMTP (Mailpit dev) | Phase 08 |
| D-06 | Object storage | S3-compatible (MinIO dev) | Phase 03 |
| D-07 | Invoice PDF library | ReportLab | Phase 08 |
| D-08 | Tenancy | Single-tenant | Phase 01 |
| D-09 | Register with existing email | `409 EMAIL_ALREADY_REGISTERED` (usability) with rate limiting; forgot/resend stay generic | Phase 02 |
| D-10 | Guest checkout | **Not supported in MVP** (login required; cart supports guests) | Phase 06 |
| D-11 | Return shipping cost & restocking fee | Merchant pays, no restocking fee in MVP | Phase 09 |
| D-12 | Registration of customer vs admin accounts | Same `users` table; role decides; admins created via script/admin API | Phase 02 |
| D-13 | Test DB strategy | testcontainers locally, service container in CI | Phase 01 |
| D-14 | Hosting target (VM/ECS/Fly/K8s) | Docker Compose on a VM for MVP | Phase 11 |
| D-15 | Frontend integration (CORS origins, auth storage) | SPA/Next.js using Bearer tokens | Phase 02 |

Answer these in this file (edit the Default column) before starting the listed phase. Agents must use the **Default** unless this table says otherwise.
