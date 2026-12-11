# Phase 14 — Advanced Identity & Security

> **Release:** 2 · **Depends on:** 11 · **Size:** M–L
> Read first: ADR-004, `security-standards.md`.

## 1. Work packages
- [ ] **P14-WP1 MFA (TOTP):** `POST /auth/mfa/enable` (returns secret + QR URI, pending until verified), `/mfa/verify` (activates; returns one-time recovery codes, hashed), `/mfa/disable` (requires password + code); login becomes two-step (`MFA_REQUIRED` + short-lived `mfa_token`); required for admin roles (setting); encrypted secret at rest (key from secrets store); rate limits + lockout on codes
- [ ] **P14-WP2 Social login (OAuth2/OIDC):** Google first, provider port `OAuthProvider`; `oauth_identities (user_id, provider, subject UNIQUE)`; account-linking rules (verified-email match only, explicit confirmation); routes `GET /auth/oauth/{provider}/login`, `/callback`; PKCE + state/nonce validation
- [ ] **P14-WP3 Phone verification:** `phone_verifications`, OTP via SMS channel (needs P15 SMS provider or console adapter), rate limited; `POST /auth/phone/verify-request|verify`
- [ ] **P14-WP4 Device & login history:** `login_events (user_id, ip, ua, device_id, geo (coarse), result, at)`; `GET /auth/login-history`; trusted devices (optional "remember device")
- [ ] **P14-WP5 Suspicious login detection:** rules (new device + new country, impossible travel, burst failures across accounts) → step-up (MFA/email confirm) and security email; admin view `/admin/security/events`
- [ ] **P14-WP6 Hardening:** access-token denylist by `sid` in Redis for instant revoke; optional cookie-based auth mode with CSRF protection (ADR); password breach check (k-anonymity API behind a port, timeout-safe); admin IP allowlist option; periodic secret rotation support (JWT `kid`, key rotation)

## 2. Definition of Done
Security tests for each flow (replay, brute-force, downgrade attempts) · MFA enforced for admin in staging · no change to MVP login behaviour for customers without MFA · docs: ADR-004 amended.

## 3. Open questions
_(agent appends here)_
