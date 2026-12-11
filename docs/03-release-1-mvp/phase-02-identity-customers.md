# Phase 02 — Identity & Customers

> **Release:** MVP · **Depends on:** 01 · **Unlocks:** all authenticated phases · **Size:** L
> Read first: ADR-004, `security-standards.md` §1–2, `05-domain-map.md` (identity, customers).

## 1. Goal
Secure registration/login, sessions, RBAC with seeded roles, customer profiles, addresses and preferences, plus admin user/role management.

## 2. Scope
**In:** register, login, refresh (rotation + reuse detection), logout, logout-all, `/me`, email verification, resend, forgot/reset/change password, session list/revoke, account lockout, RBAC (roles, permissions, seeding), audit logging of security events, customers (profile, addresses, default address, preferences, deletion request), admin: users, roles, permissions, customers.
**Out (→ Phase 14):** MFA, social login, phone verification, device fingerprinting, login history UI, suspicious-login detection.
**Email delivery** is behind `EmailSender` port with a `LoggingEmailSender` now; SMTP adapter in Phase 08.

## 3. Prerequisites
Phase 01 DoD met.

## 4. Work packages

### P02-WP1 — Identity domain & persistence
- [ ] Domain: `User` (email, email_normalized, password_hash, status `PENDING|ACTIVE|LOCKED|DISABLED`, email_verified_at, failed_attempts, locked_until, last_login_at), `Role`, `Permission`; value objects `Email`, `PasswordPolicy` (min 10 chars, not in top-N list, not equal to email); events `UserRegistered`, `EmailVerified`, `PasswordChanged`, `UserLockedOut`
- [ ] ORM + repos + mappers; tables `users, roles, permissions, user_roles, role_permissions, refresh_tokens, user_sessions, verification_tokens, password_reset_tokens`
- [ ] Migration `p02_wp1_identity`
- **Accept:** unit tests for entity rules (lockout, status transitions, policy).

### P02-WP2 — Security primitives
- [ ] `core/security.py`: Argon2id hasher (rehash-on-login if params changed), JWT encode/decode (claims per ADR-004), secure token generator + SHA-256 hashing helpers
- [ ] `Actor` builder from JWT + role→permission resolution port
- **Accept:** tests for token expiry, tampering, wrong issuer/audience.

### P02-WP3 — RBAC catalog & seeding
- [ ] Populate `core/permissions.py` for **all MVP modules now** (see `05-appendices/permissions-catalog.md`) so later phases only use, never invent, permissions
- [ ] `scripts/seed_rbac.py` idempotent sync of roles/permissions/role-permission map; `scripts/create_admin.py` (prompt or env)
- [ ] `api/dependencies/authentication.py` (`get_actor`, `get_optional_actor`), `authorization.py` (`require_permission` coarse guard)
- **Accept:** seeding twice yields no diff; unauthorized/forbidden paths tested.

### P02-WP4 — Auth use cases
- [ ] `RegisterUserUseCase` (creates PENDING user, verification token, emits `UserRegistered`; assigns `customer` role)
- [ ] `LoginUseCase` (lockout logic, session row with ip/user-agent, issues access + refresh), `RefreshTokenUseCase` (rotation, family reuse detection), `LogoutUseCase`, `LogoutAllUseCase`
- [ ] `VerifyEmailUseCase`, `ResendVerificationUseCase` (rate-limited, no account enumeration)
- [ ] `ForgotPasswordUseCase` (always 202), `ResetPasswordUseCase` (revokes all sessions), `ChangePasswordUseCase` (requires current password; revokes other sessions)
- [ ] `ListSessionsUseCase`, `RevokeSessionUseCase`, `GetMeUseCase`
- [ ] `EmailSender` port + `LoggingEmailSender`; token emails emitted via event → handler in identity
- [ ] Audit log: login success/failure, lockout, password change/reset, role changes
- **Accept:** use case unit tests incl. refresh reuse, lockout, enumeration safety.

### P02-WP5 — Auth routes
- [ ] `presentation/router.py` under `/api/v1/auth` (table below); strict rate limits on login/register/forgot/resend
- **Accept:** API tests per route (success, 401, 403, 422, 429).

### P02-WP6 — Admin identity routes
- [ ] `presentation/admin_router.py`: users list/get/update status, assign/remove roles; roles CRUD; permissions list. All audited. Prevent removing the last Super Admin and self-demotion.
- **Accept:** permission-matrix API tests.

