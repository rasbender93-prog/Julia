# Avaliação de OpenClaude e Kimi K3 para o JARVIS

Avaliação baseada nos repositórios e na documentação consultada em 21/12/2026. Confira versões, disponibilidade, preços e licença antes de instalar.

## OpenClaude — Twigpine
Repositório: https://github.com/Twigpine/openclaude

**Papel recomendado:** especialista externo de engenharia de software, não o núcleo do JARVIS.

Pontos fortes: CLI multi-provedor; ferramentas de arquivos e terminal; agentes e tarefas; MCP; busca/fetch web; rotas por agente/modelo; extensão VS Code; servidor gRPC headless com streaming; scripts de privacidade, testes e diagnóstico de runtime.

Limitações e riscos:
- Node.js >=24.22.1 (Node 26 recomendado no README atual).
- O CLI possui ferramentas de terminal e arquivos; não deve receber acesso irrestrito ao computador central.
- O NOTICE informa que o código original derivado do Claude Code permanece sujeito aos termos proprietários da Anthropic; modificações dos contribuidores são MIT onde legalmente possível. Não copiar nem redistribuir o código-fonte completo como parte do JARVIS.
- O projeto dá suporte à versão mais recente e à branch main; versões antigas não são cobertas.
- Não foi instalado nem executado nesta entrega.

**Decisão:** integração externa opcional. Esta versão apenas detecta se `openclaude` está instalado. Não o inicia, não executa comandos e não concede acesso aos arquivos. Uma integração funcional futura exige workspace isolado, permissões mínimas, revisão de diff, testes em sandbox e aprovação antes de aplicar alterações.

Instalação manual separada:
```powershell
npm install -g @twigpine/openclaude@latest
openclaude --version
```

## Kimi K3 — Moonshot AI
Repositório: https://github.com/MoonshotAI/Kimi-K3

**Papel recomendado:** modelo remoto de alto desempenho para pesquisa, análise de documentos, planejamento e programação.

Características publicadas: MoE com 2,8 trilhões de parâmetros totais e cerca de 104 bilhões ativados; visão nativa; contexto anunciado de até 1.048.576 tokens; raciocínio nativo e `reasoning_content`. A documentação exige preservar o turno completo do assistente, inclusive `reasoning_content` e `tool_calls`, em conversas multi-turno.

A API oficial é compatível com o formato OpenAI. O endpoint internacional documentado é `https://api.moonshot.ai/v1`; o ID do modelo deste repositório é `kimi-k3`. A API é paga por uso. A inferência local exige infraestrutura de classe datacenter e não é opção realista para a maioria dos PCs domésticos.

A licença Kimi K3 contém condições específicas para serviços Model-as-a-Service acima de limites de receita e para produtos acima de limites de usuários/receita. Verifique a licença antes de redistribuir pesos ou operar serviço comercial. A API hospedada é diferente de baixar e hospedar os pesos.

**Decisão:** provedor opcional `kimi` adicionado via API Moonshot. Modelo padrão `kimi-k3`. A chave não é embutida no código.

## O que entrou nesta versão
- Provedor Kimi no roteador de modelos.
- Configuração por variáveis de ambiente.
- Persistência local dos metadados de turno necessários ao contexto multi-turno.
- Metadados de raciocínio do provedor não são exibidos na interface.
- Endpoint autenticado `/api/integrations/openclaude` para detecção somente leitura.
- Seletor Kimi na interface e testes automatizados.

## Próximos passos
1. Validar Kimi com chave própria na plataforma oficial, monitorando custos.
2. Implementar adaptador gRPC do OpenClaude somente após definir sandbox e permissões.
3. Criar roteamento por tarefa: modelo local para tarefas simples/privadas; Kimi remoto para tarefas que justifiquem custo e envio de dados.
4. Adicionar orçamento mensal e botão para desativar provedores pagos.
