# JARVIS 7.33

## Browser

- Opening sites: HTTPS only; public hosts only; confirmation required.
- Optional domain allowlist: `JARVIS_BROWSER_ALLOWED_DOMAINS=example.org,docs.example.net`.
- Form drafts: install Playwright in the local agent environment and run a Chromium instance with CDP bound to `127.0.0.1:9222`. The active tab must be HTTPS and allowed. Julia fills exact-label ordinary text inputs/textarea and never submits.
- Sensitive fields are blocked. Do not use this feature for passwords, personal identifiers, financial, account or health data.

## Games

Configure explicitly authorized offline single-player games:

`JARVIS_ALLOWED_SINGLEPLAYER_GAMES=puzzle=C:\\Games\\Puzzle\\puzzle.exe`

Julia can send one discrete arrow/space/enter/escape key press when that exact executable is foreground and the user confirms. No macros, combos, repeated input, online multiplayer automation or anti-cheat bypass.

## APIs

- `POST /api/v733/browser/open`
- `POST /api/v733/browser/fill-draft`
- `GET /api/v733/games`
- `POST /api/v733/games/press-key`

All endpoints require the existing JARVIS bearer token.
