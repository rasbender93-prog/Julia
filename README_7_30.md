# JARVIS 7.30 — Julia

Julia is the anime-inspired visual companion for the JARVIS desktop interface.

## Desktop app connection

Configure only trusted application names and absolute executable paths in `.env`:

`JARVIS_ALLOWED_APPS=notepad=C:\\Windows\\System32\\notepad.exe;calc=C:\\Windows\\System32\\calc.exe`

Restart JARVIS after changing the allowlist. Julia lists the configured names and requests explicit confirmation before opening an application. The server requires the normal JARVIS bearer token. Executable paths are not returned to the browser.

This release provides a supervised application-launch adapter, not universal peripheral/HID emulation. It does not type into arbitrary windows, click arbitrary screen coordinates, monitor other applications, capture the desktop continuously, or access microphone/camera. Additional adapters should use documented app APIs or accessibility interfaces with per-app permissions, visible action previews, audit logs and an emergency stop.
