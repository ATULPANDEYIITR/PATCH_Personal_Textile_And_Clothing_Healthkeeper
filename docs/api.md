# HTTP API reference

Base URL: http://127.0.0.1:8765

The API is versioned under /api/v1. Requests with bodies must use Content-Type: application/json and a JSON object. Requests are limited by PATCH_MAX_BODY_BYTES (default 1 MiB). If PATCH_API_TOKEN is configured, send Authorization: Bearer followed by the token.

## Health

| Method | Route | Result |
|---|---|---|
| GET | /healthz | HTTP process status |
| GET | /readyz | SQLite integrity status |

## Garments

| Method | Route | Description |
|---|---|---|
| GET | /api/v1/garments | Search and paginate inventory |
| POST | /api/v1/garments | Create a garment |
| GET | /api/v1/garments/{id} | Retrieve a garment |
| PATCH | /api/v1/garments/{id} | Update supplied fields |
| DELETE | /api/v1/garments/{id} | Delete a garment and its care events |

List query parameters: limit (1–200, default 50), offset (zero or greater, default 0), search (up to 120 characters), and include_archived (true or false).

Creation fields include name, category, fabric, condition, status, brand, color, size, purchase_date, purchase_price_cents, care_interval_days and notes.

Allowed categories: top, bottom, outerwear, dress, accessory, footwear, other.
Allowed conditions: new, excellent, good, fair, poor.
Allowed statuses: active, archived, donated, discarded.

## Care history

| Method | Route | Description |
|---|---|---|
| GET | /api/v1/garments/{id}/events | Retrieve event history |
| POST | /api/v1/garments/{id}/events | Record a care event |
| GET | /api/v1/garments/{id}/care | Get general fabric care guidance |

Event types: wash, stain, repair, wear, inspection.

## Recommendations and insights

| Method | Route | Description |
|---|---|---|
| GET | /api/v1/repairs/{issue} | Common repair triage |
| GET | /api/v1/stains/{type} | General first-response stain advice |
| GET | /api/v1/dashboard | Inventory and spend counters |
| GET | /api/v1/lifecycle | Lifecycle age, condition, material and event distributions |
| GET | /api/v1/care-due | Active garments whose care interval has elapsed |
| GET | /api/v1/audit | Recent audit records (limit 1–500) |
| GET | /api/v1/export.csv | CSV garment inventory |

## Responses and errors

Successful create operations return HTTP 201. Successful reads and updates return HTTP 200. Deletion returns HTTP 204 with no response body.

- 400 — invalid JSON, field validation or query values.
- 401 — missing or invalid bearer token.
- 404 — unknown endpoint or garment.
- 500 — unexpected server error. The response does not expose the internal exception.

The API does not yet implement user accounts, roles, per-user rate limiting or cross-origin browser access.
