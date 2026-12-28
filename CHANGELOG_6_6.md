# JARVIS 6.6.0 — OpenJarvis local inference connector

## Novidades
- Integração opcional com o servidor local OpenJarvis, projeto Apache-2.0 da organização open-jarvis.
- Descoberta de saúde e modelos por `GET /health` e `GET /v1/models`.
- Chat local via API compatível com OpenAI, limitado ao agente `simple` e servidor ligado somente a loopback.
- Cada envio exige confirmação explícita; somente a mensagem atual é encaminhada. O histórico JARVIS não é compartilhado.
- Nenhuma ferramenta é enviada (`tools: null`); chamadas de ferramentas recebidas são rejeitadas.
- Não executa CLI, shell, skills, agentes autônomos, sincronização externa ou instalação automática do OpenJarvis.
- Endpoint autenticado: `POST /api/v4/openjarvis/chat`.

## Configuração
1. Instale e configure OpenJarvis separadamente, seguindo a documentação upstream.
2. Use o preset `chat-simple`, com `[agent] default_agent = "simple"`.
3. Mantenha `[server] host = "127.0.0.1"` e a porta padrão `8000`.
4. Opcionalmente defina `JARVIS_OPENJARVIS_BASE_URL=http://127.0.0.1:8000` no ambiente do JARVIS.
5. Consulte `GET /api/v4/external-capabilities`; para enviar uma mensagem use `POST /api/v4/openjarvis/chat` com `confirmed: true`.

O conector recusa URLs remotas, agentes diferentes de `simple`, hosts não-loopback e modelos não listados pelo servidor. O OpenJarvis permanece um componente separado; não é copiado nem embutido no pacote JARVIS.

## Validação
- Testes de segurança do conector: configuração ausente, bloqueio de URL remota, exigência do agente simple, ausência de histórico/ferramentas e rejeição de tool calls.
- A integração real depende de OpenJarvis e de um modelo local instalados no computador do usuário; não foi declarada ativa neste ambiente.
