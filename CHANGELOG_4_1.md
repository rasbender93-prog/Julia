# JARVIS 4.1 — integração unificada

- Preservado o núcleo JARVIS 3.7, seus módulos e banco SQLite.
- Adicionada camada única de roteamento de departamentos e políticas.
- Adicionadas rotas autenticadas `/api/v4`.
- Adicionada configuração persistente de avatar/voz na tabela `jarvis_settings` existente.
- Adicionadas fronteiras opcionais para NOMAD e MiroFish, sem presumir APIs não documentadas.
- Mantidos os módulos existentes de mídia, TripoSplat, engenharia, computação e agentes.
- Validação: 43 testes aprovados (37 originais + 6 novos).

Esta versão não inclui modelo 3D final, motor TTS, recuperação RAG do NOMAD nem submissão de simulação ao MiroFish.
\n## 4.2 — Integração acadêmica ARS (camada de controle)\n\n- Adicionado conector externo somente leitura para detectar instalação e metadados das skills Academic Research Skills.\n- Adicionado registro SQLite de projetos acadêmicos, etapas, checkpoints e eventos auditáveis.\n- Adicionadas rotas autenticadas `/api/v4/academic/*`.\n- Não foram copiados conteúdos do upstream; licença CC BY-NC 4.0 documentada.\n- Execução dos agentes ARS e conectores bibliográficos reais permanecem como próximas etapas.\n\n## 4.3 — Inteligência financeira educacional e componentes de interação\n\n- Novo módulo de educação financeira e cenários hipotéticos (sem corretoras, cotações ou ordens).\n- Novas rotas `/api/v4/finance*` e `/api/v4/external-capabilities`.\n- Registro de descoberta para Open-LLM-VTuber, Camofox, Handy e Humanizer.\n- Política de navegador limitada a leitura autorizada, sem recursos de evasão.\n- Vibe-Trading considerado como referência arquitetural; sua execução de negociação não foi incorporada.\n