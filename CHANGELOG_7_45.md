# JARVIS 7.45 — execução supervisionada e sincronização

- Encoder de memória configurável por `JARVIS_EMBEDDING_MODEL_PATH`; usa SentenceTransformers apenas com modelo local já instalado e `local_files_only=True`.
- Fallback explícito hash-ngram 384, sem downloads/rede; dimensão e identificador de modelo gravados por chunk.
- Busca semântica filtra escopo privado e tarefa; resultados mantêm documento, URI, chunk e trecho de origem.
- Executor supervisionado por etapa: preparação de aprovação descartável, allowlist, resultado estruturado, falha registrada e retomada com nova aprovação.
- Ferramentas executáveis no executor genérico: inspeção UIA somente leitura, indexação de documento em pastas permitidas e relatório. UIA Invoke e handoff Android permanecem em fluxos especializados.
- Android WorkManager: sincronização periódica sob rede disponível, leitura de eventos do dispositivo pareado, notificações locais e ACK após processamento. Eventos recebidos são tratados como dados, nunca como comandos.
- API de sincronização usa token do dispositivo pareado e rejeita sessões revogadas.

## Limitações de validação
- Blender não está instalado neste ambiente: não foi possível executar Blender, exportar/reimportar GLB ou validar animações/skinning facial na prática.
- Gradle/Android SDK não estão disponíveis: o worker Kotlin foi integrado ao projeto, mas não houve build nem teste em aparelho.
- Sincronização Android desta versão entrega eventos/resultados/notificações; transporte de arquivos binários grandes via fluxo de eventos ainda requer uma etapa de transferência dedicada.
- SentenceTransformers não está instalado e nenhum modelo/peso foi baixado. Sem caminho local configurado, a busca usa fallback hash-ngram.
- Android agora mantém uma outbox cifrada no EncryptedSharedPreferences e envia eventos/resultados após reconexão; o servidor responde com fila de eventos pendentes e ACK. Arquivos grandes ainda precisam do canal dedicado de transferência; `file_available` é atualmente evento/metadado, não cópia binária integral.
