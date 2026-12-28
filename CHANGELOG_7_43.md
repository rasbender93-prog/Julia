# JARVIS 7.43 — Julia Workflow Operator

## Entregue
- UI Automation UIA ligada a etapas de workflows: preparação cria ticket e associa ticket à etapa; confirmação executa apenas `InvokePattern` para Button/MenuItem/Hyperlink/TabItem, revalida janela/PID/AutomationId e conclui a etapa vinculada.
- Memória semântica local com referências e hashes; extração de TXT/MD/CSV/JSON, PDF via pypdf opcional, DOCX/XLSX/PPTX por XML e imagens com OCR opcional (pytesseract + Tesseract). Pesquisa por sobreposição lexical, não embeddings.
- Upload web e Android para indexação, com limite de 8 MB, tipos permitidos, escopo de permissão e pastas internas autorizadas.
- Orquestrador com plano de ferramentas allowlisted por etapa, estado persistente, recuperação de runs interrompidas e retomada explícita. O plano não executa automaticamente ações externas.
- Android nativo: seletor ACTION_OPEN_DOCUMENT com callback do resultado, MIME allowlist e limite de 8 MB; notificação local com canal e autorização Android 13+. O cliente precisa estar ativo e pareado.
- Gerador Blender atualizado: considera eixo Y-up do GLB modular, pesos semânticos por peça e shape keys geométricas iniciais para olhos e boca. Script de validação separado.

## Limitações e validação
- Blender não está instalado neste ambiente: nenhum GLB rigged novo foi exportado ou validado aqui. Pesos e shape keys são starter assets e exigem inspeção artística.
- Android Gradle/SDK não disponível para build físico; código Kotlin foi revisado, mas APK não foi compilado neste ambiente.
- Windows UIA não pode ser executada em Linux; testes unitários cobrem tickets, vínculo e políticas, não automação real do desktop.
- OCR requer Tesseract e pytesseract instalados. PDF requer pypdf. Busca semântica atual é lexical local, não vetorial.
- Ações externas continuam supervisionadas; não há shell arbitrário, captura oculta, automação geral de teclado/mouse ou flash de firmware.
