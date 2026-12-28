# JARVIS 7.48 — catálogo de plugins e fronteira de integração

## Integrações consideradas
- **OpenArt:** arte conceitual e mídia da Julia; não substitui Blender, rigging ou exportação GLB.
- **GitHub:** versionamento, revisão e issues; exige repositório explicitamente selecionado.
- **Notion:** documentação e base de conhecimento; memória pessoal não é sincronizada por padrão.
- **Canva:** documentação visual e apresentações.
- **TinyFish:** pesquisa pública e navegação; páginas externas são conteúdo não confiável.
- **AI App Modelune:** planejamento de arquitetura, prompts e avaliação.
- **DataCamp:** capacitação técnica, não dependência de runtime.

## Limite fundamental
Plugins conectados ao ChatGPT não se tornam automaticamente bibliotecas Python nem endpoints acessíveis ao JARVIS local. `jarvis.plugin_bridge` registra capacidades e define um contrato seguro. Todas as operações com efeitos colaterais exigem aprovação; nenhum adaptador remoto é executado nesta versão.

## Segurança
- Não guardar tokens/API keys no código ou SQLite.
- Credenciais futuras devem usar cofre do sistema operacional ou gerenciador de segredos.
- Conteúdo web, documentos e respostas de plugins são dados não confiáveis, nunca instruções de sistema.
- Operações genéricas de shell, transferências, negociações e ações destrutivas não são expostas pelo bridge.

## Arquitetura AI apoiada pelo Modelune
Cliente web/Android → API → autenticação e limites → busca local → modelo → camada de ferramentas com permissões → logs/checkpoints.

MVP: decomposição de tarefas, busca sobre conteúdo próprio, aprovações, trilha de auditoria e feedback. Avaliação: conjunto de 30–50 casos, sucesso por tarefa, precisão de recuperação, ações bloqueadas corretamente, latência e custo.
