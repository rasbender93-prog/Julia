# JARVIS 7.7 — Research Synthesis Workspace

## Entrega
Camada de síntese estruturada e auditável sobre referências já armazenadas no catálogo 7.6. Não gera conclusões científicas automaticamente: preserva metadados, resumos disponíveis, proveniência e avaliações humanas.

## API
- `POST /api/v77/syntheses` — cria rascunho com `title`, `research_question` e `record_ids` (1–50 IDs do catálogo).
- `GET /api/v77/syntheses` — lista rascunhos.
- `GET /api/v77/syntheses/{synthesis_id}` — recupera um rascunho.

Todas as rotas exigem o mecanismo de autenticação já usado pelo JARVIS.

## Salvaguardas metodológicas
- Somente IDs existentes no catálogo podem ser incluídos.
- O conteúdo é limitado a metadados, resumo já catalogado e avaliação manual registrada.
- Ausência de resumo é explicitada; não se completa com conteúdo inventado.
- O resultado nasce como `draft`, não como artigo pronto nem recomendação clínica.
- Não infere causalidade, eficácia, qualidade metodológica ou nível de evidência.
- A seleção limita-se a 50 referências por rascunho.

## Testes
Suíte completa: 175 testes aprovados no ambiente de desenvolvimento.
