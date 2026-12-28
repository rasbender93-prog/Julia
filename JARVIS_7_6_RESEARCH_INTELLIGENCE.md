# JARVIS 7.6 — Research Intelligence Engine

## Objetivo
Ampliar o espaço de pesquisa 7.5 com busca bibliográfica rastreável, classificação humana de evidências, perguntas de pesquisa e exportação de referências.

## Capacidades
- Busca em Crossref e OpenAlex por meio do catálogo existente.
- Busca em PubMed e Europe PMC por meio dos provedores biomédicos existentes.
- Deduplicação e persistência local dos metadados recuperados.
- Avaliações de evidência vinculadas aos registros, com população, tamanho da amostra, limitações, relevância e nota do revisor.
- Classificação manual: revisão sistemática, estudo clínico humano, viabilidade humana, observacional, animal/pré-clínico, bancada, revisão narrativa, hipótese ou não classificado.
- Registro de perguntas de pesquisa por domínio.
- Exportação RIS e BibTeX.
- Interface acessível em `/workspace`; API autenticada sob `/api/v76`.

## Rotas
- `GET /api/v76/dashboard`
- `POST /api/v76/literature/search` — `{ "query": "...", "provider": "both", "rows": 10 }`
- `GET /api/v76/literature`
- `GET /api/v76/literature/export?format=ris` ou `bibtex`
- `GET /api/v76/evidence`
- `POST /api/v76/evidence`
- `GET /api/v76/questions`
- `POST /api/v76/questions`

## Limites metodológicos
A classificação de evidência é inserida e revisada por uma pessoa. O JARVIS não determina automaticamente qualidade, risco de viés, eficácia, causalidade ou recomendação clínica. Metadados e resumos não substituem a leitura crítica do artigo completo. As buscas dependem de internet e disponibilidade dos provedores.

## Segurança e privacidade
O catálogo e as avaliações são armazenados no SQLite local. As consultas bibliográficas enviam apenas os termos de pesquisa aos provedores selecionados. Não há conexão com hardware neural, aquisição de sinais biológicos ou estimulação. O laboratório BCI permanece restrito a dados sintéticos.

## Atualização
Instale sobre a versão anterior preservando o banco de dados e os segredos locais existentes em backup protegido. Não substitua chaves de transporte existentes: a chave local pode ser necessária para decifrar dados de sincronização já armazenados. O ZIP de distribuição não deve conter banco de dados, `.env`, chaves ou certificados privados.

## Verificação
Suíte completa: `python -m pytest -q tests` — 173 testes aprovados no ambiente de desenvolvimento desta versão.
