# JARVIS 6.7.0 — Skill Ecosystem & Supervised Capability Planning

## Novidades
- Catálogo curado de 12 repositórios indicados, com domínio, licença declarada, estado de integração, usos permitidos e limites.
- Planejador de habilidades por tarefa: recomenda capacidades sem instalar, clonar, importar ou executar software externo.
- Novos endpoints autenticados `GET /api/v4/skills/catalog` e `POST /api/v4/skills/plan`.
- Auditoria das solicitações de planejamento sem registrar o conteúdo completo da tarefa.
- Atualização da identificação da aplicação para 6.7.0.

## Decisões de integração
- OpenViking e Nextcloud permanecem serviços independentes devido à licença AGPL-3.0 de seus componentes centrais; não há código deles incorporado.
- Obscura e Browser Use ficam restritos a pesquisa pública, sem stealth, evasão, credenciais, cookies ou ações em contas.
- Echo Dot Assist é referência de arquitetura de voz; microfone ambiente e escuta permanente não são ativados.
- YouTube Automation prepara roteiros e materiais, mas não publica nem agenda automaticamente.
- Cybersecurity Skills foi reduzido a tópicos defensivos, educativos e de revisão autorizada.
- ACE-Step exige avaliação de hardware e instalação separada; não baixa modelos automaticamente.
- Diagram Design e PPT Master são usados como referências para fluxos nativos de diagramas e apresentações editáveis.
- AgentMemory e Harness Engineering são referências de avaliação e qualidade; não substituem o controle de memória do JARVIS.

## Limites
- Nenhum dos 12 repositórios é clonado, importado ou executado automaticamente.
- Nenhuma sincronização com Nextcloud, gravação de áudio, automação de navegador autenticado ou publicação em redes está habilitada.
- OpenJarvis 6.6 continua como motor local separado, com os mesmos controles loopback e confirmação explícita.

## Validação
- Testes do catálogo, isolamento de metadados, seleção de habilidades e restrições defensivas adicionados em `tests/test_skills_ecosystem_v67.py`.
- A execução integral da suíte e validação do pacote são registradas no relatório de entrega.
