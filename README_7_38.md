# JARVIS 7.38 — Julia + OpenJarvis + Android

Esta versão adiciona a ponte de conversação ao OpenJarvis, diagnóstico do CLI e manifesto de recursos móveis. A instalação OpenJarvis permanece separada e transparente. Leia `GUIA_OPENJARVIS_WINDOWS_7_38.md` antes da configuração.

Novos endpoints:
- `GET /api/v738/openjarvis/status`
- `POST /api/v738/openjarvis/ask`
- `GET /api/v738/mobile/capabilities`

Configuração opcional: `JARVIS_OPENJARVIS_EXE=C:\\caminho\\jarvis.exe`.

O Android usa o cliente Capacitor/PWA já existente, pareamento HTTPS e sessões de dispositivo com escopo limitado. Não é incluído APK compilado.
