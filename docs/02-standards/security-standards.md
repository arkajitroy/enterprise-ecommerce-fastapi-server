# Security Standards

## 1. Authentication
- Argon2id (argon2-cffi defaults tuned so hashing ≈ 100–300 ms on prod hardware).
- Access JWT 15 min (HS256 with strong secret in MVP, or RS256/EdDSA keys if you prefer — record in ADR-004 update); `iss`, `aud`, `exp`, `iat`, `jti`, `sid` validated.
- Refresh tokens: opaque, hashed at rest, rotating, reuse-detection revokes family. 30-day absolute lifetime (configurable).
- Login: constant-time failure path; same message for unknown email vs wrong password; per-IP and per-account rate limit; lockout after 5 consecutive failures for 15 minutes (configurable).
- Email verification and password-reset tokens: random 256-bit, hashed at rest, single use, short TTL (24h / 30min). Password reset revokes all sessions.

## 2. Authorization
- RBAC with granular permissions (`resource:action`). Catalog in `core/permissions.py`, synced to DB by `scripts/seed_rbac.py`.
- Use case authorizes. Ownership checks for customer resources. Return 404 for "not yours".
- Admin ≠ unrestricted: each admin operation checks a specific permission.

## 3. Input & output
- Pydantic validation on every request body/query; allowlists for sort/filter.
- Never reflect internal errors, SQL, or stack traces. `INTERNAL_ERROR` + request ID only.
- Mass-assignment protection: request schemas list allowed fields explicitly (`extra="forbid"`).
- Output schemas never include password hashes, token hashes, provider secrets.

## 4. Transport & headers
- HTTPS terminated at proxy; HSTS enabled in prod.
- Security headers middleware: `X-Content-Type-Options`, `X-Frame-Options`/CSP frame-ancestors, `Referrer-Policy`, `Permissions-Policy`.
- CORS: explicit origin allowlist from settings; no `*` with credentials.
- CSRF: only relevant if cookie auth is enabled; then require SameSite + CSRF token.

## 5. Rate limiting (Redis)
Per-IP and per-user buckets. Stricter limits: login, register, forgot-password, verify/resend, coupon validation, search suggestions. Return 429 + `Retry-After`.

## 6. Secrets & config
- No secrets in git. `.env.example` has placeholders. Production secrets from the platform's secret store.
- Settings validation fails fast at startup if prod secrets look like defaults.

## 7. Uploads
- Enforce max size, allowed MIME allowlist, **verify content by magic bytes/Pillow**, randomized storage keys, never trust file name, store outside web root, serve via CDN/presigned URLs, authorization on delete.

## 8. Payments & webhooks
- No card data/CVV stored. Provider references only.
- Webhook: verify HMAC on raw body with constant-time compare; replay protection by event ID; timestamp tolerance where provider supports it.
- Idempotency keys on money-moving endpoints.
- Refunds computed server-side; require `orders:refund` (admin) or approved return workflow.

## 9. Data protection
- PII minimization in logs; redact email/phone in debug logs.
- Account deletion request: soft-delete + anonymize after retention window (job in Phase 08/11); keep order/financial records with anonymized customer link.
- Backups encrypted; restore tested (Phase 11).

## 10. Dependency hygiene
`uv lock` committed; CI runs `pip-audit`/`uv pip audit`-equivalent and Dependabot/Renovate enabled (Phase 11).
