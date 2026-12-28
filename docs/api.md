# HTTP API reference

Base URL: http://127.0.0.1:8765

The API is versioned under /api/v1. Requests with bodies must use Content-Type: application/json and a JSON object. Requests are limited by PATCH_MAX_BODY_BYTES (default 1 MiB). If PATCH_API_TOKEN is configured, send Authorization: Bearer followed by the token.

## Health

| Method | Route | Result |
|---|---|---|
| GET | /healthz | HTTP process status |
| GET | /readyz | SQLite integrity status |

These two endpoints do not require bearer authentication so a local supervisor can check process readiness. Do not expose them as a detailed public diagnostics interface.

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

Care-event fields: event_type, event_date, description, cost_cents and outcome. The event date defaults to the current date. Event history is sorted newest first.

## Insights and exports

| Method | Route | Description |
|---|---|---|
| GET | /api/v1/dashboard | Inventory and spend counters |
| GET | /api/v1/lifecycle | Lifecycle age, condition, material and event distributions |
| GET | /api/v1/care-due | Active garments whose care interval has elapsed |
| GET | /api/v1/audit | Recent audit records (limit 1–500) |
| GET | /api/v1/export.csv | CSV garment inventory |
| GET | /api/v1/stains/{type} | General first-response advice for a stain category |

## Responses and errors

Successful create operations return HTTP 201. Successful reads and updates return HTTP 200. Deletion returns HTTP 204 with no response body.

- 400 — invalid JSON, field validation or query values.
- 401 — missing or invalid bearer token.
- 404 — unknown endpoint or garment.
- 500 — unexpected server error. The response does not expose the internal exception.

The API does not yet implement user accounts, roles, per-user rate limiting or cross-origin browser access.
