# JARVIS 7.24

Continuação aditiva da versão 7.23. O pipeline 7.24 conecta os módulos anteriores em oito etapas, do projeto genômico aos requisitos conceituais do bioprocessador.

## Inicialização
Use o procedimento de instalação já existente na distribuição. O novo banco/tabelas são inicializados no startup do servidor. Abra o Painel Unificado e localize “JARVIS 7.24 · Desenvolvimento integrado de biomateriais”.

## API
- `GET /api/v724/biomaterials-pipeline/status`
- `POST /api/v724/biomaterials-pipeline/projects`
- `GET /api/v724/biomaterials-pipeline/projects`
- `POST /api/v724/biomaterials-pipeline/records`
- `GET /api/v724/biomaterials-pipeline/report/{project_id}`

Todos exigem o token principal do JARVIS.

## Registro de evidências
Cada registro identifica etapa, tipo, classe de evidência, título, descrição, fonte HTTPS opcional, identificador e limitações. A classe de evidência é declarada pelo usuário; o sistema não valida a veracidade ou qualidade científica.

## Segurança e escopo
O bioprocessador é tratado como sistema conceitual e conjunto de requisitos. Esta versão não controla hardware, nem fornece parâmetros ou procedimentos para atividades laboratoriais.
