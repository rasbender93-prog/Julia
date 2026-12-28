# JARVIS 7.33 — Julia Browser & Game Accessibility

Incremental release based on 7.32.

## Implemented
- Supervised HTTPS site opening.
- Optional public-domain allowlist via `JARVIS_BROWSER_ALLOWED_DOMAINS`.
- Optional local browser form-draft fill through Playwright/CDP on `127.0.0.1:9222`; exact accessible labels, ordinary text fields only, no submit.
- Sensitive form labels blocked; entered values are not persisted to audit records.
- Allowlisted offline single-player game discovery via `JARVIS_ALLOWED_SINGLEPLAYER_GAMES`.
- Single discrete arrow/space/enter/escape key event, only when the allowlisted executable is the foreground process.
- Julia UI controls for browser and game accessibility.

## Not included
- No form submission, login, password, payment, account creation, purchase, or age-gated workflow.
- No multiplayer automation, macros, repeated inputs, key holds, combos, anti-cheat bypass, or game advantage automation.
- No arbitrary shell commands or remote browser control.

## Validation
Full pytest suite: 307 passed. Python compileall and JavaScript syntax check passed. Two legacy Biopython warnings remain. Native Windows window/game interaction requires validation on a Windows host; this build environment is Linux.
