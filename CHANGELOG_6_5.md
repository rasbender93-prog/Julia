# JARVIS 6.5.0

## Qualidade e distribuição
- Extraída a análise preventiva de chamadas para `CallSafetyAnalyzer`, classe Kotlin independente da Activity.
- Adicionados testes unitários Android para entradas inválidas, normalização de acentos/caixa, múltiplos sinais, mensagens de cautela e privacidade local.
- Pipeline GitHub Actions passa a executar a suíte Python, testes unitários Android, build APK debug, AAB release não assinado e instalador Windows.
- Pipeline verifica explicitamente a existência dos artefatos antes do upload.
- Script Windows falha de forma explícita se o Inno Setup não estiver disponível, evitando uma release sem instalador.
- Corrigida a versão do instalador Inno Setup para 6.5.0.
- Versão Android: `versionCode 650`, `versionName 6.5.0`.
- Versão backend: `6.5.0`.

## Privacidade e limites preservados
- Análise antifraude continua manual, local e baseada em texto digitado voluntariamente.
- Nenhum acesso a chamadas, microfone, gravações, contatos ou SMS foi adicionado.
- A classificação é heurística e educativa; ausência de sinais não significa que uma ligação seja legítima.

## Validação local
A validação completa do Android e do instalador Windows depende dos runners GitHub Actions, pois o ambiente local não contém Android SDK/Gradle nem Windows/Inno Setup. Nenhum APK, AAB ou EXE é declarado compilado até a execução bem-sucedida do pipeline.
