# JARVIS 6.7 — Catálogo de habilidades

O JARVIS 6.7 associa tarefas a capacidades especializadas sem transformar a lista de repositórios em código executável. O catálogo está em `jarvis/skills_ecosystem.py`.

## API
- `GET /api/v4/skills/catalog`: lista as 12 referências e suas políticas.
- `GET /api/v4/skills/catalog?domain=presentations`: filtra por domínio.
- `POST /api/v4/skills/plan` com `{ "task": "..." }`: recomenda habilidades relacionadas, sem executá-las.

Todas as rotas herdam a autenticação da API v4. A resposta informa `external_execution=false`, `automatic_installation=false` e `user_approval_required=true`.

## Matriz resumida
| Repositório | Uso no JARVIS | Estado |
|---|---|---|
| obscura | Referência para pesquisa pública; sem stealth/evasão | Discovery |
| echo-dot-assist | Arquitetura de voz com sessão explícita | Referência |
| youtube-automation-agent | Roteiros, storyboard, legendas e thumbnails em rascunho | Blueprint |
| OpenViking | Contexto e memória em serviço isolado; AGPL-3.0 | Referência arquitetural |
| agentmemory | Avaliação de recuperação e deduplicação | Referência |
| diagram-design | Diagramas técnicos e infográficos | Skill nativa planejada |
| awesome-harness-engineering | Testes, observabilidade e permissões | Curadoria |
| Anthropic-Cybersecurity-Skills | Apenas hardening e segurança defensiva | Subconjunto curado |
| browser-use | Pesquisa pública, leitura e allowlist | Política restrita |
| ACE-Step 1.5 | Música original, após avaliação de hardware | Não instalado |
| ppt-master | Apresentações editáveis e notas | Blueprint nativo |
| Nextcloud | Armazenamento privado com consentimento por transferência; AGPL-3.0 | Conector desativado |

## Licenciamento
As licenças foram lidas nos metadados públicos dos repositórios na data de avaliação. `NOASSERTION` não equivale a licença permissiva. OpenViking tem diretórios com licenças diferentes; o núcleo é AGPL-3.0 e alguns SDKs/componentes têm licenças próprias. O JARVIS não incorpora código de terceiros nesta versão. Faça nova revisão antes de redistribuir ou ligar um adaptador.
