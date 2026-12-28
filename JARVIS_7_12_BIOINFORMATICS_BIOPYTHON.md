# JARVIS 7.12 — Bioinformática com Biopython

## Objetivo
Adicionar uma área educacional de bioinformática ao projeto de pesquisa científica, integrada à biblioteca local e ao grafo de conhecimento.

## Capacidades
- Leitura de registros fornecidos pelo usuário em FASTA e GenBank com `Bio.SeqIO`.
- Estatísticas descritivas: identificador, descrição, comprimento, tipo aproximado de sequência, percentual GC para sequências nucleotídicas e contagem de símbolos ambíguos.
- Hash SHA-256 para identificação e rastreabilidade.
- Registro de metadados e ligação explícita ao grafo de conhecimento.
- Persistência local de metadados; a sequência original não é guardada pelo JARVIS.
- Limites de entrada: 1 MB, 50 registros por análise e 2 milhões de caracteres por registro.

## API autenticada
- `GET /api/v712/bioinformatics/status`
- `POST /api/v712/bioinformatics/analyze`
- `GET /api/v712/bioinformatics/records`

O corpo do POST inclui `sequence_text`, `file_format` (`fasta` ou `genbank`) e `save_to_library`.

## Instalação
A dependência `biopython>=1.86,<1.90` foi adicionada a `requirements.txt`. O pacote é opcional em runtime: se ausente, o endpoint de status informa indisponibilidade e a análise responde com HTTP 503.

## Limites científicos e de segurança
Esta etapa é restrita à leitura e descrição de sequências fornecidas pelo usuário e a exemplos educacionais. Não inclui desenho/otimização de sequências, síntese, engenharia genética, protocolos de laboratório, predição de patogenicidade, virulência, tropismo, evasão imune ou diagnóstico. Não busca nem baixa sequências automaticamente de bancos remotos. Resultados não são interpretação clínica ou funcional.

## Integração
As entradas salvas tornam-se nós do tipo `reference` no grafo 7.8, sem arestas automáticas. A sequência bruta não é persistida; ficam apenas estatísticas, metadados e hash.
