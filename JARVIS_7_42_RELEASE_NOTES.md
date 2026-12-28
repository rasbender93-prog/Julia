# JARVIS 7.42 — Julia Accessible Workspace

Release date: 2026-12-27
Base: JARVIS 7.41

## Summary
This release adds accessible Windows UI Automation, permission-scoped multimodal reference memory, durable workflow checkpoints/reports, Android native share/open intents, and a Blender starter-rig generator with phoneme-token viseme scheduling.

## Honest capability boundaries
- Windows UIA has been unit-tested with mocks only. Real desktop automation must be tested on Windows with the target app and its accessibility tree. Only `InvokePattern` on an allowlisted control type is implemented; no arbitrary mouse/keyboard injection.
- Android bridge source is updated but has not been built or run on a physical device. It only allows ACTION_SEND and HTTPS ACTION_VIEW while the WebView is on the paired server origin. No arbitrary app package launch or push-notification service is claimed.
- Blender rig script is source code, not a finished exported character. It creates heuristic weights and facial shape-key slots; facial geometry sculpting and animation cleanup are required. No Blender runtime/export validation was available here.
- Phoneme scheduler consumes phoneme tokens from an external phonemizer; it does not infer phonemes from text/audio itself.
- Multimodal memory stores metadata references and hashes, not extracted semantic embeddings or automatic image/document interpretation.

## Verification
- Full test suite: 363 passed.
- Python compileall: passed.
- JavaScript syntax check: passed.
- FastAPI import/route smoke test: passed; 331 routes, including 11 new 7.42 routes.
- Two existing Biopython warnings remain.
- ZIP integrity and secret exclusion checked at packaging.
