# JARVIS 7.18 — Integração de descoberta multiômica pública

## Objetivo
Organizar buscas rastreáveis em fontes públicas de genomas, transcriptomas, proteomas e literatura relevante para os biopolímeros e materiais biohíbridos estudados na 7.17.

## Fontes catalogadas
- NCBI GEO: metadados de estudos de expressão e genômica funcional.
- ENA: arquivos públicos de sequências e metadados de estudos/amostras.
- UniProtKB e EMBL-EBI Proteins API: anotações proteicas, taxonomia e proteomas.
- BioStudies: metadados de estudos e ligações a datasets.
- Europe PMC e PubMed: literatura e metadados bibliográficos.

## O que esta versão faz
- Gera links de consulta pública, com codificação de termos e filtro por domínio.
- Registra localmente accession, organismo, tipo ômico, tópico, DOI, nível de evidência, URL e notas.
- Preserva a distinção entre metadado de base, revisão, estudo observacional e publicação experimental.
- Não baixa sequências, não executa análises remotas e não cria inferências biológicas automáticas.

## Critérios de interpretação
1. Um accession identifica um registro; não valida a qualidade do desenho experimental.
2. Metadados de GEO não substituem tabelas de expressão nem reanálise.
3. Anotação computacional de proteína deve ser distinguida de evidência experimental curada.
4. Expressão diferencial não demonstra por si só função causal.
5. Genômica/ômica não determina diretamente estrutura cristalina, diâmetro ou quiralidade de grafeno/CNT.
6. Materiais de carbono derivados de biomassa são uma linha distinta da biossíntese de biopolímeros.

## Limites
Sem protocolos de laboratório, engenharia de organismos, edição gênica, desenho de construções, síntese/funcionalização de nanomateriais ou experimentos de exposição celular. O escopo é documental e computacional com dados públicos.

## Segurança de pacote
O arquivo legado `data/device_transport.key` encontrado no pacote de entrada não é incluído nesta distribuição 7.18. Ele pode ser necessário para recuperar dados antigos cifrados: mantenha uma cópia de segurança privada e protegida antes de qualquer migração/rotação. Não o publique nem o envie junto do ZIP.
