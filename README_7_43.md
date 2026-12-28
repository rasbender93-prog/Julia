# JARVIS 7.43 — Julia Workflow Operator

Atualização incremental sobre 7.42.

## Instalação
1. Extraia o ZIP em uma pasta nova; faça backup da instalação anterior e do banco de dados.
2. No Windows, instale dependências com `python -m pip install -r requirements.txt`.
3. Reinicie o servidor JARVIS. As tabelas 7.43 são criadas na inicialização.
4. Para indexar PDF, instale `pypdf` (incluído em requirements). OCR de imagens é opcional e requer Tesseract + pytesseract.
5. Android: abra `android-native` no Android Studio, sincronize Gradle e compile em aparelho de teste. Autorize notificações quando solicitado.

## Fluxo UIA
- Crie um workflow 7.42.
- Planeje ferramentas em `POST /api/v743/orchestrator/workflows/{workflow_id}/plan`.
- Inspecione janelas e controles pela API 7.42.
- Prepare ação vinculada em `POST /api/v743/desktop/workflow-invoke/prepare` com `workflow_id`, `step_id`, `title`, `process_id`, `automation_id`, `control_type`.
- Mostre o alvo e peça confirmação. Confirme em `/api/v743/desktop/workflow-invoke/{ticket_id}/confirm` com `confirmed:true`.
- A etapa exata é atualizada pelo vínculo persistente do ticket.

## Memória
- `POST /api/v743/memory/upload`: upload base64 de documento e indexação.
- `POST /api/v743/memory/index`: indexa arquivo já armazenado em diretório autorizado.
- `GET /api/v743/memory/search?q=...`: busca lexical local.
- Escopo `private` não aparece em consultas não proprietárias. Use `paired_devices` ou `workspace` somente com consentimento.

## Android
- O seletor nativo devolve nome, MIME, tamanho e conteúdo base64 ao cliente autorizado.
- O cliente encaminha o resultado ao endpoint `/api/v743/android/files/import`.
- Notificações locais usam `showLocalNotification` no bridge, após autorização do Android. Não é push em background.

## Orquestração
- `POST /api/v743/orchestrator/recover` marca execuções `running` encontradas após reinício como `paused`.
- `POST /api/v743/orchestrator/runs/{run_id}/resume` retoma o estado do run, não dispara operações externas.
- Falhas são registradas no estado do run; ações individuais continuam requerendo aprovação.

## Julia 3D
Executar o gerador Blender:
`blender --background --python tools/blender/build_julia_rig_v743.py -- --input jarvis/static/assets/julia_starter_v736.glb --output julia_rigged_v743.glb`

Validar no Blender:
`blender --background --python tools/blender/validate_julia_rig_v743.py -- --input julia_rigged_v743.glb`

O rig e shape keys são iniciais, com pesos heurísticos. O script de validação deve ser executado em ambiente Blender antes de considerar o GLB pronto.
