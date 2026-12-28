# JARVIS 7.13 — Sequence Alignment & Database Discovery

## Implementado
- Alinhamento pareado global/local executado localmente com `Bio.Align.PairwiseAligner`.
- Cálculo descritivo de score, identidade percentual e extensão alinhada.
- Persistência local apenas de métricas e hashes; sequências não são persistidas.
- Catálogo de fontes institucionais: ENA, UniProt, Ensembl, InterPro, PDBe, Europe PMC e EMBL-EBI Search.
- Catálogo educacional: EMBL-EBI Training, e-Aulas USP e disciplinas de Bioinformática da UFPR.
- Busca remota de metadados limitada a endpoints fixos de UniProt e ENA, com timeout, limite de resultados e tamanho máximo de resposta.
- Sequências usadas no alinhamento não são transmitidas aos bancos remotos.

## Rotas
- `GET /api/v713/bioinformatics/status`
- `GET /api/v713/bioinformatics/resources`
- `POST /api/v713/bioinformatics/search` (`provider`: `uniprot` ou `ena`)
- `POST /api/v713/bioinformatics/align` (`mode`: `global` ou `local`)
- `GET /api/v713/bioinformatics/alignments`

Todas as rotas são autenticadas pelo token principal do JARVIS.

## Fontes institucionais e curriculares
- EMBL-EBI Services: https://www.ebi.ac.uk/services/
- EMBL-EBI Training — ferramentas e APIs: https://www.ebi.ac.uk/training/events/introduction-embl-ebi-bioinformatics-tools-framework/
- EMBL-EBI Training — recuperação de dados e Job Dispatcher: https://www.ebi.ac.uk/training/events/bioinformatics-tools-and-data-retrieval/
- UniProt REST API: https://rest.uniprot.org/
- ENA Portal API: https://www.ebi.ac.uk/ena/portal/api/
- Ensembl REST API training: https://www.ebi.ac.uk/training/online/courses/ensembl-rest-api/
- e-Aulas USP — Processamento e análise de dados RNA-seq: https://eaulas.usp.br/portal/video.action?idItem=23555
- e-Aulas USP — Introdução à Bioinformática: https://eaulas.usp.br/portal/home/video?idItem=26083
- UFPR — Disciplinas de Bioinformática: https://www.bioinfo.ufpr.br/disciplinas.html

The short `share.google` URLs supplied in the conversation could not be resolved by the web retrieval service. The catalog therefore uses independently verified institutional pages matching the named sources; the exact content behind each shortened link is not claimed to have been inspected.

## Limites e interpretação
- Similaridade/alinhamento não demonstra homologia, função, causalidade, patogenicidade ou relevância clínica.
- Consultas externas recuperam metadados públicos; nenhuma sequência inserida no formulário de alinhamento é enviada.
- Respeitar termos de uso, políticas de citação e limites dos provedores.
- Não copiar nem redistribuir conteúdo audiovisual da USP; abrir a página original e respeitar a licença exibida nela.
- Não substitui análise profissional ou validação científica independente.
