# Avaliação arquitetural — Munder Difflin, Orchestrator.inc e AWS CAO

Data da avaliação: 21/12/2026. Acompanhar os repositórios upstream antes de cada
integração, pois suas APIs e capacidades mudam rapidamente.

## Decisão de arquitetura

Não incorporar os três produtos integralmente. JARVIS mantém seu FastAPI/SQLite
como control plane e adota contratos próprios inspirados nos três projetos.

| Repositório | Padrões aproveitados | O que não copiar diretamente |
|---|---|---|
| HarnessMD/munder-difflin | Hive local, perfis, memória Markdown, mailbox, blackboard, eventos, supervisor, limites de loop e orçamento | Electron/React/Pixi e o runtime específico do produto; não executar hooks externos sem isolamento |
| OrchestratorInc/agent-orchestrator | Daemon durável, ciclo de vida de sessões, worktrees, eventos/CDC, estados derivados, separação provider/backend | Substituir a base Python atual por Go/Electron ou copiar grande parte do app |
| awslabs/cli-agent-orchestrator | Perfis declarativos, provedores CLI heterogêneos, papéis e allowlists, workflows, MCP e memória | `--yolo`/bypass de permissões; permissões de prompt não são sandbox real |

## Regras para o JARVIS

- Um processo coordenador controla tarefas, mensagens e auditoria; agentes não editam
  diretamente o estado compartilhado.
- Um agente só escreve em seu próprio workspace; alterações entre agentes passam
  por mensagens e revisão.
- Mensagens precisam de ID, conversa, destinatário, ato, timestamp e limite de hops.
- Tarefas são duráveis e estados são validados no servidor.
- Perfis usam princípio do menor privilégio. Revisor é leitura; segurança é defensiva;
  robótica permanece em simulação até uma etapa específica de segurança e supervisão.
- Aprovação humana para execução, acesso externo, custo, escrita em projetos e ações
  irreversíveis. Aprovar um plano não equivale a aprovar seus efeitos futuros.
- Logs não devem guardar chaves, tokens, credenciais ou conteúdo sensível desnecessário.
- Nenhum comando de agente é considerado isolado só porque seu prompt diz “somente leitura”.

## Estado implementado na 3.2

- Catálogo inicial de seis perfis.
- SQLite: tarefas, mensagens e eventos.
- Recomendação determinística de perfil (heurística, não decisão inteligente).
- Proposta e aprovação humana registradas.
- Mensagens registradas como `not_dispatched`.
- Bloqueio explícito do estado `in_progress` enquanto execução real não existir.
- Interface Web/Android com quadro de tarefas e catálogo.

## Lacunas antes da execução real

- Runtime adapter/PTY controlado, sandbox de sistema operacional e isolamento de rede.
- Autenticação de cada agente, autorização de cada ferramenta e expiração de permissões.
- Idempotência e recuperação de falhas de processo.
- Limites de custo, concorrência, tempo, contexto e tentativas.
- Sanitização de mensagens e proteção contra prompt injection entre agentes.
- Revisão de diffs, execução de testes e rollback.
- Streaming de eventos e gestão de sessões persistentes.

## Fontes primárias

- https://github.com/HarnessMD/munder-difflin — README, HIVE.md, docs/ARCHITECTURE.md e SECURITY.md.
- https://github.com/OrchestratorInc/agent-orchestrator — README, docs/architecture.md,
  docs/STATUS.md e docs/backend-code-structure.md.
- https://github.com/awslabs/cli-agent-orchestrator — README, CODEBASE.md,
  docs/agent-profile.md, docs/tool-restrictions.md e docs/memory.md.
