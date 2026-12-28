# JARVIS 7.10 — Signal Visualization Studio

A versão 7.10 amplia o laboratório de processamento digital de sinais da 7.9 com gráficos do sinal no tempo, espectro de potência, espectrograma e comparação de experimentos sintéticos.

## Uso
1. Inicie o servidor JARVIS.
2. Abra `/workspace` e autentique-se com o token já configurado.
3. Crie experimentos sintéticos na seção 7.9.
4. Selecione um experimento na seção 7.10 e clique em **Visualizar experimento**.
5. Para comparar, selecione de dois a cinco experimentos e use **Comparar selecionados**.

## API
- `GET /api/v710/signal-lab/experiments/{experiment_id}/visualization`
- `POST /api/v710/signal-lab/compare` com `{ "experiment_ids": ["id1", "id2"] }`

Todas as rotas exigem o mesmo token de autenticação do JARVIS.

## Limites
Somente sinais artificiais gerados pela versão 7.9. Nenhum dispositivo fisiológico ou neural é acessado. A visualização não é ferramenta diagnóstica.
