# JARVIS 7.5 — Painel Unificado

## Entregas
- Painel web dedicado em `/workspace`, ligado à interface principal.
- Visão consolidada das etapas 7.0–7.5, métricas de memória aprovada, conectores catalogados, notas e decisões.
- Persistência SQLite local para notas de pesquisa e decisões de projeto.
- APIs autenticadas: `GET /api/v75/dashboard`, `GET/POST /api/v75/notes` e `GET/POST /api/v75/decisions`.
- Registro de notas por área e referência opcional; decisões com justificativa e estado inicial aberto.
- Atualização do status de versão para 7.5.0.

## Limites preservados
- Conectores de terceiros continuam em catálogo; não há OAuth nem sincronização automática.
- BCI segue exclusivamente sintética; nenhum acesso a hardware, estimulação ou protocolo humano.
- Voz e visão não são ativadas pelo painel; nenhuma captura contínua.
- As notas e decisões são dados locais do usuário; o painel não importa artigos completos automaticamente.

## Validação
- `python -m pytest -q tests`: 170 testes aprovados.
- `python -m compileall -q jarvis`: validado.
- ZIP testado após empacotamento.
- Não é APK nem instalador Windows compilado. Testes de instalação física Windows/Android ainda pendentes.
