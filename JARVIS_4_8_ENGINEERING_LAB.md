# JARVIS 4.8 — Engineering Lab

A versão 4.8 acrescenta um núcleo paramétrico de cenas 3D, mantendo a arquitetura de orquestração única do JARVIS.

## Rotas
- `GET /api/v4/engineering/3d/capabilities`
- `POST /api/v4/engineering/3d/scenes`

As rotas usam a autenticação já aplicada ao router `/api/v4`.

## Exemplo de corpo JSON
```json
{
  "title": "Conjunto didático",
  "units": "mm",
  "objects": [
    {"id": "base", "name": "Base", "geometry": "box", "dimensions": [120, 80, 8], "position": [0, 0, 0], "color": "#607d8b"},
    {"id": "eixo", "name": "Eixo", "geometry": "cylinder", "dimensions": [12, 12, 55], "position": [0, 0, 31], "color": "#c0c0c0"}
  ]
}
```

## Limites desta etapa
O resultado é um manifesto JSON validado e pronto para consumo por um renderer. Ainda não produz malha renderizada, GLB, FBX ou arquivo Blender. Não é uma ferramenta de cálculo estrutural, toleranciamento ou certificação de projeto.
