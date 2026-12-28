# JARVIS 7.17 — Genômica de biopolímeros e materiais carbono-biohíbridos

## Objetivo científico
Construir um mapa computacional rastreável que relacione anotações genômicas/ômicas públicas de sistemas naturais produtores de biopolímeros com propriedades publicadas de biopolímeros e compósitos biohíbridos que contenham materiais de grafeno ou nanotubos de carbono preexistentes.

### Questão central
Quais classes de polímeros biológicos e mecanismos de interface celular têm evidência publicada para apoiar compósitos de materiais carbonáceos mais úteis, seguros e sustentáveis — e o que a genômica realmente permite concluir?

## Escopo
- Celulose bacteriana.
- Polihidroxialcanoatos (PHA).
- Alginatos.
- Quitina/quitosana.
- Lignocelulose vegetal.
- Matrizes biopoliméricas combinadas em estudos publicados com grafeno ou nanotubos preexistentes.
- Análise documental de respostas celulares e ambientais relatadas em literatura.

O módulo não contém protocolos de cultivo, engenharia de organismos, edição genética, desenho de construções biológicas, procedimentos de exposição celular ou instruções de síntese/funcionalização de nanomateriais.

## Distinções científicas obrigatórias
1. Biopolímeros são macromoléculas biológicas; não são alótropos de carbono.
2. Biochar e carbono derivado de biomassa são materiais heterogêneos e não devem ser rotulados automaticamente como grafeno.
3. Grafeno e nanotubos têm estruturas de carbono sp2; a informação genômica não codifica diretamente a geometria, quiralidade, diâmetro ou pureza dessas estruturas.
4. A genômica pode caracterizar organismos e vias biológicas em nível observacional; correlação ômica não prova causalidade.
5. Estudos de compósitos com nanocarbonos precisam ser acompanhados de dados de caracterização, biocompatibilidade, persistência ambiental e limitações.

## Fontes iniciais para a biblioteca científica
- Thamarai et al. (2024). *Recent advancements in biosynthesis, industrial production, and environmental applications of polyhydroxyalkanoates: A review*. Bioresource Technology Reports. DOI: 10.1016/j.biteb.2024.101957. https://www.sciencedirect.com/science/article/pii/S2589014X24001981
- Bodhe et al. (2024). *A comprehensive review on polyhydroxyalkanoate: Genetic engineering to enhance production and feedstocks assimilation as green alternative for Petrochemical plastics*. Biocatalysis and Agricultural Biotechnology. DOI: 10.1016/j.bcab.2024.103419. https://www.sciencedirect.com/science/article/pii/S1878818124004031
- *A review of carbon nanomaterials/bacterial cellulose composites for nanomedicine applications* (2024). Carbohydrate Polymers. DOI: 10.1016/j.carbpol.2023.121445. https://www.sciencedirect.com/science/article/pii/S0144861723009104
- *Functional Carbon from Nature: Biomass-Derived Carbon Materials and the Recent Progress of Their Applications* (2023). Advanced Science. https://pmc.ncbi.nlm.nih.gov/articles/PMC10238227/
- *A route towards graphene from lignocellulosic biomass: Technicality, challenges, and their prospective applications*. Journal of Cleaner Production. https://www.sciencedirect.com/science/article/pii/S0959652622046649
- *Recent advances in biomass-derived graphene and carbon nanotubes* (2022). https://www.sciencedirect.com/science/article/pii/S2589234722000306
- *Graphene oxide and bacteria interactions: what is known and what should we expect?* (2024). https://pmc.ncbi.nlm.nih.gov/articles/PMC10826346/
- EMBL-EBI resources: https://www.ebi.ac.uk/
- NCBI Gene Expression Omnibus (GEO): https://www.ncbi.nlm.nih.gov/geo/
- Europe PMC: https://europepmc.org/

## Critérios de qualidade do projeto
- Registrar fonte, data, identificador e tipo de evidência.
- Separar revisão, dado experimental publicado, análise computacional e hipótese.
- Distinguir propriedades medidas de inferências.
- Não extrapolar resultado de uma espécie ou sistema para todos os organismos.
- Incluir segurança biológica e ambiental como dimensões obrigatórias.
- Preservar dados originais de terceiros e registrar apenas metadados/notas no banco local.

## Funcionalidades 7.17
- Catálogo de cinco classes de biopolímeros.
- Catálogo de quatro relações biohíbridas.
- Objetivo científico e critérios de sucesso.
- Mapas de pesquisa por tema.
- Registro local de perguntas, interpretações, nível de evidência e URLs.
- API autenticada e painel `/workspace`.

## Limitações
A versão não faz consultas remotas automáticas a GEO/ENA/UniProt; apenas organiza o escopo e as fontes públicas para pesquisa futura. Não treina modelos com dados biológicos nem realiza experimentos.