### P02-WP7 — Customers module (Lite)
- [ ] Tables `customers, customer_addresses, customer_preferences`; migration `p02_wp7_customers`
- [ ] Handler for `UserRegistered` → create `Customer` (idempotent by `user_id`); `GET /customers/me` also get-or-creates
- [ ] Use cases: get/update profile, request deletion (sets `deletion_requested_at`, status `PENDING_DELETION`, emits event), addresses CRUD (max 10, validated fields, one default per type), set default, preferences get/update (`marketing_emails`, `sms_opt_in`, `language`, `currency`)
- [ ] `CustomerContract`: `get_customer(user_id)`, `get_address_snapshot(customer_id, address_id)`
- [ ] Admin: `GET /admin/customers`, `GET /admin/customers/{id}` (permission `customers:read`)
- **Accept:** ownership tests (other customer's address → 404).

## 5. Data model highlights
- `users(email_normalized UNIQUE, status CHECK)` · `refresh_tokens(token_hash UNIQUE, family_id, session_id, expires_at, used_at, revoked_at, replaced_by)` · `user_sessions(user_agent, ip, last_seen_at, revoked_at)` · `verification_tokens/password_reset_tokens(token_hash UNIQUE, expires_at, used_at)` · `customer_addresses(type SHIPPING|BILLING, is_default, line1…, postal_code, country, phone)` with partial unique index `(customer_id, type) WHERE is_default`.

## 6. API endpoints

| Method | Path | Auth | Use case |
|---|---|---|---|
| POST | `/auth/register` | public | Register |
| POST | `/auth/login` | public | Login |
| POST | `/auth/refresh` | refresh token | Refresh |
| POST | `/auth/logout` | user | Logout |
| POST | `/auth/logout-all` | user | LogoutAll |
| GET | `/auth/me` | user | GetMe |
| POST | `/auth/verify-email` | public (token) | VerifyEmail |
| POST | `/auth/resend-verification` | public/user | ResendVerification |
| POST | `/auth/forgot-password` | public | ForgotPassword |
| POST | `/auth/reset-password` | public (token) | ResetPassword |
| POST | `/auth/change-password` | user | ChangePassword |
| GET | `/auth/sessions` | user | ListSessions |
| DELETE | `/auth/sessions/{session_id}` | user | RevokeSession |
| GET/PATCH/DELETE | `/customers/me` | user | profile / update / request deletion |
| GET/POST | `/customers/me/addresses` | user | list / add |
| GET/PATCH/DELETE | `/customers/me/addresses/{address_id}` | user | get / update / delete |
| PATCH | `/customers/me/addresses/{address_id}/default` | user | set default |
| GET/PATCH | `/customers/me/preferences` | user | preferences |
| GET/PATCH | `/admin/users`, `/admin/users/{id}` | `users:*` | list / get / status |
| POST/DELETE | `/admin/users/{id}/roles` | `roles:assign` | assign / remove role |
| GET/POST/PATCH/DELETE | `/admin/roles` (+`/{id}`) | `roles:*` | role CRUD |
| GET | `/admin/permissions` | `roles:read` | list |
| GET | `/admin/customers`, `/admin/customers/{id}` | `customers:read` | admin view |

## 7. Business rules
- Email unique case-insensitively; registration with existing email returns the same 201/202 shape as success (no enumeration) **or** 409 — pick one and record in ADR-004 (default: 409 for register only, generic for forgot/resend).
- Unverified users may log in but `email_verified=false` claim restricts checkout (enforced in Phase 06).
- Lockout: 5 failures → 15 min; successful login resets counter.
- Refresh token reuse → revoke family and session, audit `REFRESH_REUSE_DETECTED`.
- Max 10 addresses per customer; deleting default promotes the most recent.
- Account deletion request is reversible within 30 days (job in Phase 08).

## 8. Events
Emitted: `UserRegistered`, `EmailVerified`, `PasswordChanged`, `UserLockedOut`, `CustomerCreated`, `CustomerDeletionRequested`. Consumed: `UserRegistered` (customers).

## 9. Error codes
`EMAIL_ALREADY_REGISTERED, INVALID_CREDENTIALS, ACCOUNT_LOCKED, ACCOUNT_DISABLED, TOKEN_INVALID, TOKEN_EXPIRED, TOKEN_REUSED, EMAIL_NOT_VERIFIED, WEAK_PASSWORD, SESSION_NOT_FOUND, ROLE_NOT_FOUND, LAST_SUPER_ADMIN, ADDRESS_LIMIT_REACHED, ADDRESS_NOT_FOUND, CUSTOMER_NOT_FOUND`.

## 10. Tests required
Unit: lockout, password policy, token rotation, deletion request. Integration: repos, partial unique index for default address, event handler idempotency. API: every route. Security: enumeration safety, 403 vs 404, rate-limit 429. Scenarios: refresh reuse, other customer's address.

## 11. Definition of Done
All WPs ticked · `make check` green · seeded RBAC + `create_admin` script work · full auth journey (register → verify → login → refresh → change password → logout-all) covered by an API test · route-inventory statuses updated.

## 12. Open questions
_(agent appends here)_
