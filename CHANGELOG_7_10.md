# JARVIS 7.10 — Signal Visualization Studio

## Novidades
- Visualização do sinal sintético no domínio do tempo.
- Visualização do espectro de potência.
- Espectrograma por janelas com função de Hann e DFT direta limitada.
- Comparação de 2 a 5 experimentos previamente registrados.
- Novas rotas autenticadas `/api/v710/signal-lab/experiments/{id}/visualization` e `/api/v710/signal-lab/compare`.
- Interface responsiva integrada ao painel `/workspace`.

## Segurança e limites
- Apenas sinais sintéticos gerados pelo JARVIS 7.9.
- Não há aquisição de sensores, integração de hardware neural, estimulação ou fluxo de experimentação humana.
- Os gráficos são instrumentos de visualização matemática, não dados clínicos.
- A visualização reconstitui os sinais a partir da configuração e da semente registradas para manter a reprodutibilidade.

## Validação
- Suíte completa: 185 testes aprovados.
- Compilação dos módulos Python validada.
- O build não representa APK, AAB ou instalador Windows compilado.
