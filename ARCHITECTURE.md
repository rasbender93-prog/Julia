# Arquitetura JARVIS 2.0

## Decisões
- Computador matriz: hospeda API, banco, inferência local e agentes.
- Android: cliente web responsivo na primeira versão; app nativo posterior.
- Nuvem: provedores opcionais por API; não necessária para Ollama local.
- Segurança: token bearer, allowlist de aplicativos, confirmação para ação de abertura.
- Percepção: captura de tela explícita, sem gravação contínua.
- Evolução: propostas de atualização serão separadas do mecanismo de instalação; nenhuma alteração automática no núcleo.

## Fluxo de solicitação
Android/Desktop -> FastAPI -> autenticação -> Task Manager -> roteador de modelo -> resposta.
Operações locais devem passar por ferramentas restritas e auditáveis.

## Próximos módulos
1. Task queue e estado de tarefas.
2. Computer-use agent com sandbox, allowlist de ações e confirmação.
3. Visão OCR/VLM com captura sob demanda.
4. Conectores OAuth para calendário e e-mail.
5. Evolution Manager: coleta de releases, SBOM, análise de dependências, testes em sandbox, diff legível, backup, aprovação assinada e rollback.
6. Serviço Android nativo e notificações push.
7. Câmera via permissão explícita e indicador de uso.

## Limitações conhecidas
O diagnóstico de GPU nesta versão é básico e não calcula VRAM dedicada com precisão. O suporte a modelos e nomes de versões deve ser conferido no provedor antes da implantação.

## Evolução 2.1
- `kaggle_cloud.py`: integração opcional ao Kaggle CLI com notebook diagnóstico privado, confirmação antes do envio e recuperação de saída. Credenciais ficam fora do JARVIS, no mecanismo local do CLI.
- `game_tools.py`: teste de entrada limitado, curto e supervisionado para jogos próprios/offline.
- A camada de anúncios está documentada como próximo módulo de reconhecimento de controles oficiais com confirmação; não há bloqueio, simulação de visualizações nem clique implementado nesta versão.
- O Kaggle é um worker efêmero para tarefas em lote, não memória RAM remota persistente nem um servidor sempre ativo.


## Evolução 3.2 — control plane multiagente
- `orchestration.py`: catálogo de perfis, roteamento heurístico, tarefas, aprovação, mensagens e eventos.
- SQLite guarda o quadro e o log de eventos; API protegida por bearer token.
- A camada atual é apenas control plane: não executa processos externos nem despacha mensagens.
- O avanço para runtime depende de sandbox real, allowlists aplicadas no host, limites e revisão humana.


## Evolução 3.3 — engenharia, defesa e linguagem

- `cyber_defense.py`: trilha de aprendizagem defensiva e inventário declarativo local.
- `engineering.py`: catálogo multidisciplinar, cálculo elétrico ideal de baixa tensão e rascunho CAD OpenSCAD.
- `language_interface.py`: perfis de comunicação versionados e revisão periódica controlada pelo usuário.
- `orchestration.py`: especialistas adicionais para mecânica, elétrica e CAD.
- A interface web expõe esses recursos por endpoints autenticados; nenhuma saída CAD é enviada automaticamente a uma impressora e nenhuma ação de rede é executada pelo módulo de cibersegurança.

## JARVIS 3.4 — camada de geração de mídia

`jarvis/media_generation.py` implementa uma fronteira de provedor para imagem e vídeo. O catálogo é configurado explicitamente por variáveis de ambiente e cada requisição é validada contra o allow-list do tipo de mídia. As credenciais são lidas exclusivamente no servidor. `main.py` expõe endpoints autenticados para capacidades, submissão confirmada, consulta de estado e histórico local. A tabela `media_tasks` guarda somente metadados e URLs retornadas pelo provedor.

A arquitetura usa como referência conceitual o fluxo do `wide-trace/open-higgsfield` (catálogo por capacidades, envio no servidor e consulta assíncrona), sem reutilizar código-fonte. O repositório de referência não apresenta uma licença identificável no README/metadata consultado; por isso, a implementação JARVIS é independente.


## JARVIS 3.5 — creative adapters

- `triposplat_adapter.py` checks an external TripoSplat checkout and five configured checkpoint paths, validates output settings and launches a fixed Python bridge without a shell. Image inputs are validated and saved inside `media_workspace`; output paths are constrained to the same workspace.
- `cinematic_studio.py` builds a production brief inspired by the Cinematic Skill workflow. It does not silently execute external scripts or fetch unlicensed assets.
- `/api/creative/*` exposes capability, task and planning endpoints. TripoSplat jobs are recorded in SQLite and run in a background thread; interrupted jobs are marked on server startup.
- The image-to-Gaussian representation is intended for 3D viewing, not CAD manufacturing.

## JARVIS 3.6 — Multidispositivo, PWA e pipeline criativo integrado

- UI responsiva e PWA com cache restrito ao shell estático; API e dados privados nunca são armazenados pelo service worker.
- Endpoint configurável por dispositivo; token mantido somente em `sessionStorage`.
- CORS opcional com allow-list exata via `JARVIS_ALLOWED_ORIGINS`.
- Endpoint autenticado de conectividade descreve serviços sem revelar segredos ou caminhos locais.
- Planejamento cinematográfico por cena, com prompts de imagem/vídeo, direção de câmera e manifesto de assets 2D/3D/áudio.
- Arquitetura recomendada: computador matriz + dispositivos clientes via LAN ou VPN privada com HTTPS. Sem replicação multi-servidor nesta versão.
- Consulte `DEPLOYMENT_3_6_MULTIDISPOSITIVO_NUVEM.md` antes de habilitar acesso remoto.


## JARVIS 3.7

A camada de continuidade cria snapshots SQLite verificados e restauração autenticada com snapshot de segurança. O runtime de agentes ainda é deliberadamente estreito: somente developer/reviewer podem disparar a suíte pytest fixa após aprovação. O roteador híbrido calcula recomendações de execução sem transferir dados ou consumir recursos cloud. A sincronização segue centralizada no servidor matriz; não existe replicação multi-servidor.


## JARVIS 4.8 — Laboratório 3D

O núcleo `jarvis.engineering_lab` produz manifestos paramétricos validados (`jarvis.scene.v1`) para cenas Three.js, com primitivas, dimensões, posições, rotações, materiais e unidades. O manifesto não equivale a malha renderizada nem a exportação CAD/GLB; renderizadores externos permanecem opcionais.


## JARVIS 4.9 — Exportação 3D

O Laboratório 3D agora exporta cenas validadas em glTF 2.0 binário (GLB), mantendo conversão de unidades, transformações e materiais básicos. A interface de edição/renderização interativa e os adaptadores externos permanecem como etapas futuras. Consulte `JARVIS_4_9_ENGINEERING_LAB.md`.
