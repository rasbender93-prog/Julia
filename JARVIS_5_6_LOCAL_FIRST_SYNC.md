# JARVIS 5.6 — Local-first sync foundation

## Purpose
Prepare JARVIS for multiple devices while no always-on host exists. This release adds a local append-only operation ledger and manually exchanged JSON bundles. It does **not** create a cloud service or network synchronization.

## Endpoints
- `GET /api/v4/sync/status`: local device ID and queue counts.
- `POST /api/v4/sync/queue`: append a note/task/preference operation.
- `GET /api/v4/sync/export`: export pending/conflict operations as `jarvis-sync-v1`.
- `POST /api/v4/sync/import`: validate and append bundle operations idempotently.

All routes require the existing JARVIS API token. Import never applies content to live notes/tasks/preferences; it only adds entries to a pending queue. Conflict resolution and application are intentionally deferred until entity-specific merge semantics exist.

## Data and safety
- Ledger: `data/sync_ledger.sqlite` (override with `JARVIS_SYNC_DB`).
- Device ID: `data/device_id` (override with `JARVIS_DEVICE_ID_FILE`), created locally with restrictive file permissions where supported.
- Payload limit: 64 KiB; maximum 500 operations per bundle.
- Only `note`, `task`, and `preference` entity types are accepted.
- Obvious credential fields are rejected. Do not put health, financial account, authentication, or other sensitive data in sync payloads.
- No automatic network transport, background polling, cloud account, paid service, VPN, firewall, router, or OS changes.
- Back up the sync ledger together with the application data before moving devices. Do not treat bundle SHA-256 as a digital signature or identity proof.

## Current limitation
With no separate powered-on host and no external service, JARVIS cannot remain remotely available when the Windows PC is off. This release supports local queueing and manual transfer only. HTTPS, authenticated device pairing, encryption-at-rest, conflict review UI, and an actual transport are future work requiring explicit design and approval.
