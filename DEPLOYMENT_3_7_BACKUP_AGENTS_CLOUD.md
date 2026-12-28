# JARVIS 3.7 — backups, runtime limitado e roteamento híbrido

## Novidades

- Snapshot SQLite consistente via API de backup nativa do SQLite.
- Arquivo ZIP com manifesto, SHA-256 e verificação `PRAGMA integrity_check`.
- Restauração autenticada, com confirmação e criação automática de snapshot de segurança antes da substituição.
- Runtime inicial de agentes limitado a executar `python -m pytest -q tests` no repositório local.
- Roteador de computação que recomenda local/API/Kaggle/GPU cloud sem despachar tarefas nem transferir dados.

## Backup

O diretório padrão é `backups/` dentro do diretório do JARVIS. Pode ser alterado por `JARVIS_BACKUP_DIR`. O diretório é ignorado pelo Git.

Crie backups regulares e copie-os, por um canal protegido, para outro disco ou armazenamento privado. A cópia remota não é automatizada nesta versão. Os backups contêm histórico e metadados do banco, portanto são dados privados: restrinja permissões e criptografe o disco/volume.

## Restauração

A restauração é deliberadamente offline para evitar corrida com requisições concorrentes no SQLite. Pare o servidor, abra PowerShell na pasta do projeto e execute `python -m jarvis.backup_manager restore <backup_id> --confirm`. O utilitário valida identificador, integridade do ZIP, hash e integridade SQLite; também cria um backup de segurança antes da substituição. Não restaure arquivos recebidos de fontes não confiáveis.

## Runtime de agentes

Somente agentes `developer` e `reviewer` podem executar a ação fixa `pytest_suite`, após aprovação da tarefa e confirmação explícita. O processo usa lista de argumentos fixa, `shell=False`, timeout de 180 segundos e ambiente reduzido sem as variáveis de API do JARVIS. O texto da tarefa não é interpretado como comando. Outros agentes permanecem sem executor.

Isto ainda não é um sandbox de segurança forte: subprocesso no mesmo usuário e sistema operacional pode acessar permissões desse usuário. Para execução de código de terceiros ou tarefas de engenharia, integrar contêiner isolado/VM com rede desabilitada, limites de CPU/RAM/disco e diretório descartável antes de ampliar o runtime.

## Roteamento híbrido

`/api/compute/recommend` avalia workload, privacidade, GPU, RAM e orçamento. É somente consultivo. Não cria instâncias, não chama Kaggle, não chama provedores de mídia e não envia arquivos. `local_only` sempre mantém a recomendação local.

## Sincronização entre dispositivos

Os dispositivos conectados à mesma instância veem o mesmo SQLite no computador matriz. Não há replicação multi-master nem edição offline sincronizada. Para resiliência, use backup e cópia externa criptografada; não exponha o banco SQLite como arquivo compartilhado em rede.

## Testes e limites

- Testes automatizados cobrem backup/restore, integridade, traversal, roteamento e runtime limitado.
- Não foi executado teste de restore no Windows físico.
- Não há integração S3/Drive/WebDAV nem backup remoto automático.
- Não há execução geral de comandos nem runtime LLM independente por agente.
