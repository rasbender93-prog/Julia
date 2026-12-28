# JARVIS 7.9 — Computational Intelligence Lab

## Novidades
- Geração determinística de sinais artificiais: senoide, onda quadrada e mistura didática semelhante a EEG.
- Processamento digital: média móvel, média, RMS, cruzamentos por zero e DFT de potência limitada.
- Persistência local de experimentos em SQLite.
- API autenticada e painel `/workspace`.
- Resultados reproduzíveis por seed e parâmetros registrados.

## Limites
Este módulo é um ambiente matemático de demonstração. Não adquire sinais de pessoas, não conecta sensores, não controla hardware, não estimula nervos/cérebro e não oferece diagnóstico. Os sinais rotulados como EEG são sintéticos e não devem ser tratados como dados fisiológicos reais.

## API
- `GET /api/v79/signal-lab/experiments`
- `POST /api/v79/signal-lab/experiments`
- `GET /api/v79/signal-lab/experiments/{id}`

## Parâmetros
`kind`: `synthetic_eeg`, `sine` ou `square`; amostragem 16–512 Hz; duração 1–8 s; janela de média móvel 1–64.
