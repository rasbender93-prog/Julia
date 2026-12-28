# JARVIS 7.30 — Julia Desktop Interface

- Renamed the on-screen companion to Julia.
- Replaced the simple vector avatar with an original anime-inspired SVG character.
- Added a supervised desktop app adapter panel.
- Added `GET /api/v730/desktop/apps`, which exposes only allowlisted app names, never executable paths.
- App launch uses the existing `/api/launch` endpoint, requires a bearer token and explicit confirmation, and continues to use `JARVIS_ALLOWED_APPS` with `shell=False`.
- No arbitrary keyboard/mouse injection, background screen capture, microphone or camera access was added.
- Existing JARVIS modules and APIs remain additive and preserved.
