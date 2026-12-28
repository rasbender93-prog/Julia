# JARVIS 4.5 — Research Intelligence

## Objetivo
Fechar o fluxo do núcleo de pesquisa: descoberta bibliográfica (4.4), importação, organização por projeto, protocolo de revisão e triagem auditável.

## Novidades
- Importação de referências RIS e BibTeX por `POST /api/v4/academic/literature/import`.
- Integração Zotero opcional e somente leitura, com credenciais fornecidas por variáveis de ambiente.
- Protocolos de revisão vinculados a projetos, com pergunta, critérios de inclusão/exclusão e bases consultadas.
- Triagem de título/resumo e texto completo, decisão `include`, `exclude` ou `maybe`, justificativa, revisor e data.
- Relatório de fluxo baseado nos registros e decisões efetivamente gravados.
- Coleção de evidências continua vinculada ao projeto acadêmico existente; não há cópia paralela do catálogo.

## Rotas novas
- `POST /api/v4/academic/literature/import` — importar RIS/BibTeX.
- `GET /api/v4/academic/zotero/status` — verificar configuração sem revelar chave.
- `POST /api/v4/academic/zotero/sync?project_id=...&limit=100` — importar metadados Zotero.
- `POST /api/v4/academic/reviews/protocols` — criar protocolo.
- `GET /api/v4/academic/reviews/protocols?project_id=...` — listar protocolos.
- `GET /api/v4/academic/reviews/protocols/{id}` — protocolo e fluxo.
- `POST /api/v4/academic/reviews/protocols/{id}/screen` — registrar/atualizar decisão.
- `GET /api/v4/academic/reviews/protocols/{id}/screenings` — decisões e justificativas.
- `GET /api/v4/academic/reviews/protocols/{id}/flow-report` — relatório preliminar do fluxo.

## Zotero
Configure no `.env` local: `JARVIS_ZOTERO_LIBRARY_ID`, `JARVIS_ZOTERO_LIBRARY_TYPE` (`users` ou `groups`) e `JARVIS_ZOTERO_API_KEY`. A chave não deve ser enviada no chat, versionada ou registrada em logs. A sincronização importa metadados; não apaga nem modifica itens no Zotero. O limite por chamada é 100 itens. A sincronização incremental/paginação completa ainda não está implementada.

## Limites científicos
- O relatório de fluxo é um rascunho calculado a partir dos registros vinculados e decisões existentes. Não é certificação PRISMA e não inventa contagens de bases, duplicatas removidas antes da importação, artigos não recuperados ou razões detalhadas de exclusão em texto completo.
- A triagem é registrada por pessoa identificada como revisor; não há classificação automática por IA nem dupla triagem independente/adjudicação nesta versão.
- A importação BibTeX cobre campos bibliográficos comuns, não todas as extensões/macros/strings do padrão BibTeX.
- Resumos e metadados precisam ser conferidos na fonte primária. Não se deve citar apenas porque o item foi importado.
- Nenhum texto integral protegido é obtido automaticamente.

## Verificação
- Testes da versão 4.5: importação RIS/BibTeX, criação de protocolo, fluxo, validação de vínculo e decisões inválidas.
- Suíte completa: 66 testes aprovados; dois avisos FastAPI `on_event` herdados da base.
- `python -m compileall -q jarvis` aprovado.
