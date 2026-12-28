# JARVIS 7.22 — Visualizador Molecular 3D

- Integração do visualizador 3Dmol.js ao painel de pesquisa.
- Carregamento de estruturas públicas por identificador PDB via RCSB PDB.
- Abertura local no navegador de arquivos PDB, ENT, CIF e mmCIF (limite de 25 MB).
- Modos de visualização: cartoon, bastões, esferas, linhas e traços.
- Opções de coloração por espectro/cadeia, estrutura secundária e elemento.
- Controles de centralização, zoom e limpeza.
- Arquivos locais são lidos no navegador e não enviados ao servidor.
- O visualizador é descritivo: não faz docking, desenho, otimização ou previsão farmacológica.
- Biblioteca 3Dmol.js carregada por CDN; requer conexão para obter a biblioteca e estruturas públicas.

## Verificação

- 262 testes aprovados.
- `compileall` concluído.
- JavaScript validado com `node --check` quando Node.js está disponível.
- Dois avisos legados do Biopython permanecem nos testes anteriores.
