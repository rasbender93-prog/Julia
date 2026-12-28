# JARVIS 4.4 — Research Core

## Novidades
- Catálogo bibliográfico nativo com busca pública Crossref/OpenAlex.
- Normalização de DOI, deduplicação, cache SQLite, proveniência e associação a projetos.
- Entrada manual de referências por API e exportação RIS/BibTeX.
- Recuperação de resumo OpenAlex a partir do índice invertido, quando disponível.
- Política opcional de navegação acadêmica pública inspirada no browser-use; não instala nem executa o agente.
- Adaptador opcional de anotação de detecções usando supervision; não inclui detector ou modelo de inferência.
- Metodologia de engenharia inspirada no obra/superpowers: especificação, tarefas pequenas, TDD, depuração sistemática e verificação.

## Compatibilidade e segurança
- Evolução aditiva sobre JARVIS 4.3; rotas e módulos anteriores preservados.
- Nenhuma dependência opcional instalada automaticamente.
- Sem login automatizado, submissão de formulários, bypass de controles, scraping agressivo ou download de conteúdo protegido.
- O catálogo armazena metadados e não substitui a conferência do artigo original.

## Verificação
- `PYTHONPATH=. pytest -q`: 60 testes aprovados.
- `python -m compileall -q jarvis`: aprovado.
- Rotas bibliográficas e status de ferramentas carregadas na aplicação FastAPI.
- Permanecem dois avisos de depreciação FastAPI (`on_event`) herdados da aplicação-base.
