# JARVIS 5.0 — Consent-Gated Ecosystem

- Added durable SQLite human-consent requests with expiry, decision notes, and audit events.
- Added repository capability registry for Orca, Strata, Magnitude, WiFi Optimizer, WiFi Radar, RunPod Plugins, MoneyPrinterTurbo, OpenToonz, FreeMoCap, Natron, Juridico Open and REA.
- Added `/api/v4/repositories`, `/api/v4/consents`, `/api/v4/consents/{id}/decision` and `/api/v4/consents/{id}/authorize-check`.
- Authorization check is deliberately non-executing: no repository is claimed as connected and no external side effect is performed.
- Fail-closed policies: per-action approval for cloud spend, public publishing, network changes, agent code/file changes; participant consent for motion capture; read-only legal research; REA restricted to authorized targets.
- Existing JARVIS 4.9 GLB exporter and previous APIs are preserved.
