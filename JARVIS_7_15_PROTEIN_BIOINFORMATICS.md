# JARVIS 7.15 — Protein Bioinformatics Lab

## Objetivo
Adicionar análise descritiva de sequências proteicas usando `Bio.SeqUtils.ProtParam.ProteinAnalysis` do Biopython.

## Funcionalidades
- Entrada de sequência simples ou um único registro FASTA.
- Validação estrita dos 20 aminoácidos canônicos; símbolos ambíguos (X, B, Z, J, U, O) não são aceitos nesta etapa.
- Comprimento, massa molecular teórica, ponto isoelétrico teórico, aromaticidade, índice de instabilidade, GRAVY e frações empíricas de propensão de estrutura secundária.
- Composição percentual de aminoácidos.
- Hash SHA-256 para rastreabilidade.
- Histórico SQLite de métricas sem persistir a sequência original.
- API autenticada e painel `/workspace`.

## Endpoints
- `GET /api/v715/bioinformatics/proteins/status`
- `POST /api/v715/bioinformatics/proteins/analyze` com `{ "sequence_text": "...", "save": true }`
- `GET /api/v715/bioinformatics/proteins/analyses?limit=30`

## Limitações científicas
Os valores são estimativas teóricas baseadas na sequência e nos modelos implementados pelo Biopython. Não constituem previsão de estrutura 3D, função, atividade, estabilidade experimental, interação, patogenicidade ou relevância clínica. As frações de hélice/turn/folha são propensões empíricas, não uma estrutura secundária prevista. A análise não substitui ferramentas especializadas nem validação experimental.

## Privacidade e segurança
A sequência é processada em memória, não é enviada a serviços remotos e não é gravada no SQLite. O histórico mantém apenas identificador do registro, comprimento, hash e métricas derivadas.
