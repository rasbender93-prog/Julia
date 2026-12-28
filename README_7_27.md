# JARVIS 7.27

Extensão incremental da 7.26: laboratório virtual de instrumentação e aquisição de dados.

## Escopo

Catálogo educacional de famílias de sensores, contratos de canais e validação descritiva de séries numéricas. Arduino, ESP32 e Raspberry Pi aparecem como plataformas-alvo documentais.

## API

- `GET /api/v727/instrumentation/status`
- `POST /api/v727/instrumentation/channel-contract`
- `POST /api/v727/instrumentation/validate-series`

As rotas usam a autenticação já existente no JARVIS.

## Limitações

Não acessa hardware, GPIO, USB, portas seriais, Wi-Fi/Bluetooth ou atuadores. Não gera pinouts ou esquemas elétricos, não calibra sensores e não valida adequação de um sensor a um processo real. Todos os exemplos são documentais ou sintéticos.
