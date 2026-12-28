# JARVIS 7.42 — Julia Accessible Workspace

Incremental release based on 7.41.

## Implemented
- Windows UI Automation through optional `pywinauto` UIA backend: read visible top-level windows, inspect accessible descendants, and invoke only an explicitly identified visible/enabled Button, MenuItem, Hyperlink or TabItem after a confirmation ticket. No arbitrary shell, keyboard injection or global mouse clicks.
- Multimodal memory index stores references, SHA-256, task association and permission scope. It does not silently ingest or interpret file contents; the `uri` must point to a user-authorized source.
- Persistent workflow with ordered steps, checkpoints, artifact references and Markdown report.
- Android native bridge methods `shareText` and `openHttpsUrl`, callable only when the WebView is on the paired server origin. Uses Android system chooser / ACTION_VIEW; no arbitrary package launch.
- Blender 4.x starter rig script and phoneme-token-to-viseme scheduler.

## New API
- `GET /api/v742/julia/capabilities`
- `GET /api/v742/desktop/windows`
- `POST /api/v742/desktop/controls`
- `POST /api/v742/desktop/prepare-invoke`
- `POST /api/v742/desktop/confirm-invoke`
- `POST/GET /api/v742/memory/references`
- `POST /api/v742/julia/workflows`
- `GET /api/v742/julia/workflows/{id}`
- `POST /api/v742/julia/workflows/{id}/steps/{step_id}/checkpoint`
- `GET /api/v742/julia/workflows/{id}/report`

## Windows
Install `requirements-windows-desktop.txt` in the Windows environment. UIA endpoints return a clear unsupported response outside Windows. UIA Invoke is revalidated against title, PID, AutomationId, control type, enabled and visible state at confirmation time.

## Android
The native WebView bridge accepts share/open requests only while the paired trusted server origin is active. `openHttpsUrl` permits HTTPS URLs only. Android native build/device verification is still required. POST_NOTIFICATIONS permission is declared for future notification delivery; this release does not claim an FCM/push service.

## Julia 3D
`tools/blender/build_julia_rig_v742.py` imports the modular v736 GLB, creates a heuristic humanoid armature and two-nearest-bone weights, and adds facial shape-key slots to meshes named like head/face. This is a starter rig, not production-quality deformation: proportions, weights, facial geometry and animations require Blender review and sculpting. Run with Blender 4.x and validate exported GLB in the molecular/3D asset viewer or Blender.
`julia_phoneme_v742.js` maps supplied phoneme tokens to viseme names. It does not perform speech recognition or phonemization; connect a trusted phonemizer/TTS engine to provide tokens and timing.

## Memory and privacy
References are metadata pointers with hashes. Private references are hidden from non-owner scopes. Do not store credentials, secrets or sensitive personal data. File access remains governed by the source application's permissions.

## Validation
Tests in `tests/test_v742_workspace.py` cover memory scope, workflow persistence, report generation and UIA confirmation gating. Windows UIA, Android native intents and Blender export require real-device/platform testing and are not claimed as tested in Linux.
