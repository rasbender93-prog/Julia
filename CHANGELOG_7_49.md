# JARVIS 7.49 — Android build pipeline e avatar Julia

## Android
- Atualizados `versionCode=749` e `versionName=7.49.0` no app nativo.
- Criado workflow CI específico para JDK 17, Android SDK 35 e Gradle 8.9.
- O pipeline executa testes Kotlin, `assembleDebug` e `bundleRelease`, verifica os artefatos e os publica como artefatos de CI.
- O AAB gerado no CI é não assinado para publicação; a assinatura de distribuição permanece em ambiente protegido.

## Avatar Julia
- Criado gerador Blender 4.x que converte a geometria importada do eixo Y-up para Z-up antes de montar o rig.
- Rig semântico de 18 juntas, pesos normalizados, morph targets de piscada, sorriso e visemas.
- Clipes nomeados para respiração/idle, aceno e sorriso.
- Validador GLB estrito verifica skin, joints, atributos JOINTS_0/WEIGHTS_0, canais de animação e morph targets faciais.
- Workflow CI constrói e valida o GLB com Blender e publica o arquivo resultante.

## Limites desta entrega
- Este ambiente não contém Blender, Gradle, Android SDK nem `adb`; portanto, nenhum APK foi compilado aqui e o script Blender não foi executado aqui.
- O pipeline CI foi criado para produzir os artefatos em um runner com as dependências corretas. A validação estrutural e visual final depende da execução desse workflow e de teste em aparelho real.
- O rig é semântico/heurístico para o modelo modular atual. Antes de produção, conferir deformações em ombros, cotovelos, quadris, joelhos e sincronização labial em um visualizador glTF/Blender.
