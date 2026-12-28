# JARVIS 4.3 — Inteligência financeira educacional e componentes de interação

## Arquitetura
JARVIS permanece como interface, identidade, autenticação e orquestrador. Repositórios externos são tratados como componentes opcionais, isolados e substituíveis. Esta entrega não incorpora código-fonte desses projetos.

## Vibe-Trading
O repositório foi considerado como referência de arquitetura de pesquisa quantitativa e simulação. A distribuição JARVIS não incorpora seu agente de negociação, conectores de corretoras, execução de ordens ou mecanismos de negociação. A camada financeira desta versão é educacional e usa apenas parâmetros hipotéticos fornecidos pelo usuário.

## Inteligência financeira
Novo módulo `jarvis/finance_education.py`:
- juros compostos;
- cenários de contribuição periódica;
- efeito hipotético de custos;
- ajuste ilustrativo pela inflação;
- educação sobre risco, diversificação, demonstrações financeiras e fraudes.

O cálculo não usa cotações, ativos reais, corretoras ou dados de mercado. Não produz sinais de compra/venda, alocação recomendada, previsão ou promessa de retorno.

## Componentes externos considerados
- Open-LLM-VTuber: referência para voz, interação em tempo real e avatar Live2D. O contrato de integração ainda precisa ser verificado; nenhum serviço é iniciado automaticamente.
- Handy: referência para transcrição local e privacidade de áudio. A integração depende de instalação e permissões locais.
- Camofox: considerado apenas como navegador de leitura assistida, com restrições explícitas. Não habilitar fingerprint spoofing, rotação de proxy, importação de cookies ou automação de autenticação.
- Humanizer: referência para revisão de estilo. A revisão deve preservar fatos, números, fontes, autoria e transparência; não deve ser usada para mascarar autoria ou enganar detectores.

## Rotas
- `GET /api/v4/finance`
- `POST /api/v4/finance/compound-scenario`
- `GET /api/v4/external-capabilities`

## Configuração
Variáveis opcionais em `.env`:
- `JARVIS_VTUBER_BASE_URL`
- `JARVIS_CAMOFOX_BASE_URL`
- `JARVIS_HANDY_EXECUTABLE`
- `JARVIS_HUMANIZER_SKILL_PATH`

As variáveis permitem descoberta e verificação inicial. Não ativam execução de agentes ou processos externos.

## Licenças e cautelas
As páginas consultadas declaram MIT para Vibe-Trading, Camofox, Handy, Humanizer e o backend Open-LLM-VTuber. Modelos Live2D de amostra e componentes do frontend Open-LLM-VTuber podem ter termos adicionais; verificar a licença do artefato exato antes de redistribuir. O ARS previamente considerado possui CC BY-NC 4.0 e continua externo.

## Próximas etapas técnicas
1. Verificar contratos e versões das APIs do avatar/voz.
2. Criar integração de transcrição com confirmação de microfone e armazenamento local opt-in.
3. Adicionar fontes públicas de educação financeira e glossário com proveniência.
4. Se for criado um simulador de mercado, usar dados sintéticos ou históricos claramente identificados, sem conectar contas reais ou enviar ordens.
