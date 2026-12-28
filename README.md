# PATCH | Personal Textile & Clothing Healthkeeper

PATCH is a local-first household clothing-care application. It maintains a durable garment inventory, fabric-aware care guidance, wash/stain/repair history, maintenance due dates, lifecycle insights and portable exports.

The project uses Python's standard library for runtime functionality and SQLite for persistent storage. It is designed for a single household/local operator, not as a multi-tenant hosted service.

## Current capabilities

- Garment inventory with category, material, condition, purchase details and maintenance interval.
- Validated create, read, update, delete and searchable, paginated inventory operations.
- SQLite persistence with foreign keys, WAL mode, indexes and a versioned schema.
- Care-event history for washing, stains, repairs, wear and inspection.
- Transactional audit records for garment and care-event changes.
- General fabric-care guidance for cotton, linen, wool, silk, polyester, denim, viscose and leather.
- Conservative stain first-response advice and repair triage.
- Due-care schedule based on the latest wash event or the garment acquisition date.
- Dashboard counters, lifecycle age and material/condition summaries, repair-spend metrics.
- Complete CSV and JSON export.
- JSON HTTP API with request-size limits and optional bearer-token authentication.
- SQLite online backup with a post-copy integrity check.
- Command-line operations and a non-root Docker image.

Care advice is informational. The manufacturer's sewn-in care label takes precedence. For valuable, delicate or unfamiliar materials, use a qualified textile-care professional.

## Requirements

- Python 3.10 or newer.
- SQLite supplied by Python.
- Docker Engine and Docker Compose only for container deployment.

## Install

### Windows PowerShell

    py -3 -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

### Linux / macOS

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

Initialise the database and run the tests:

    patch init-db
    pytest
    ruff check src app tests

## Run the API

By default, PATCH listens only on 127.0.0.1:8765 and stores the database in patch.sqlite3 in the current directory.

    patch serve

Health endpoints:

- GET /healthz reports that the HTTP process is responding.
- GET /readyz checks the SQLite integrity state.

The API is intentionally bound to loopback by default. Binding to a non-loopback address requires PATCH_API_TOKEN with at least 32 characters. Keep the token secret.

Example PowerShell configuration:

    $env:PATCH_DATABASE_PATH = "$PWD\data\patch.sqlite3"
    $env:PATCH_HOST = "127.0.0.1"
    $env:PATCH_PORT = "8765"
    patch serve

Example request:

    curl -X POST http://127.0.0.1:8765/api/v1/garments -H "Content-Type: application/json" -d '{"name":"Linen shirt","category":"top","fabric":"linen","care_interval_days":30}'

When token authentication is enabled, send Authorization: Bearer followed by the token with every /api/v1 request. Health endpoints remain unauthenticated for local service monitoring.

See docs/api.md for the route reference and request fields.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| PATCH_DATABASE_PATH | patch.sqlite3 | SQLite database file |
| PATCH_HOST | 127.0.0.1 | HTTP bind address |
| PATCH_PORT | 8765 | HTTP port |
| PATCH_API_TOKEN | unset | Optional bearer token; mandatory for non-loopback binding |
| PATCH_MAX_BODY_BYTES | 1048576 | Maximum JSON request body, 1 KiB–10 MiB |

.env.example documents the variable names. The application does not automatically load .env; export variables in the shell or inject them through your process manager.

## Backup and export

    patch backup --destination ./backups/patch-2026-12-28.sqlite3
    patch export-csv --output ./exports/garments.csv
    patch export-json --output ./exports/garments.json

The backup command uses SQLite's online backup API and verifies the resulting database. Store backup copies separately from the active database and test restoration periodically.

## Docker Compose

Set a unique token in the shell before starting the container.

    export PATCH_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
    docker compose up --build -d
    docker compose ps

The compose file binds the host port to 127.0.0.1, stores records in a named volume, runs as a non-root numeric user and drops Linux capabilities. The container API listens on its internal interface and requires the token. Put a TLS reverse proxy in front before remote access; the application server itself does not terminate TLS.

## Project layout

    .
    ├── .github/workflows/ci.yml
    ├── app/                         # Compatibility facades for the original scaffold
    ├── docs/                        # Architecture, API, security and operations
    ├── src/patch_personal_textile_and_clothing_healthkeeper/
    │   ├── analytics.py
    │   ├── api.py
    │   ├── backup.py
    │   ├── care_rules.py
    │   ├── cli.py
    │   ├── config.py
    │   ├── database.py
    │   ├── exports.py
    │   ├── http_api.py
    │   ├── models.py
    │   ├── recommendations.py
    │   ├── repository.py
    │   └── service.py
    ├── tests/
    ├── Dockerfile
    ├── compose.yaml
    └── pyproject.toml

## Quality checks

The GitHub Actions workflow checks Python 3.10–3.14, compiles the modules, runs Ruff, executes pytest with coverage reporting, and audits installed dependencies. A green run is required before treating a change as validated.

## Design and operational documentation

- Architecture: docs/architecture.md
- API reference: docs/api.md
- Security model: docs/security.md
- Operations and recovery: docs/operations.md
- Development roadmap: docs/development-roadmap.md

## License

MIT. See LICENSE.
