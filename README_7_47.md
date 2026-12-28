# JARVIS 7.47 — monitoramento, checkpoints e recuperação

## Novidades
- Monitoramento de tarefas com heartbeat e detecção de estados potencialmente obsoletos.
- Checkpoints sequenciais em SQLite, com payload JSON e trilha de auditoria.
- Recuperação do último checkpoint sem retomada automática: tarefa volta para `blocked` e exige aprovação humana.
- Cache em processo para o encoder SentenceTransformers local, evitando recarregar pesos a cada consulta.
- Sem execução genérica de shell e sem download automático de modelos.

## Validação
- Suíte Python completa executada no ambiente disponível.
- O GLB starter foi submetido ao validador estrutural: não contém simultaneamente skin, animações e morph targets; portanto não é aceito como avatar final.
- Blender e Gradle não estão instalados neste ambiente; exportação/reimportação Blender e build APK permanecem pendentes.
