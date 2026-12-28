# JARVIS 4.6 — Research Intelligence & Lifecycle

## Novidades
- Busca adicional em PubMed e Europe PMC com persistência no catálogo existente.
- SciELO listado como fonte pública com acesso manual; integração automatizada não declarada.
- Dupla triagem independente: dois revisores identificados, estados de concordância/divergência e adjudicação.
- Extração estruturada de evidências com campos predefinidos, localizador da fonte, responsável e nível de confiança.
- FastAPI atualizado para `lifespan`; removidos os handlers `@app.on_event("startup")` depreciados.
- Mantém catálogo, protocolos e dados da versão 4.5.

## Rotas
- `POST /api/v4/academic/literature/search-additional` — `pubmed`, `europe_pmc` ou `both`.
- `POST /api/v4/academic/reviews/protocols/{id}/votes` — voto independente.
- `GET /api/v4/academic/reviews/protocols/{id}/votes` — concordância/divergência.
- `POST /api/v4/academic/reviews/protocols/{id}/adjudicate` — decisão após duas avaliações.
- `POST /api/v4/academic/reviews/protocols/{id}/evidence` — extração estruturada.
- `GET /api/v4/academic/reviews/protocols/{id}/evidence` — consulta das extrações.

## Extração estruturada
Campos: desenho do estudo, população, tamanho da amostra, intervenção, comparador, desfechos, seguimento, estimativa de efeito, limitações e financiamento. Valores são inseridos por revisor humano; o JARVIS não inventa dados nem calcula risco de viés automaticamente.

## Limites
- PubMed e Europe PMC usam endpoints públicos; falhas de rede/provedor são retornadas sem fabricar resultados.
- SciELO é fonte de consulta manual nesta versão.
- Dupla triagem registra votos independentes e adjudicação; não garante cegamento entre revisores na interface.
- Não há meta-análise nem avaliação automática GRADE/RoB 2/ROBINS-I.
- A extração é auditável, mas não substitui conferência no texto original.
- A integração de visão segue dependente de modelo externo configurado; Supervision não é detector.
