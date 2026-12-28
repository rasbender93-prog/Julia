# JARVIS 7.20 — Gestão de evidências e rastreabilidade científica

## Objetivo
Conectar projetos de pesquisa a fontes documentais e afirmações, permitindo acompanhar de onde vem cada conclusão e quais limitações foram registradas.

## Funcionalidades
- Registro de projetos e perguntas de pesquisa.
- Registro de publicações, datasets, registros de bases, revisões, análises e diretrizes.
- Campos para DOI/accession, URL HTTPS, nível de evidência, síntese e limitações.
- Registro de afirmações com vínculo a fontes do mesmo projeto.
- Relatório de rastreabilidade com fontes não vinculadas e afirmações sem fonte.

## Interpretação
O nível de evidência é uma classificação documental selecionada pelo pesquisador, não uma avaliação automática. O JARVIS não verifica a validade de artigos, não pontua risco de viés, não infere causalidade e não substitui revisão por pares.

## Aplicação à linha de pesquisa atual
A estrutura pode organizar separadamente:
1. evidências genômicas e multiômicas sobre biopolímeros;
2. literatura de propriedades de celulose bacteriana, PHA, alginato, quitina e lignocelulose;
3. publicações sobre compósitos com grafeno ou nanotubos preexistentes;
4. resultados de análises computacionais descritivas;
5. hipóteses e conclusões com suas ressalvas.

## Limites
Somente registro e análise documental/computacional. Não acrescenta protocolos de laboratório, engenharia genética, síntese de nanomateriais ou procedimentos físicos.

## Endpoints
- `GET /api/v720/evidence/status`
- `POST /api/v720/evidence/projects`
- `GET /api/v720/evidence/projects`
- `POST /api/v720/evidence/items`
- `GET /api/v720/evidence/items?project_id=...`
- `POST /api/v720/evidence/claims`
- `GET /api/v720/evidence/claims?project_id=...`
- `GET /api/v720/evidence/report/{project_id}`
