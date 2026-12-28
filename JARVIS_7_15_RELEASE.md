# JARVIS 7.15 — Protein Bioinformatics Lab

## Status da validação
- 221 testes automatizados aprovados.
- `python -m compileall -q jarvis` aprovado.
- Teste de persistência confirma que a sequência original não é armazenada.
- API protegida por token existente do JARVIS.
- Interface integrada em `/workspace`.

## O que esta versão faz
Calcula descritores teóricos para uma única sequência de proteína: massa molecular aproximada, ponto isoelétrico teórico, aromaticidade, índice de instabilidade, GRAVY, composição de aminoácidos e propensões empíricas de estrutura secundária.

## Limitações
Não prevê estrutura tridimensional, função, interação, patogenicidade ou resultado clínico. Não faz desenho, otimização ou modificação de proteínas. Sequências são processadas localmente; o histórico armazena métricas e hash, não a sequência original.

## Atualização
Faça backup do banco SQLite e preserve `.env` e chaves locais da instalação existente. Este pacote de distribuição exclui bancos de dados, `.env`, chaves privadas e caches. Não substitua a pasta de dados runtime sem backup.

## Instalação de dependências
O Biopython já consta em `requirements.txt` (`biopython>=1.86,<1.90`). Em instalação existente, atualizar dependências com o procedimento habitual do projeto.
