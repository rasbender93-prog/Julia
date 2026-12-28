# JARVIS 7.35 — Julia CAD, Arduino & 3D Avatar

## Novidades

- FreeCAD: lista `.FCStd` no workspace, abre projetos em Windows após confirmação, gera macro somente de leitura para consultar documentos ativos e macros restritos para caixa/cilindro paramétricos. Macros são arquivos revisáveis e não são executados automaticamente.
- Arduino IDE: localiza sketches `.ino`, gera plano de organização sem mover arquivos e compila com `arduino-cli` após confirmação. Não faz upload, flash nem gravação em placa.
- Julia 3D: personagem anime procedural via Three.js, com olhos que acompanham o ponteiro, piscada, expressões simples, gesto de aceno e boca sincronizada com eventos da síntese de fala do navegador.

## Configuração

No `.env`:
```ini
JARVIS_PROJECTS_DIR=./projects
JARVIS_FREECAD_EXE=C:\Program Files\FreeCAD 1.0\bin\FreeCAD.exe
```
Instale `arduino-cli` e adicione ao PATH do agente Windows. A placa deve ter o FQBN já instalado no `arduino-cli`; esta versão não instala cores nem pacotes automaticamente.

O agente deve ser executado localmente no Windows para abrir FreeCAD. A interface 3D usa Three.js pela CDN jsDelivr e requer internet; se indisponível, o avatar vetorial anterior permanece.

## Limites de segurança

- Todos os caminhos de projeto ficam dentro de `JARVIS_PROJECTS_DIR`.
- CAD: apenas operações pré-definidas `create_box` e `create_cylinder`, dimensões limitadas, novo documento e saída separada. Nenhum código Python arbitrário é aceito.
- Arduino: somente compilação, nunca upload/flash. O comando é passado como lista de argumentos, sem shell.
- A organização do projeto é apenas um plano; nenhum arquivo é movido.
- Integrações reais com FreeCAD e Arduino devem ser testadas no Windows com os programas instalados.
