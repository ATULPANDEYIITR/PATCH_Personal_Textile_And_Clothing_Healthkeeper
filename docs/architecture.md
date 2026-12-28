# Architecture

## Scope and operating model

PATCH is a local-first, single-household clothing inventory and care-history application. It is intentionally not a multi-tenant SaaS platform. The runtime uses the Python standard library; SQLite provides persistence without requiring a separate database server.

## Application layers

1. **Transport** — http_api.py maps HTTP requests to service operations. It owns request parsing, response status codes, authentication checks and body-size limits.
2. **Application services** — service.py coordinates use cases and invokes domain validation before persistence.
3. **Domain** — models.py, care_rules.py, recommendations.py and analytics.py define garment constraints, care guidance and calculations.
4. **Persistence** — repository.py contains parameterised SQL operations. database.py owns connections, transactions, indexes and schema migrations.
5. **Operations** — config.py, backup.py and cli.py implement configuration, verified backups, exports and server startup.

The app/ tree remains as a set of compatibility facades for original scaffold paths. New functionality belongs in the installable src package.

## Data model

- garments stores inventory metadata, condition, lifecycle status, acquisition data and the preferred care interval.
- care_events stores dated wash, stain, repair, wear and inspection events. Events reference garments with ON DELETE CASCADE.
- audit_log records the action and JSON payload for application writes. Audit rows are deliberately not foreign-keyed to garments so a deletion event remains available after the garment is removed.

Prices and costs use integer minor units (cents) to avoid floating-point arithmetic. Dates use ISO YYYY-MM-DD; timestamps use UTC ISO-8601 strings.

## Transactions and concurrency

Every write uses a short-lived SQLite connection and an explicit BEGIN IMMEDIATE transaction. The business mutation and corresponding audit entry are committed together. Foreign-key enforcement and a busy timeout are enabled on every connection. File-backed databases use WAL mode.

SQLite is appropriate for a single household and modest write concurrency. A multi-user deployment with high concurrent writes would need a separately assessed database architecture.

## Schema evolution

PRAGMA user_version records the current schema version. Version 1 creates the garment, event and audit tables plus supporting indexes. Future schema changes must add a numbered migration and preserve data from earlier versions. A database newer than the application is rejected rather than silently modified.

## API boundaries

The HTTP API is versioned under /api/v1. Input fields are allow-listed and validated before reaching SQL. Query values are parameterised. The application does not expose arbitrary SQL, file paths, or dynamic table names through HTTP.

## Deliberate current limitations

- Authentication is one shared bearer token, not household users or role-based access control.
- The included HTTP server is intended for loopback/local use or placement behind a trusted TLS reverse proxy. It does not implement TLS itself.
- There is no browser frontend, cloud synchronisation, image upload, OCR or external retailer integration.
- General care guidance never overrides a garment's sewn-in care label.
