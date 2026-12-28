# JARVIS 7.34 — Julia Desktop Interface

## Novidades
- Windows UI Automation (pywinauto opcional): inspeção de controles acessíveis; ativação confirmada somente de botão único.
- Navegação de abas Chromium local via CDP em `127.0.0.1:9222`; HTTPS e allowlist obrigatórios.
- Pré-visualização de rótulos/tipos de campos sem ler valores; preenchimento de rascunho em lote, sem submissão.
- Contratos de adaptadores somente leitura para FreeCAD e Arduino IDE.
- Perfis de teclas discretas para jogos próprios/offline de um jogador.
- Voz local do navegador para Julia, com botão para interromper e animação visual sincronizada com eventos de fala.

## Dependências opcionais no agente Windows
- `pywinauto` para UI Automation.
- `playwright` Python e Chromium local com CDP vinculado exclusivamente a `127.0.0.1:9222` para abas e prévia de formulários.
- Configure `JARVIS_BROWSER_ALLOWED_DOMAINS` antes de usar navegação e formulários.
- Configure `JARVIS_FREECAD_EXE` e `JARVIS_ARDUINO_IDE_EXE` para o status dos adaptadores.

## Limites e segurança
- UIA só inspeciona nomes/tipos/IDs acessíveis e só invoca um Button com confirmação. Não lê conteúdo de campos nem digita texto genericamente.
- Formulários: não lê valores existentes, bloqueia campos sensíveis, não envia/submete formulários.
- Navegador: apenas Chromium local, HTTPS, domínios permitidos.
- FreeCAD/Arduino: conectores somente de leitura/estado nesta versão; sem macros ou alterações de documentos.
- Jogos: somente um evento de tecla por confirmação, jogo próprio/offline e perfil permitido; sem macros, repetição ou multiplayer.
- Voz: SpeechSynthesis do navegador; não grava nem envia áudio.

## APIs
- `GET /api/v734/desktop/uia/elements`
- `POST /api/v734/desktop/uia/invoke`
- `GET /api/v734/browser/tabs`
- `POST /api/v734/browser/activate-tab`
- `POST /api/v734/browser/navigate-tab`
- `GET /api/v734/browser/form-preview?index=0`
- `POST /api/v734/browser/fill-previewed`
- `GET /api/v734/adapters/status`
- `GET /api/v734/games/profiles`
- `POST /api/v734/games/profile-key`
