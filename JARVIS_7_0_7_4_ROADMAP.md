# JARVIS 7.0–7.4 — Conversação, interoperabilidade e laboratório multimodal

## Princípios mantidos
- Núcleo único JARVIS, servidor local-first e clientes existentes.
- Memória contextual consultável somente quando aprovada; novas memórias continuam em proposta/revisão.
- Compartilhamento entre serviços exige autorização por operação. Não há leitura de sessões, cookies, senhas ou históricos em segundo plano.
- Voz e visão são entradas iniciadas pelo usuário; sem captura contínua implícita.
- BCI permanece em simulação sintética. Nenhuma aquisição de sinal de equipamento, conexão de hardware ou estimulação neural.
- Avaliação de hardware é documental e não constitui certificação, recomendação clínica ou autorização de uso.

## Estado das etapas

### 7.0 — Motor conversacional integrado
**Implementado nesta base:** `conversation_engine_v70.py` reúne pistas conversacionais adaptativas e até cinco memórias aprovadas para compor contexto. A escrita de memória continua separada e depende de aprovação. A rota `/api/chat` injeta contexto pertinente e diretrizes de resposta no histórico enviado ao provedor.

### 7.1 — Ecossistema de IAs e histórico compartilhado
**Base implementada; conectores ao vivo pendentes:** `provider_ecosystem_v71.py` registra provedores e permite preparar importação/exportação de histórico com autorização explícita e revisão. Não há OAuth, API remota ou sincronização automática habilitada. Para implementação real, cada fornecedor exige API oficialmente documentada, escopos mínimos, gestão segura de tokens, revogação e revisão de termos.

A implementação de OAuth deverá seguir práticas atuais, incluindo Authorization Code + PKCE para clientes públicos e desafios por transação. Referência: RFC 9700.

### 7.2 — Laboratório BCI
**Implementado como simulador matemático:** `bci_lab_v72.py` gera sinais artificiais reproduzíveis e extrai média, desvio-padrão, mínimo, máximo e RMS. Não ingere sinais externos, não faz interpretação clínica e não acessa equipamentos.

### 7.3 — Avaliação de hardware comercial
**Implementado como ficha documental:** `hardware_review_v73.py` cria uma matriz de análise de finalidade, evidência publicada, documentação, privacidade, suporte, custo e validação independente. A cobertura documental não é uma nota de segurança nem uma recomendação de compra/uso. Não existe integração experimental de hardware.

### 7.4 — Integração multimodal
**Implementada como preparação supervisionada de sessão:** `multimodal_orchestrator_v74.py` aceita texto, descrição de imagem fornecida pelo usuário, transcrição fornecida pelo usuário e comandos BCI sintéticos. Exige consentimento explícito, não abre microfone/câmera, não mantém captura contínua e não acessa hardware neural. Comandos simulados requerem confirmação adicional.

## Rotas autenticadas
- `GET /api/v7/status`
- `POST /api/v7/conversation/prepare`
- `GET /api/v7/connectors`
- `POST /api/v7/connectors/shared-history/import`
- `POST /api/v7/connectors/shared-history/export`
- `GET /api/v7/bci/status`
- `POST /api/v7/bci/synthetic-signal`
- `POST /api/v7/hardware-review/template`
- `POST /api/v7/multimodal/session`

Todas exigem o token principal JARVIS. Rotas legadas foram mantidas para compatibilidade.

## Próximos incrementos necessários
1. Concluir interface de painel para memória contextual, histórico compartilhado e laboratório.
2. Selecionar provedores e confirmar disponibilidade de APIs oficiais e escopos antes de qualquer OAuth real.
3. Acrescentar catálogo bibliográfico verificável ao laboratório e persistência de projetos/avaliações em SQLite.
4. Criar importação de imagens e transcrições fornecidas pelo usuário com revisão de privacidade e retenção.
5. Executar testes de integração no Windows 11 e validar instalação Android/PWA; esta entrega é código-fonte Python, não APK nem instalador EXE compilado.

## Execução e testes
```powershell
python -m pytest -q tests
python -m compileall -q jarvis
```

O teste automatizado valida os módulos e as políticas de segurança. Não comprova conectividade com APIs de terceiros, hardware BCI, microfone/câmera ou build nativo.
