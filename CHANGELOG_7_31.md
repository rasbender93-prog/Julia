# JARVIS 7.31 — Julia Desktop Peripheral Bridge

- Adds a typed catalog of desktop/application adapter contracts.
- Includes templates for Windows Accessibility, browser, FreeCAD, Arduino IDE and Raspberry Pi.
- Adds authenticated `GET /api/v731/desktop/adapters` and a Julia UI panel.
- Explicitly reports template-only status; no live adapter connections are claimed.
- All adapter contracts are read-only; no arbitrary shell, input injection, remote GPIO or document writes.
- Preserves the JARVIS 7.30 Julia avatar and supervised allowlisted app-launch flow.
