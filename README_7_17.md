# JARVIS 7.17 — Biopolymer Genomics Research

Consulte `JARVIS_7_17_BIOPOLYMER_GENOMICS_CARBON_RESEARCH.md` para objetivo, escopo, fontes e limitações.

## Execução
Use o instalador existente (`Instalar-JARVIS.bat` ou `Install-JARVIS.ps1`) e preserve o banco de dados/configurações da instalação anterior. A API requer autenticação. O painel fica em `/workspace`.

## Novos endpoints
- `GET /api/v717/biopolymer/status`
- `GET /api/v717/biopolymer/catalog?q=...`
- `GET /api/v717/biopolymer/objective`
- `GET /api/v717/biopolymer/map/{topic_id}`
- `POST /api/v717/biopolymer/notes`
- `GET /api/v717/biopolymer/notes`

## Segurança e validade
O módulo é documental/computacional e registra metadados e notas. Não implementa manipulação genética, procedimentos biológicos, síntese de grafeno/CNT ou testes de exposição. Não confunda correlação genômica com causalidade nem biopolímero com alótropo de carbono.
