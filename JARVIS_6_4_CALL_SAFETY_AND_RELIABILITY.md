# JARVIS 6.4 — análise preventiva de ligações e correções

## Análise no Android
- Adicionada triagem educativa local baseada exclusivamente em texto digitado voluntariamente pelo usuário.
- Não acessa histórico de chamadas, contatos, microfone, gravações, SMS ou identificadores telefônicos.
- Não bloqueia, atende, grava, encaminha ou intercepta ligações.
- Sinais heurísticos não identificam o chamador nem confirmam fraude.
- Recomenda não compartilhar senhas/códigos/dados bancários e confirmar solicitações por canal oficial independente.
- Nenhum conteúdo é enviado ao servidor ou armazenado pelo recurso.

## Análise do repositório salishforge/callscreen
O CallScreen é um projeto MIT em estágio alpha, voltado a interceptação de chamadas de linhas fixas/VoIP por Twilio e backend FastAPI, com triagem, encaminhamento, STT/TTS, gravações e integrações externas. O projeto não é uma biblioteca Android de CallScreeningService e não fornece integração direta para analisar chamadas celulares recebidas no Android. O README informa que o fluxo de chamadas ao vivo ainda não foi validado; o dashboard é scaffold e as migrações Alembic ainda não foram geradas.

Por isso, JARVIS não incorpora o servidor de telefonia, Twilio, gravação, encaminhamento, STT/TTS ou coleta de números. A arquitetura mantém somente uma função local de orientação antifraude, sem permissões sensíveis. Qualquer futura integração com telefonia exigirá revisão de privacidade, compatibilidade Android, consentimento explícito e validação legal/técnica separada.

## Correção de segurança
Removida a chave de transporte de desenvolvimento que estava dentro do pacote. `data/device_transport.key` agora está ignorada pelo Git e deve ser gerada no primeiro uso pelo servidor. Não reutilize chaves distribuídas em arquivos ZIP. A chave runtime deve ser incluída em backup protegido, separada do banco.

## Build
- Versão backend: 6.4.0.
- Android versionCode: 640; versionName: 6.4.0.
- Workflow de release atualizado para tags v6.4.*.
- APK/EXE não são declarados prontos sem execução real dos respectivos toolchains.

## Evolução na versão 6.5
A lógica foi extraída para `CallSafetyAnalyzer`, independente da Activity, permitindo testes unitários Android. Os testes cobrem texto vazio e excessivo, normalização de acentos e caixa, detecção de sinais múltiplos, ausência de sinais conhecidos sem afirmar legitimidade e declaração de privacidade. A análise continua manual e local.
