# Permissions Catalog

Defined in `core/permissions.py` in **Phase 02** (all MVP permissions at once). Format `resource:action`. Synced to DB by `scripts/seed_rbac.py`.

## Permission codes

| Resource | Actions |
|---|---|
| users | `read`, `update`, `delete` |
| roles | `read`, `create`, `update`, `delete`, `assign` |
| customers | `read`, `update` |
| products | `create`, `read`, `update`, `delete` |
| categories | `create`, `read`, `update`, `delete` |
| brands | `create`, `read`, `update`, `delete` |
| media | `upload`, `read`, `delete` |
| pricing | `read`, `update`, `manage` |
| inventory | `read`, `adjust`, `transfer`, `manage_warehouses`, `approve_adjustment` (R2) |
| promotions | `create`, `read`, `update`, `delete` |
| orders | `read`, `update`, `cancel`, `refund` |
| payments | `read` |
| shipping | `read`, `update`, `manage` |
| returns | `read`, `manage` |
| reviews | `moderate` |
| dashboard | `read` |
| reports | `read` |
| audit | `read` |
| ops | `manage` |
| security | `read` (R2) |

## Roles × permissions (default seed)

| Role | Permissions |
|---|---|
| **Super Admin** | all |
| **Admin** | all except `roles:*`, `users:delete`, `ops:manage` |
| **Product Manager** | `products:*`, `categories:*`, `brands:*`, `media:*`, `pricing:*`, `promotions:*`, `reviews:moderate`, `reports:read` |
| **Inventory Manager** | `inventory:read/adjust/transfer/manage_warehouses`, `products:read`, `shipping:read`, `reports:read` |
| **Order Manager** | `orders:read/update/cancel`, `payments:read`, `shipping:read/update`, `returns:read/manage`, `customers:read`, `reports:read` |
| **Customer Support** | `orders:read`, `orders:cancel`, `orders:refund` (cap enforced by setting `SUPPORT_REFUND_LIMIT`), `customers:read`, `returns:read`, `payments:read` |
| **Customer** | no admin permissions; resource-ownership rules apply |

Rules: every use case checks permission **and** ownership as applicable · adding a permission requires updating this file and the seed script in the same change.
