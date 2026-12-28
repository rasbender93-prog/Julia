# JARVIS 7.25

Inclui o Laboratório Virtual de Sistemas Embarcados para projetos de Arduino, ESP32 e Raspberry Pi, integrado ao pipeline de biomateriais.

## Capacidades
- Cadastro de projetos e documentação técnica.
- Registro de pseudocódigo, trechos de código, casos de teste, contratos de interface e revisões de risco.
- Simulação abstrata de máquinas de estados com eventos sintéticos.
- Relatórios com classificação da evidência e limitações.

## Limites
Este laboratório não compila nem grava firmware, não acessa placas/USB/serial/GPIO, não transmite por Wi-Fi/Bluetooth e não controla atuadores. A simulação não equivale a ensaio físico nem valida características elétricas ou temporização.

## APIs
- `GET /api/v725/embedded-lab/status`
- `GET /api/v725/embedded-lab/projects`
- `POST /api/v725/embedded-lab/projects`
- `POST /api/v725/embedded-lab/artifacts`
- `GET /api/v725/embedded-lab/report/{project_id}`
- `POST /api/v725/embedded-lab/simulate-logic`

A interface está integrada ao Painel Unificado em `jarvis/static/workspace.html`.
