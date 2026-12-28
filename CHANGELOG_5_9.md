# JARVIS 5.9 — Recovery & PWA Readiness

- Added authenticated read-only endpoint `GET /api/backup/verify/{backup_id}` to validate a local backup archive and report its SHA-256 without restoring or modifying the active database.
- Kept restore offline/CLI-only to avoid replacing a live SQLite database during concurrent requests.
- Updated FastAPI release identity to 5.9 / 0.5.9.
- Added Android PWA installation guide clarifying ZIP vs APK, server prerequisites, HTTPS requirement, LAN testing limits, offline limitations and network safety.
- No server provisioning, paid services, VPN activation, firewall changes or router changes are performed.
