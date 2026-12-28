# JARVIS 7.45

## Encoder neural local opcional
1. Instale `sentence-transformers` no ambiente Python.
2. Disponibilize previamente um modelo SentenceTransformers no disco local.
3. Configure `JARVIS_EMBEDDING_MODEL_PATH` com o diretório do modelo e, opcionalmente, `JARVIS_EMBEDDING_MODEL_ID`.
4. Reinicie o JARVIS. Não há download automático. Sem modelo local, o sistema usa hash-ngram 384.

## Android
O app agenda um worker periódico (mínimo Android de 15 min) e uma execução imediata quando abre/pareia. Requer rede. O servidor autentica o token de sessão do dispositivo pareado e associa eventos ao device_id autenticado. Eventos são entregues ao menos uma vez até ACK.

## Orquestração
Prepare uma etapa para receber approval_id; execute enviando `approved=true` e o approval_id. A aprovação é descartável. Falhas podem ser retomadas, mas a retomada gera nova aprovação. Não existe execução de shell arbitrário.

## Julia 3D
Use Blender 4.x com `tools/blender/build_julia_rig_v744.py` e depois os validadores GLB e rig. O pacote não contém GLB animado certificado: é necessário executar o pipeline com Blender e conferir visualmente deformações e expressões.

## Sincronização Android
Resultados e eventos podem ser adicionados à outbox cifrada via `SyncWorker.enqueueOutbound(context, "workflow_result", JSONObject(...))`. O worker tenta enviar a outbox após reconexão e só remove itens aceitos pelo servidor; depois baixa eventos pendentes, mostra notificações e confirma ACK. O protocolo de eventos não substitui ainda a transferência de arquivos binários grandes.
