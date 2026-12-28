# Security model and deployment boundaries

## Current controls

- The server binds to 127.0.0.1 by default.
- A non-loopback bind is rejected unless PATCH_API_TOKEN is present and at least 32 characters long.
- Bearer-token comparisons use hmac.compare_digest.
- Request bodies have a configurable 1 KiB–10 MiB limit.
- JSON body types, allowed fields, string lengths, enumerations, dates, costs and pagination are validated.
- SQL uses bound parameters. Dynamic update columns are allow-listed.
- SQLite foreign keys and busy timeouts are enabled; writes and audit records share a transaction.
- HTTP errors do not return stack traces or internal exception details.
- Container execution uses a non-root numeric UID, a read-only root filesystem, no added capabilities, and no-new-privileges.

## Deployment requirements

The bundled HTTP server does not provide TLS. For remote access, place it behind a trusted TLS reverse proxy, restrict network access, and protect the bearer token using a secret manager or deployment environment. The Compose example binds the host port to loopback.

Do not use the example token placeholder as a real credential. Generate a unique random token of at least 32 characters, do not commit it, and rotate it after suspected exposure.

## Data protection

The SQLite database and exports may contain household inventory and purchase information. Restrict file-system permissions, encrypt storage and backups at the host or volume layer where appropriate, and define a retention policy before storing sensitive notes. Keep backup copies separate from the active database.

## Known limitations

This release has one shared bearer token, not individual accounts, role-based permissions, session management or multi-tenant isolation. It has no application-level encryption for individual fields. It has no request rate limiter, CSRF mechanism (the API is not designed for cookie-based browser sessions), or built-in TLS. These limitations make an internet-facing deployment inappropriate without additional controls and architectural work.

## Incident response

If a token is exposed, stop remote access, rotate the token, inspect access logs and audit records, and review any exports or backups that may have been accessed. Restore from a verified backup only after determining the scope of data changes.
