# JARVIS 7.37 — Engenharia avançada e orquestração supervisionada

## Novidades

### FreeCAD avançado
- Macro de inspeção somente leitura para árvore de construção, relações pai/filho, propriedades simples, estado dos objetos e restrições dimensionais de Sketcher.
- Exportação STL dos objetos visíveis para revisão 3D independente. O FreeCAD precisa executar manualmente o macro; a exportação não altera o documento.
- Gerador de sketch retangular/circular com restrições geométricas e cotas dimensionais. Execução manual e sem salvamento automático.

### Julia / Blender
- Script gerador para Blender 4.x com armature, hierarquia de ossos, grupos de peso iniciais, shape keys faciais e conjunto nominal de visemas PT-BR.
- O script gera `.blend` editável e exportação `.glb` com skin e morph targets quando executado em Blender.
- Limitação explícita: Blender não está instalado no ambiente de construção desta versão; o script foi validado sintaticamente, mas o GLB não foi gerado nem validado. Pesos por proximidade são iniciais e precisam ser refinados por artista técnico; não é personagem de produção ainda.

### Orquestração de engenharia
- Cria tarefa operacional com referência a um projeto `.FCStd` e uma pasta Arduino.
- Pré-analisa fontes e cabeçalhos do firmware em modo somente leitura.
- Mantém etapas pendentes para inspeção CAD, registro de parâmetros, sketch, compilação revisada e relatório.
- Consolida checkpoints e referências em relatório Markdown.

## APIs
- `POST /api/v737/freecad/review`
- `POST /api/v737/freecad/constrained-sketch`
- `POST /api/v737/julia/prepare-rig`
- `POST /api/v737/engineering/workflow`
- `POST /api/v737/engineering/report`

## Segurança e limites
- Macros FreeCAD são arquivos de preparação; o usuário executa manualmente no FreeCAD.
- Não há execução de código arbitrário, salvamento CAD automático, instalação de bibliotecas, upload de firmware ou ativação de hardware.
- A prévia STL é geométrica, não substitui análise de tolerâncias, materiais, esforço ou validação de engenharia.
- A orquestração registra estados e evidências; não certifica que operações físicas foram executadas corretamente.
