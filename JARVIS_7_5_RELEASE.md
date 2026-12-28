# JARVIS 7.5 — Painel Unificado

Esta versão continua a árvore 7.0–7.4 e acrescenta o espaço de trabalho persistente local-first.

## Iniciar
1. Atualize a pasta do projeto preservando o `.env` e o banco de dados existentes.
2. Inicie o JARVIS pelo procedimento já usado na instalação anterior.
3. Abra `http://127.0.0.1:8765/workspace` e autentique com o mesmo token do JARVIS.
4. O painel apresenta os módulos e permite registrar notas de pesquisa e decisões no SQLite local.

## APIs adicionadas
- `GET /api/v75/dashboard`
- `GET /api/v75/notes`
- `POST /api/v75/notes`
- `GET /api/v75/decisions`
- `POST /api/v75/decisions`

Todas exigem o token principal JARVIS.

## Validação e limites
- 170 testes automatizados aprovados.
- `compileall` e verificação de rotas FastAPI aprovados.
- O arquivo ZIP passou na verificação de integridade.
- Não é APK/AAB nem instalador EXE compilado.
- Conectores externos continuam sem OAuth/API ao vivo; BCI permanece sintética; hardware é avaliado documentalmente; microfone/câmera não são ativados pelo painel.
