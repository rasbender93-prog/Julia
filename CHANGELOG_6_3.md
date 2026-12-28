# JARVIS 6.3

- Added Android encrypted local outbox and inbound event review cache.
- Added Android sync status, push, pull, note queue, and review controls.
- Added accepted/duplicate/conflict operation ID reporting.
- Added entity base-version conflict detection on the server.
- Hardened credential-key filtering for nested/camelCase payloads.
- Enforced HTTPS at the pairing redemption endpoint.
- Restricted Android WebView navigation and external resource loading to the exact paired origin.
- Restored the paired session at startup while retaining a local device-management screen.
- Updated Android/Windows packaging metadata and CI release artifacts to 6.3.
- No automatic network changes, external hosting, or paid services.
- Encrypted incremental event payloads at rest using AES-256-GCM and a protected local key file / optional environment key.
- Restricted Android JavaScript bridge actions to the packaged local management screen; added native confirmation before session revocation.
- Restored existing paired session metadata on launch and bounded encrypted local outbox storage.
