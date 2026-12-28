# Operations and recovery

## Local service

Install the package with python -m pip install -e ., then run patch init-db and patch serve. The default listener is loopback-only on port 8765. Configure the database path outside the repository for persistent use.

Use GET /healthz to check process response and GET /readyz to verify the SQLite integrity check. The application logs request metadata through Python's standard logging system; configure the process supervisor to collect stdout/stderr.

## Configuration

Set PATCH_DATABASE_PATH, PATCH_HOST, PATCH_PORT, PATCH_MAX_BODY_BYTES, and where needed PATCH_API_TOKEN. Non-loopback listeners require a bearer token of at least 32 characters. Use a reverse proxy for TLS rather than exposing the development HTTP server directly.

## Backup

Create a verified backup:

    patch backup --destination /secure-backups/patch-YYYY-MM-DD.sqlite3

The utility invokes SQLite's online backup API and runs PRAGMA integrity_check against the copy. Keep multiple copies, restrict access and use encrypted storage where required.

## Restore

1. Stop the PATCH process.
2. Preserve a copy of the current database for investigation.
3. Verify the backup file is readable and PRAGMA integrity_check returns ok.
4. Copy the selected backup to the configured database path.
5. Start PATCH and check /readyz.
6. Review inventory counts and recent audit entries before resuming normal use.

Do not overwrite an active SQLite database while the application is running.

## Exports

The export-csv command produces the inventory. The export-json command includes each garment's care events. Treat both files as personal records and store them with appropriate access controls.

## Docker Compose

Set PATCH_API_TOKEN in the environment and run docker compose up --build -d. The database is stored in the named patch-data volume. The container process runs with UID 10001, a read-only root file system and dropped capabilities.

Inspect status with docker compose ps and logs with docker compose logs --tail=100 patch. Back up the database using a controlled maintenance procedure; do not assume the container image itself contains the data.

## Upgrade procedure

1. Back up the active database.
2. Review release notes and migration requirements.
3. Build and test the new application image.
4. Stop the old process, deploy the new image and run the readiness check.
5. Verify inventory and audit history.
6. Keep the pre-upgrade backup until the new version is accepted.

The application refuses to start against a schema version newer than it supports. Future database migrations must be backward-compatible or include a documented backup/restore strategy.
