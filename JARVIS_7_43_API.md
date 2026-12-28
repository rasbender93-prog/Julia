# API 7.43
Todas as rotas requerem Bearer token.

| Método | Rota | Função |
|---|---|---|
| GET | `/api/v743/julia/capabilities` | Capacidades e limitações |
| POST | `/api/v743/desktop/workflow-invoke/prepare` | Prepara UIA vinculada a etapa |
| POST | `/api/v743/desktop/workflow-invoke/{ticket_id}/confirm` | Confirma ou rejeita ticket UIA |
| POST | `/api/v743/memory/upload` | Upload e indexação local |
| POST | `/api/v743/memory/index` | Indexa caminho autorizado do servidor |
| POST | `/api/v743/android/files/import` | Recebe arquivo selecionado no Android |
| GET | `/api/v743/memory/search?q=...` | Busca lexical |
| POST | `/api/v743/orchestrator/workflows/{workflow_id}/plan` | Cria plano allowlisted |
| GET | `/api/v743/orchestrator/runs/{run_id}` | Consulta execução |
| POST | `/api/v743/orchestrator/recover` | Pausa runs interrompidos |
| POST | `/api/v743/orchestrator/runs/{run_id}/resume` | Retoma estado do run |
| PATCH | `/api/v743/orchestrator/runs/{run_id}` | Atualiza estado/erro |
| POST | `/api/v743/android/results` | Registra resultado de dispositivo |
