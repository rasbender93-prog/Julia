# JARVIS 7.26

Evolução aditiva da versão 7.25. Inclui laboratório virtual de telemetria sintética e gêmeo digital conceitual.

## Novidades
- Geração determinística de série matemática com linha de base e amplitude.
- Média móvel configurável, estatísticas descritivas e sinalização de excursões em limites de demonstração.
- Máquina de estados abstrata para descrever o fluxo lógico de um sistema.
- Interface integrada ao Painel Unificado.

## APIs
- `GET /api/v726/virtual-twin/status`
- `POST /api/v726/virtual-twin/simulate-telemetry`
- `POST /api/v726/virtual-twin/simulate-state`

## Limitações
Todos os dados são sintéticos. A simulação não modela ruído físico, calibração, dinâmica térmica, elétrica, química ou biológica. Não há acesso a GPIO, USB, serial, Wi-Fi, Bluetooth, sensores, atuadores ou execução/gravação de firmware. Limites são demonstrativos, não critérios laboratoriais, clínicos ou de segurança.
