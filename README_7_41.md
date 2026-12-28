# JARVIS 7.41 — Julia Multimodal & Device Handoff

Incremental release based on 7.40. Main additions:

- Julia multimodal capability endpoint and expressive avatar controls (neutral, happy, thinking, concerned, wave).
- Browser speech synthesis and explicit speech recognition remain client-side; speaking responses emits approximate viseme events to the GLB avatar.
- Windows desktop inventory restricted to executables listed in `JARVIS_ALLOWED_APPS`. On Windows, visible top-level window titles are enumerated only for matching allowlisted processes when `psutil` is installed. App launch uses a two-step prepare/confirm ticket and `subprocess.Popen([...], shell=False)`.
- Android/browser handoff: user-selected file upload (8 MB limit and MIME allowlist), Web Share API, and permission-gated browser notifications backed by a server queue.
- Authenticated API namespace `/api/v741/*`.

## Windows setup

Set `JARVIS_ALLOWED_APPS` in the local environment or `.env` using semicolon-separated `key=absolute-executable-path` entries, e.g. `JARVIS_ALLOWED_APPS=notepad=C:\\Windows\\System32\\notepad.exe;freecad=C:\\Program Files\\FreeCAD 1.0\\bin\\FreeCAD.exe`. Use only trusted executable paths. Restart JARVIS after changing the allowlist. The desktop panel first prepares a launch request; the user must confirm it. No arbitrary shell, keyboard/mouse automation, hidden capture, or window manipulation is included.

`psutil` is optional for process/window inventory. If absent, the application catalog and confirmed launch workflow remain available, but process/window discovery is unavailable.

## Android

Open the same JARVIS server from the Android browser/PWA and authenticate. The file picker uploads only the file explicitly selected by the user. Web Share delegates to the Android system share sheet when supported. Notifications require a browser permission grant and an explicit refresh action in this release; this is not a background push service. Android package-specific intents and native notification channels are not yet implemented.

## Security and limits

- All `/api/v741` routes require the existing JARVIS bearer authentication.
- Uploaded files are limited to 8 MiB and an explicit MIME allowlist; they are stored under `data/mobile_shared` with generated IDs.
- Notification delivery is queue/ack based and requires an authenticated connected client.
- Voice is user-initiated. Audio is not uploaded or stored by the server. Browser support varies.
- The current viseme mapping is a grapheme-based approximation, not phoneme-aligned lip sync.
- Window inventory is read-only and limited to visible windows owned by allowlisted executable processes. UI Automation/control is deferred to a later release and must use explicit per-action confirmation.

## Validation

Run `python -m pytest -q`. The release was validated in Linux; Windows-specific enumeration and Android device behavior require tests on the actual target devices.
