# JARVIS 3.7

## Entregas
- Snapshots SQLite consistentes, ZIP com manifesto e SHA-256, verificação de integridade e listagem autenticada.
- Restauração somente offline, com backup de segurança automático e validação antes da substituição.
- Runtime inicial para Desenvolvedor/Revisor: somente `python -m pytest -q tests`, após aprovação da tarefa e confirmação explícita.
- Execução com `shell=False`, argumentos fixos, timeout de 180 s e ambiente de processo reduzido.
- Roteador consultivo de computação local/híbrida com política `local_only`; não despacha nem transfere dados.
- Painéis de backup, execução de testes e recomendação de computação na interface.

## Validação
- `python -m compileall -q jarvis tests`: aprovado.
- `node --check jarvis/static/app.js`: aprovado.
- `PYTHONPATH=. pytest -q`: 37 testes aprovados.
- Smoke tests de API: backup/listagem, recomendação de computação e bloqueio de restauração online aprovados.
- Execução real do runtime fixo: suíte completa concluída com 37 testes aprovados.

## Limitações
- Nenhuma instalação ou execução foi realizada no Windows/Android do usuário.
- Não há sincronização multi-master nem cópia remota automática dos backups.
- O executor de agentes não é sandbox forte e não executa código arbitrário; permanece restrito à suíte local de testes.
- O roteador híbrido apenas recomenda ambientes; não inicia GPUs, Kaggle ou provedores.
- Dois avisos de depreciação do FastAPI (`on_event`) permanecem.
