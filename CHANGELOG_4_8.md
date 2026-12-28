# JARVIS 4.8 — Laboratório 3D paramétrico

- Adicionado núcleo nativo `jarvis/engineering_lab.py` para criação de manifestos de cenas 3D.
- Primitivas suportadas: caixa, esfera, cilindro, cone e toro.
- Validação de IDs únicos, dimensões positivas, limites de coordenadas, unidades e cores.
- Novas rotas autenticadas: `GET /api/v4/engineering/3d/capabilities` e `POST /api/v4/engineering/3d/scenes`.
- Saída `jarvis.scene.v1`, preparada para um renderer Three.js futuro.
- Blender, img2threejs e TripoSplat permanecem adaptadores opcionais; esta versão não declara renderização ou exportação GLB/FBX integrada.
- Mantidas as rotas e os módulos anteriores; FastAPI continua usando `lifespan`.
