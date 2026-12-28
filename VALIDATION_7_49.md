# Validação JARVIS 7.49

## Verificações locais
- [x] Suíte Python: 394 testes passaram, 2 avisos preexistentes do Biopython.
- [x] Projeto Android nativo identificado em `android-native/`.
- [x] Metadados Android atualizados para 7.49.0 / 749.
- [x] Workflow CI para testes Kotlin, APK debug e AAB release criado.
- [x] Workflow CI para construir o avatar com Blender e validar o GLB criado.
- [x] Validador estrito rejeita o GLB starter sem skin/animações/morph targets.
- [x] Sintaxe Python dos novos scripts verificável localmente.
- [ ] `gradle testDebugUnitTest` executado em ambiente Android.
- [ ] APK debug gerado e inspecionado.
- [ ] Instalação e teste funcional em aparelho Android.
- [ ] `blender --background` executado para exportar o GLB.
- [ ] Reimportação do GLB no Blender e inspeção de deformações/expressões.

## Ambiente desta execução
- Java: OpenJDK 21 disponível (CI fixa JDK 17).
- Gradle: não instalado.
- Android SDK / adb: não encontrados.
- Blender / bpy: não encontrados.
- `pytest`: disponível.

**Conclusão:** a automação de build e validação está preparada, mas APK e GLB funcional ainda não podem ser certificados sem executar os jobs com as ferramentas necessárias. Não distribuir o GLB starter como avatar funcional.
