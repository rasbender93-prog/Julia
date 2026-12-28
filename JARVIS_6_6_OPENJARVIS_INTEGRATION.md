# JARVIS 6.6 — Integração OpenJarvis

## Decisão arquitetural
OpenJarvis é um framework de IA pessoal local-first, não um plugin isolado. O JARVIS integra-se pelo servidor HTTP compatível com OpenAI documentado pelo projeto, sem incorporar o código upstream. A licença declarada é Apache-2.0; o repositório e os documentos permanecem separados.

## Escopo permitido
- Verificação local de `/health`.
- Listagem de modelos por `/v1/models`.
- Envio de uma mensagem individual a `/v1/chat/completions`, mediante confirmação, usando exclusivamente o agente `simple`.
- Sem histórico JARVIS, anexos, tools, skills, shell, browser, agentes autônomos, conectores de mensagens ou jobs agendados.

## Controles fail-closed
- URL HTTP loopback somente (`127.0.0.1`, `::1` ou `localhost`); não aceita DNS remoto, credenciais embutidas, caminho, query ou fragmento.
- Configuração OpenJarvis precisa existir e declarar `agent.default_agent = "simple"`.
- `server.host` precisa ser loopback.
- Modelo precisa constar em `/v1/models`.
- A rota exige `confirmed=true` e está sob autenticação do router `/api/v4`.
- Respostas contendo `tool_calls` são rejeitadas.
- Timeout de saúde/modelos: 4 s; timeout de geração: 60 s.

## API
`GET /api/v4/external-capabilities` inclui `openjarvis`.

`POST /api/v4/openjarvis/chat`:
```json
{"message":"Explique o conceito de entropia.","model":"qwen3.5:4b","confirmed":true}
```

## Instalação e custos
O JARVIS não baixa o OpenJarvis, Ollama ou modelos automaticamente. A instalação upstream pode obter ferramentas, runtime e modelos adicionais; revise os scripts oficiais antes de executá-los. O preset `chat-simple` é documentado pelo upstream como conversa sem ferramentas e sem overhead de agente. O servidor local deve permanecer ligado ao loopback; não exponha a porta 8000 à rede pública.

## Referência e licença
- Repositório: https://github.com/open-jarvis/OpenJarvis
- Licença upstream: Apache License 2.0.
- A integração é uma camada independente por API; não redistribui código-fonte upstream.

## Migração de dados JARVIS anteriores
O ZIP de distribuição não contém banco de dados nem chaves runtime. Se uma instalação anterior já possui dados de sincronização cifrados, mantenha a cópia de segurança da chave local antiga e do banco correspondente antes de atualizar; não substitua nem apague esses arquivos até validar a recuperação dos dados.
