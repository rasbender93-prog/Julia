# JARVIS 7.39 — Julia Cross-Device Assistant

- Conversas Julia persistentes em SQLite, retomáveis entre clientes Windows/Android autenticados no mesmo servidor.
- Histórico com identificação do dispositivo de origem e ordenação temporal.
- Resumo contextual separado, salvo somente após confirmação explícita.
- Encerramento de sessão e bloqueio de novas mensagens em sessões fechadas.
- UI no workspace com criação/seleção de sessão, chat OpenJarvis, atualização de histórico, resumo compartilhado e controles de voz do navegador.
- Voz: leitura via SpeechSynthesis e ditado via Web Speech API apenas após clique do usuário; sem microfone permanente, upload ou gravação no servidor.
- Rotas `/api/v739/julia/*` protegidas por autenticação.
- Continuidade de sessão é compartilhamento de contexto textual; não implica controle nativo irrestrito de aplicativos Android.
