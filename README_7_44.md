# JARVIS 7.44 — Julia Adaptive Workspace

## Windows
Execute `Instalar-JARVIS-7.44.bat` (Python 3.11+). Cria `.venv`, instala dependências e executa diagnóstico. Não altera firewall/rede.

## Android
Servidor: `GET /api/v744/android/events?device_id=...` entrega eventos pendentes; `POST /api/v744/android/events/ack` confirma somente depois de persistir/aplicar; `POST /api/v744/android/events` enfileira. A fila é durável e idempotente no servidor. O app Android ainda precisa consumir estes endpoints no worker de reconexão; teste físico pendente.

## Memória
`GET /api/v744/memory/semantic-search?q=...`. Embedding local hash-ngram de 384 dimensões, busca por cosseno. Não é modelo neural treinado nem substitui embeddings semânticos profundos.

## Julia 3D
Com Blender 4.x: `blender --background --python tools/blender/build_julia_rig_v744.py -- --input jarvis/static/assets/julia_starter_v736.glb --output jarvis/static/assets/julia_rigged_v744.glb`.
Depois rode `python tools/blender/validate_julia_glb_v744.py jarvis/static/assets/julia_rigged_v744.glb` e o validador de reimportação `tools/blender/validate_julia_rig_v743.py`. O rig é heurístico e precisa de revisão visual/artística.
