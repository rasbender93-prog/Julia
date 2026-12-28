# JARVIS 7.32 — Julia Windows Desktop Agent

Incremental release based on JARVIS 7.31.

## New capability

Julia can request a list of visible Windows windows (titles only) and, after a separate confirmation, bring one selected window to the foreground. This is the first live Windows desktop integration in this lineage.

## Endpoints

- `GET /api/v732/desktop/windows` — authenticated; returns visible window titles and ephemeral window IDs on Windows. Other platforms return `available: false`.
- `POST /api/v732/desktop/focus` — authenticated; body `{ "window_id": "...", "confirmed": true }`; focuses only a currently visible window after confirmation.

## Boundaries

No screenshots, content scraping, keyboard/mouse injection, shell execution, arbitrary application commands, document edits, or remote device control. This release only discovers window titles and requests foreground focus. Windows may refuse foreground activation depending on OS focus policy.

## Run

Use the existing JARVIS 7.31 installation procedure. The Windows window agent runs in the same local process; no separate background service or startup persistence is installed.
