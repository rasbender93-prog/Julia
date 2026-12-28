# JARVIS 6.3 — Android device sync and hardened pairing

## What changed

- The Android client now restores its encrypted device session on launch and opens a local management screen first.
- Pairing remains one-use and time-limited; the Android session token remains encrypted by Android Keystore AES-GCM.
- The Android management screen can enqueue a note locally, push queued operations, pull remote events, and mark received events as reviewed.
- Local outbox and inbound review events are stored inside the encrypted session envelope. No remote event is applied to application data automatically.
- Push responses now identify accepted, duplicate, and conflicting operation IDs. The Android client removes only accepted/duplicate entries from its local outbox; conflicts remain for review.
- Server-side sync checks entity `base_version` against the latest event version to detect concurrent edits.
- Sync payload validation rejects credential-like keys after normalizing camelCase and punctuation variants.
- Pair redemption rejects plain HTTP. Pairing must occur over HTTPS.
- Android WebView navigation is restricted to the exact paired HTTPS origin; cross-origin resources are blocked while connected.

## Android flow

1. Build and install the debug APK using the Android workflow or `gradle :app:assembleDebug` from `android-native/`.
2. Configure a valid HTTPS endpoint for the JARVIS server.
3. Generate a one-use pairing QR from the authenticated Windows/server panel.
4. Scan it in the JARVIS Android app.
5. Use the local **Sincronização segura** panel to check status, enqueue a note, push queued operations, or pull events.
6. Review pulled events. Marking an event reviewed is not the same as applying it to business data.
7. Tap **Abrir interface JARVIS** to open the server UI. Android Back returns to the local device/sync panel.

## Sync semantics

- Allowed entity types remain `note`, `task`, and `preference`.
- A new entity starts at `base_version=0`; each accepted event advances the expected base version by one.
- Stale base versions are returned as conflicts and are not accepted.
- Duplicate operation IDs from the same device with the same payload are idempotent.
- Events are an append-only exchange log. They are not silently applied to the main JARVIS database.
- Android limits the local outbox to 100 operations / 64 KiB and the encrypted inbound review cache to 64 KiB.
- Server-side event payloads are encrypted at rest with AES-256-GCM. A local 32-byte key is created in `data/device_transport.key` (or supplied as `JARVIS_DEVICE_SYNC_KEY` in 64-character hex). Back up this key securely together with the database; losing it makes encrypted event payloads unrecoverable.

## Security boundaries

- The master JARVIS API token is not stored in Android. The Android app uses a device-scoped bearer token.
- Device tokens are not exposed to page JavaScript.
- Android Keystore protects the encrypted session envelope, including local outbox and inbound review events. If the Keystore key is invalidated, the local envelope is cleared and the device must pair again.
- Native JavaScript bridge actions are available only on the packaged local management screen, not on the remote JARVIS page. Revocation requires a native confirmation dialog.
- Pairing and sync require HTTPS with a valid certificate. Do not bypass certificate validation or enable cleartext traffic.
- No firewall, router, VPN, or port configuration is changed by this release.

## Build and validation

- Python suite: `PYTHONPATH=. python -m pytest -q`.
- Python compile check: `python -m compileall -q jarvis`.
- Android debug APK: `cd android-native && gradle assembleDebug` (requires JDK 17, Android SDK platform 35, build-tools 35, and Gradle 8.9+).
- Windows installer: run `packaging/windows/build.ps1` on Windows with Python 3.11+, PyInstaller, and Inno Setup 6.

The current development container does not include Android SDK/Gradle or Windows, so native APK/EXE builds must be run by the CI workflow or on the corresponding platform. Source-level and Python tests do not substitute for a device/emulator test. The release workflow produces an installable debug APK and an unsigned AAB; a store-ready AAB requires the owner's signing key, supplied as protected CI secrets. No signing key is generated or embedded here.

## Remaining limitations

- The Android review queue is encrypted locally, but review does not yet merge data into native application records.
- Automatic background sync is not enabled; the user initiates push/pull.
- The Windows desktop package does not yet have an equivalent native device-sync tray client.
- A server must be reachable over HTTPS. This release does not provision a server, public DNS, certificates, OpenVPN, or router access.
