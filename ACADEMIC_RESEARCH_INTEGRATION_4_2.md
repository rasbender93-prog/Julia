# JARVIS 4.2 — Integração Academic Research Skills

## Fonte considerada
- Repositório: https://github.com/Imbad0202/academic-research-skills
- Versão observada na análise: v3.24.6 (README e manifesto consultados em 22/12/2026).
- Licença declarada: Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0).

## Decisão de arquitetura
O JARVIS continua sendo a identidade, interface e ponto único de controle. O ARS é tratado como uma capacidade acadêmica externa e substituível, não como uma segunda interface nem como código incorporado à distribuição.

A integração adiciona:
1. `jarvis/academic_research/ars_connector.py`: descoberta somente leitura de uma instalação local do ARS e leitura de metadados de `SKILL.md`. Não executa scripts, hooks ou agentes externos.
2. `jarvis/academic_research/pipeline.py`: controle nativo de projetos, etapas, checkpoints e trilha de auditoria em SQLite.
3. Rotas autenticadas `/api/v4/academic/*`.
4. Variável `JARVIS_ARS_PATH` para apontar a instalação externa.

## Capacidades reconhecidas no ARS
- `deep-research`: pesquisa e síntese de literatura.
- `academic-paper`: planejamento, redação, revisão e formatação.
- `academic-paper-reviewer`: revisão crítica multidimensional.
- `academic-pipeline`: orquestração de pesquisa à publicação.
- `sr-screener`: triagem de registros e apoio à revisão sistemática.

O fluxo upstream descreve dez etapas, checkpoints de confirmação humana, integridade pré-revisão e integridade final. O JARVIS registra um fluxo operacional compatível em alto nível, mas ainda não executa os agentes upstream nem reproduz seus controles internos.

## Limites desta entrega
- O conector detecta presença e versão; não instala o ARS automaticamente.
- Não executa Claude Code, hooks, subagentes ou comandos `/ars-*`.
- Não afirma que uma referência é verdadeira apenas porque foi encontrada. A verificação de DOI, metadados, texto integral e suporte da afirmação permanece tarefa separada.
- Os gates de integridade do JARVIS exigem um resultado `pass` informado explicitamente. Isso é um controle de fluxo, não uma verificação científica automática.
- As operações de pesquisa e redação continuam dependentes dos provedores/modelos configurados no JARVIS e de conectores futuros.
- Não copiar conteúdo, prompts ou scripts do ARS para esta distribuição. A licença CC BY-NC 4.0 restringe usos comerciais; qualquer incorporação ou redistribuição futura exige revisão jurídica e cumprimento das condições de atribuição.

## Rotas
- `GET /api/v4/academic/ars`
- `GET /api/v4/academic/projects`
- `POST /api/v4/academic/projects`
- `GET /api/v4/academic/projects/{project_id}`
- `POST /api/v4/academic/projects/{project_id}/checkpoint`

Todas herdam a autenticação Bearer do router `/api/v4`.

## Configuração
Defina `JARVIS_ARS_PATH` no `.env` para o diretório raiz de uma instalação local do ARS. Se não estiver definido, o JARVIS informa que as skills externas não foram detectadas e mantém seu pipeline nativo disponível.

## Próxima etapa
Implementar conectores verificáveis para fontes bibliográficas e gestores de referências (por exemplo, Crossref, OpenAlex e Zotero), um formato de corpus com proveniência e deduplicação, e depois o despacho controlado para motores de pesquisa/redação. Cada integração deverá registrar fonte, data, método de recuperação, identificador persistente e estado de verificação.
