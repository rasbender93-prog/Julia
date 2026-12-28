# JARVIS 7.22

Versão incremental baseada no pacote JARVIS 7.21, preservando os módulos anteriores.

## Visualizador molecular 3D

Acesse o painel de pesquisa e localize **JARVIS 7.22 · Visualizador Molecular 3D**.

- Para estrutura pública, informe um identificador PDB de quatro caracteres (exemplo inicial: `1CRN`) e selecione **Carregar estrutura pública**.
- Para arquivo local, escolha PDB, ENT, CIF ou mmCIF. O arquivo é lido localmente no navegador; limite de 25 MB.
- Altere a representação e a coloração nos seletores. Arraste a estrutura para girar e use a roda do mouse para aproximar/afastar.

O carregamento de estruturas públicas e da biblioteca 3Dmol.js requer internet. O visualizador não realiza análise de eficácia, docking, desenho molecular ou otimização de compostos.

## Testes

Execute `python -m pytest -q` na raiz do projeto.
