# API JARVIS 7.39
Todas as rotas abaixo exigem `Authorization: Bearer <JARVIS_ACCESS_TOKEN>`.

- `GET /api/v739/julia/sessions` — lista sessões recentes.
- `POST /api/v739/julia/sessions` — cria `{ "title": "...", "device": "Android" }`.
- `GET /api/v739/julia/sessions/{id}` — retorna resumo salvo e mensagens.
- `POST /api/v739/julia/sessions/{id}/turn` — recebe `{ "message": "...", "device": "Windows" }`, encaminha ao OpenJarvis e persiste usuário/resposta.
- `PUT /api/v739/julia/sessions/{id}/context` — recebe `{ "context": {...}, "confirmed": true }`; sem confirmação não grava.
- `POST /api/v739/julia/sessions/{id}/close` — recebe `{ "confirmed": true }`.
- `GET /api/v739/julia/voice-capabilities` — declara capacidades de voz do navegador.

O identificador da sessão é um UUID hexadecimal de 32 caracteres. Mensagens têm limite de 8.000 caracteres; resumo contextual, 12.000. Sessões encerradas não aceitam novas mensagens.
