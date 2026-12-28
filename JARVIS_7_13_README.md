# JARVIS 7.13 — Alinhamento e busca em bases biológicas

Esta versão amplia o laboratório Biopython 7.12 com alinhamento pareado e descoberta de registros públicos.

## Atualização
1. Faça backup da pasta de dados, do banco SQLite e das configurações locais.
2. Preserve especialmente `data/device_transport.key` da instalação existente: ela pode ser necessária para ler dados sincronizados anteriormente.
3. Extraia o pacote e aplique os arquivos do projeto sem substituir seu banco local, `.env` ou chaves privadas.
4. Instale/atualize as dependências no ambiente Python existente (`pip install -r requirements.txt`).
5. Reinicie o servidor e abra `/workspace`.

O pacote de distribuição exclui bancos de dados, `.env`, arquivos `.key` e `.pem`. Isso é intencional: não compartilhe segredos ou material de criptografia em arquivos de atualização.

## Novidades
- Alinhamento pareado global/local com Biopython, executado localmente.
- Busca de metadados públicos em UniProt e ENA por endpoints fixos.
- Catálogo de bases EMBL-EBI e recursos educacionais EMBL-EBI, USP e UFPR.
- Histórico de métricas e hashes de alinhamento; sequências originais não são persistidas.

## Limitações
- As buscas externas requerem conexão à internet e podem estar sujeitas a indisponibilidade, limites e termos de uso dos provedores.
- A validação automatizada usa respostas simuladas para os serviços remotos; chamadas ao vivo não foram verificadas neste ambiente.
- Similaridade de sequências não demonstra homologia, função, patogenicidade ou relevância clínica.
- Não são transmitidas sequências inseridas no formulário de alinhamento aos serviços externos.
- O sistema não realiza análise clínica nem engenharia de organismos.
