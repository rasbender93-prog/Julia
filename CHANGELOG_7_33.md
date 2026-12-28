# JARVIS 7.33 — Browser & Game Accessibility Bridge

- Added supervised HTTPS site opening with optional domain allowlist (`JARVIS_BROWSER_ALLOWED_DOMAINS`).
- Added local Playwright/CDP form-draft filling for ordinary labeled text inputs only; never submits forms.
- Sensitive field labels (credentials, identity, contact, financial, account and health) are blocked; values are not written to audit logs.
- Added explicit allowlist for offline single-player games (`JARVIS_ALLOWED_SINGLEPLAYER_GAMES`).
- Game control sends one discrete arrow/space/enter/escape key press only to the allowlisted foreground process.
- No key holds, combos, macros, loops, multiplayer automation, anti-cheat interaction or purchase/payment flows.
- Julia UI gains browser and game accessibility panels.
- Browser form filling requires Playwright and a local Chromium CDP endpoint at 127.0.0.1:9222; this is optional and not installed automatically.
