# JARVIS 7.28 — Laboratório Virtual de Controle e Supervisão

Esta versão acrescenta uma camada documental e de simulação lógica ao laboratório de instrumentação.

## Funções
- Modelar estados abstratos e transições permitidas.
- Simular sequências de eventos em memória.
- Registrar eventos sintéticos ou informados pelo usuário, sempre exigindo revisão humana.
- Consultar checklist de requisitos, riscos, validação e controle de alterações.

## API
- `GET /api/v728/control-supervision/status`
- `POST /api/v728/control-supervision/simulate`
- `POST /api/v728/control-supervision/events`
- `GET /api/v728/control-supervision/requirements`

## Limites
O módulo não acessa hardware, GPIO, USB, serial ou dispositivos em rede. Não aciona atuadores, não executa processos físicos e não constitui sistema de segurança industrial. Simulações são lógicas e não validam um processo real.
