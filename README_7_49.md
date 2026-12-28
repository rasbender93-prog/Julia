# JARVIS 7.49 — Build Android e Julia rigged

Esta versão fecha as lacunas de automação identificadas na 7.48.

## Android
A versão nativa está marcada como 7.49.0 (versionCode 749). O workflow `.github/workflows/jarvis-7.49-validation.yml` compila o APK debug, gera AAB não assinado, roda testes Kotlin e publica os arquivos no GitHub Actions.

## Julia
Execute em Blender 4.x:

```bash
blender --background --python tools/blender/build_julia_rig_v749.py -- \
  --input jarvis/static/assets/julia_starter_v736.glb \
  --output jarvis/static/assets/julia_functional_v749.glb
python tools/blender/validate_julia_glb_v749.py jarvis/static/assets/julia_functional_v749.glb
```

O validador exige skinning real (JOINTS_0/WEIGHTS_0), juntas semânticas, três clipes de animação e morph targets faciais. Um GLB que não passar não deve ser apresentado como avatar funcional.

## Limites e próximo passo
Veja `VALIDATION_7_49.md`. Neste ambiente não foi possível executar Blender nem Gradle/Android SDK. A próxima ação operacional é executar o workflow CI num repositório GitHub e instalar o APK debug num aparelho pareado para validar push/pull.
