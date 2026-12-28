# Development roadmap

## Implemented in the current development branch

- Validated garment and care-event domain objects.
- SQLite persistence with schema versioning, indexes, transaction boundaries and foreign-key enforcement.
- Inventory CRUD, search, pagination and status filtering.
- Wash, stain, repair, wear and inspection history.
- Transactional audit records.
- Fabric-specific general care guidance and conservative stain first-response advice.
- Repair triage with optional cost comparisons.
- Care interval scheduling and lifecycle metrics.
- CSV and JSON inventory exports.
- Versioned HTTP API with bearer-token support, body-size limits and safe error handling.
- Environment configuration, CLI, online backup and backup integrity verification.
- Multi-version CI, linting, tests, dependency audit, Docker and operations documentation.

## Recommended next milestones

1. Add a browser frontend with accessible inventory, event and dashboard workflows.
2. Add user accounts and household-level roles before supporting multiple households.
3. Introduce encrypted image storage only after defining upload validation, retention and access controls.
4. Add richer textile taxonomy and configurable care rules with source attribution and versioned recommendations.
5. Add maintenance reminders through an explicit opt-in notification channel.
6. Add import with dry-run validation, duplicate detection and reversible batches.
7. Add audit-log retention and export policies.
8. Add backup scheduling, restore drills and monitoring integration.
9. Consider PostgreSQL only when multi-user concurrency, remote hosting or integration requirements justify it.
10. Add load tests and threat-model review before any public deployment.

## Product boundaries

No cloud sync, retailer integrations, image/OCR pipeline, automated chemical-treatment advice, or multi-tenant identity system is claimed in this branch. The current release prioritises a reliable, private local household record.
