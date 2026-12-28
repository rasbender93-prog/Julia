# JARVIS 5.7 — Device Pairing & Encrypted Sync

## Objetivo
Evoluir a sincronização local-first da 5.6 com pareamento de dispositivos, revogação, pacotes criptografados e revisão humana de conflitos. Esta versão não implanta servidor remoto, não abre portas e não ativa sincronização automática.

## Novos endpoints
- `POST /api/v4/devices/pairing-code` — cria código de oito dígitos, válido por 10 minutos e uso único (requer token administrativo).
- `POST /api/v4/devices/pair` — troca o código por identidade e token de sessão do dispositivo; o token é mostrado uma única vez.
- `GET /api/v4/devices` — lista dispositivos sem revelar hashes ou tokens.
- `POST /api/v4/devices/{device_id}/revoke` — revoga sessão.
- `POST /api/v4/sync/export/encrypted` — exporta bundle usando AES-256-GCM e PBKDF2-HMAC-SHA256.
- `POST /api/v4/sync/import/encrypted` — descriptografa e encaminha à fila de importação já existente; não aplica dados automaticamente.
- `POST /api/v4/sync/conflicts` e `GET /api/v4/sync/conflicts` — registrar e consultar conflitos.
- `POST /api/v4/sync/conflicts/{conflict_id}/review` — decisões permitidas: `keep_local` ou `defer`.

## Segurança e limitações
- Código de pareamento e token de dispositivo são armazenados somente como SHA-256; o token original é retornado apenas no pareamento.
- Códigos expiram em 600 segundos e são de uso único.
- Pacotes usam AES-256-GCM com salt e nonce aleatórios e PBKDF2-HMAC-SHA256 (310.000 iterações). Frase-senha mínima: 12 caracteres.
- A frase-senha não é persistida pelo servidor nem pelo painel.
- O endpoint de pareamento é público por desenho, mas exige código válido; deve ser servido somente em HTTPS quando houver transporte de rede.
- A autenticação de dispositivo ainda não substitui a autenticação administrativa da API em todos os endpoints; não configurar acesso público antes da próxima etapa de autorização por sessão.
- Não existe sincronização automática, transporte peer-to-peer, E2E entre dispositivos ou servidor sempre ligado.
- `keep_local` encerra a revisão preservando a versão local; `defer` mantém a decisão adiada. Nenhuma opção aplica conteúdo remoto.
- Requer `cryptography>=42.0`.

## Testes
Inclui testes de pareamento de uso único, armazenamento somente de hash, revogação, criptografia/descriptografia, detecção de alteração e revisão de conflitos.
