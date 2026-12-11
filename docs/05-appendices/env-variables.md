# Environment Variables

Loaded by `core/config.py` (pydantic-settings). Real secrets never committed. "Phase" = first phase that reads the key.

| Key | Example / default | Phase | Notes |
|---|---|---|---|
| `APP_NAME` | `Ecommerce API` | 01 | |
| `APP_ENV` | `development\|test\|staging\|production` | 01 | |
| `DEBUG` | `false` | 01 | must be false in prod |
| `API_V1_PREFIX` | `/api/v1` | 01 | |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | 01 | comma list |
| `DOCS_ENABLED` | `true` | 01 | false/guarded in prod |
| `LOG_LEVEL` / `LOG_FORMAT` | `INFO` / `json` | 01 | |
| `DATABASE_URL` | `postgresql+asyncpg://user:pw@localhost:5432/ecommerce` | 01 | |
| `READ_ONLY_DATABASE_URL` | = DATABASE_URL | 10 | replica later |
| `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` / `DB_POOL_TIMEOUT` | `10/10/30` | 01 | see capacity doc |
| `REDIS_URL` | `redis://localhost:6379/0` | 01 | |
| `RATE_LIMIT_ENABLED` | `true` | 01 | |
| `OUTBOX_RELAY_MODE` | `inline\|worker` | 01 / 08 | |
| `OUTBOX_MAX_ATTEMPTS` | `10` | 08 | |
| `JWT_SECRET` (or key paths) | — | 02 | required, validated |
| `JWT_ISSUER` / `JWT_AUDIENCE` | `ecommerce` | 02 | |
| `ACCESS_TOKEN_TTL_MINUTES` | `15` | 02 | |
| `REFRESH_TOKEN_TTL_DAYS` | `30` | 02 | |
| `LOGIN_MAX_FAILURES` / `LOGIN_LOCKOUT_MINUTES` | `5 / 15` | 02 | |
| `EMAIL_VERIFICATION_REQUIRED_FOR_CHECKOUT` | `true` | 06 | |
| `STORE_CURRENCY` | `INR` | 03 | |
| `STORAGE_ENDPOINT` / `STORAGE_BUCKET` / `STORAGE_ACCESS_KEY` / `STORAGE_SECRET_KEY` / `STORAGE_REGION` | MinIO in dev | 03 | |
| `MEDIA_PUBLIC_BASE_URL` | `http://localhost:9000/media` | 03 | CDN later |
| `MEDIA_MAX_UPLOAD_MB` | `5` | 03 | |
| `DEFAULT_WAREHOUSE_CODE` | `MAIN` | 04 | |
| `RESERVATION_TTL_MINUTES` | `15` | 04 | |
| `MAX_QTY_PER_ITEM` | `10` | 05 | |
| `CHECKOUT_SESSION_TTL_MINUTES` | `30` | 06 | |
| `PAYMENT_PROVIDER` | `fake\|razorpay` | 07 | |
| `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` / `RAZORPAY_WEBHOOK_SECRET` | — | 07 | |
| `RETURN_WINDOW_DAYS` | `7` | 07/09 | |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | `redis://localhost:6379/1` | 08 | |
| `SMTP_HOST` / `SMTP_PORT` / `SMTP_USERNAME` / `SMTP_PASSWORD` / `SMTP_FROM` / `SMTP_TLS` | Mailpit `localhost:1025` | 08 | |
| `SELLER_NAME` / `SELLER_ADDRESS` / `SELLER_TAX_ID` | — | 08 | invoices |
| `ALLOW_UNVERIFIED_REVIEWS` | `false` | 09 | |
| `SUPPORT_REFUND_LIMIT` | `5000` | 09 | |
| `SENTRY_DSN` | empty | 11 | optional |
| `METRICS_ENABLED` / `METRICS_TOKEN` | `true` | 11 | |
| `CACHE_ENABLED` | `true` | 12 | |
| `OTEL_EXPORTER_OTLP_ENDPOINT` / `OTEL_SERVICE_NAME` | — | 16 | |
| `READ_REPLICA_URL` | — | 16 | |
