# JARVIS 7.41

- Unified multimodal Julia controls with expressive avatar states and voice-to-viseme event hooks.
- Added Windows allowlisted app inventory, optional visible-window title inspection for allowlisted process names, and prepare/confirm launch flow.
- Added Android/browser share-sheet handoff, user-selected file transfer, bounded MIME/size validation, notification queue and permission-gated browser notification display.
- Added 10 authenticated routes under `/api/v741`.
- Added isolated tests for file validation, notifications, intent catalog, desktop allowlist and multimodal capability claims.
- Explicit limitations: no arbitrary UI control, no background Android push, no Android package-specific intent execution, no server-side audio, approximate visemes.
