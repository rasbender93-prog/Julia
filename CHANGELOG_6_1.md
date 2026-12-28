# JARVIS 6.1 — Easy Install, Windows Installer & Android Native Client

## Windows
- Added PyInstaller one-folder packaging entry point and spec.
- Added Inno Setup script for per-user installation under LocalAppData, desktop/start-menu shortcuts and optional launch.
- Added PowerShell build pipeline; Python environment and app data remain user-level.
- Packaged desktop runtime binds only to `127.0.0.1`; no firewall, router, VPN or startup-service changes.

## Android
- Added native Kotlin/WebView client source project (`android-native`).
- First-run screen accepts a user-supplied HTTPS server URL; it does not embed credentials or host the JARVIS backend.
- Cleartext HTTP and mixed content are disabled; invalid TLS certificates are rejected; navigation is restricted to the configured host.
- Added Android Gradle build job that produces a debug APK artifact. Release AAB signing remains a separate owner-controlled step.

## Web/PWA
- Updated product identity and service-worker cache to 6.1.
- Added concise installation guidance to the interface.
- Preserved the existing PWA as a browser-based alternative.

## Validation
- Existing project test suite plus 5 installer/client packaging tests.
- Native Android and Windows binaries are built by their respective CI runners; they are not fabricated on the Linux development runtime.
