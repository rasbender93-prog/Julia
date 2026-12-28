# JARVIS 7.31 — Julia Desktop Peripheral Bridge

This additive release introduces a typed adapter catalog so Julia can become a consistent interface to other applications over time.

## Current behavior
- Julia retains its anime-style desktop companion interface.
- Existing allowlisted application launch remains confirmation-gated.
- New authenticated endpoint: `GET /api/v731/desktop/adapters`.
- Catalog templates: Windows Accessibility, browser, FreeCAD, Arduino IDE and Raspberry Pi.
- Templates are documentation/catalog entries only, not active connections.

## Security boundary
The new adapter catalog is read-only. It does not capture screens, inject keyboard/mouse input, run arbitrary shell commands, modify CAD/source files, flash microcontrollers, or issue remote Raspberry Pi commands. Actual connectors require a separately reviewed local agent, explicit per-application permissions, visible user approval and an emergency stop.

## API response
The endpoint returns protocol `JARVIS-Desktop-Peripheral/1`, adapter metadata, `template_only` status and security flags. Authentication uses the existing JARVIS bearer token.
