# Relatório de validação — JARVIS 7.47

Data: 2026-12-27

## Python
- `pytest -q`: 383 passed, 2 warnings.
- Os avisos existentes são emitidos por fixtures de demonstração do módulo de bioinformática.
- Testes novos: checkpoints, recuperação sem execução automática, monitoramento, heartbeat, cache de encoder local e rejeição do GLB starter como avatar final.

## Avatar GLB
O arquivo `jarvis/static/assets/julia_starter_v736.glb` contém 15 meshes e 16 nodes, mas não contém skin, animações ou morph targets. O validador estrutural corretamente o rejeita como avatar final. O script Blender de rigging está incluído, mas não foi executado porque Blender não está instalado neste ambiente. O rig gerado é documentado como starter heurístico, não como rig facial de produção.

## Android
Metadados do app atualizados para 7.47.0 / versionCode 747. Não foi possível compilar APK ou executar testes instrumentados: Gradle e Android SDK não estão instalados neste ambiente. O build requer JDK 17, Android SDK 35 e Gradle 8.9+.

## Encoder neural
A suíte valida o fallback hash-ngram e agora testa que um SentenceTransformer local configurado é carregado uma única vez por processo. Não há pesos neurais locais incluídos no pacote; sem `JARVIS_EMBEDDING_MODEL_PATH` configurado, o fallback local é usado. Nenhum download automático é realizado.

## Sincronização Android
A suíte Python existente cobre os contratos do servidor e a sincronização incremental. A sincronização bidirecional em aparelho físico continua pendente, pois depende de endpoint HTTPS pareado, build Android e dispositivo de teste.
