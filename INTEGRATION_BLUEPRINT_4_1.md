# JARVIS 4.1 — Arquitetura integrada

## Princípio de desenho
O JARVIS é o único ponto de entrada e o plano de controle. Os demais repositórios
são serviços especializados substituíveis, não aplicações independentes expostas
ao usuário final. A interface deve apresentar uma experiência única.

## Responsabilidades
- **JARVIS 3.7 (núcleo preservado):** autenticação, memória SQLite, histórico,
  agentes existentes, backups, engenharia, geração audiovisual, computação e API.
- **NOMAD:** biblioteca offline, cursos, mapas, notas e, quando a API da versão
  instalada for verificada, recuperação documental. Não substituirá a memória
  conversacional do JARVIS.
- **MiroFish:** simulações multiagente em ambiente isolado. Não será usado como
  roteador geral nem como fonte de fatos. Resultados são cenários, não previsões.
- **Avatar:** apresentação visual e de voz. Não contém regras de negócio nem
  lógica de decisão.

## Fluxo unificado
1. A API autenticada do JARVIS recebe a solicitação.
2. O roteador identifica departamento e política de revisão.
3. A camada de conhecimento consulta primeiro memória local e fontes configuradas.
4. NOMAD pode fornecer conhecimento offline após contrato de API validado.
5. MiroFish só é acionado para simulações explicitamente solicitadas e aprovadas.
6. O revisor valida fontes, citações, incerteza e riscos.
7. O JARVIS entrega uma resposta única; avatar e voz apenas a apresentam.

## Regras de integração
- Não compartilhar diretamente bancos de dados internos entre repositórios.
- Usar APIs versionadas, timeouts, health checks e circuit breakers na evolução.
- Não adivinhar endpoints upstream. A versão atual só testa a raiz HTTP de NOMAD e
  MiroFish; não executa consultas RAG nem submete simulações.
- Não instalar NOMAD diretamente no Windows. Usar WSL2/Docker ou host Linux
  separado, com acesso restrito. NOMAD não oferece autenticação nativa por padrão.
- Não expor portas de serviços internos à internet.
- Segredos permanecem no ambiente local; nunca no frontend, banco exportado ou Git.
- Dados e resultados de domínios jurídico, médico, genético e químico exigem
  revisão especializada antes de decisões ou usos de consequência relevante.

## Avatar
O perfil visual é armazenado em `jarvis_settings` na tabela já existente.
O modelo GLB/GLTF precisa de rig humanoide e blendshapes faciais para animação.
Vozes são perfis selecionáveis; o mecanismo TTS será conectado ao provedor
escolhido numa etapa posterior. Nenhum modelo 3D ou voz sintética final está
incluído nesta integração.

## API nova
Todas as rotas abaixo usam a autenticação Bearer já existente:
- `GET /api/v4/architecture`
- `GET /api/v4/departments`
- `POST /api/v4/route`
- `GET /api/v4/integrations`
- `GET /api/v4/avatar`
- `PUT /api/v4/avatar`

## Testes
Executar `pytest -q`. Os testes 3.7 originais devem continuar passando.
