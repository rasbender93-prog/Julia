# JARVIS 4.4 — Research Core, Browser Policy e Visão Computacional

## Objetivo
Evolução aditiva sobre a versão 4.3. O JARVIS continua sendo a identidade, API,
controle de permissões e orquestrador central; bibliotecas externas são
capacidades substituíveis, não interfaces concorrentes.

## Núcleo bibliográfico
- APIs públicas Crossref e OpenAlex para descoberta de metadados.
- Deduplicação por DOI normalizado; fallback por hash de título/ano/autoria.
- Cache persistente SQLite, associação a projetos e proveniência por provedor,
  identificador e data de recuperação.
- Entrada manual de referências com validação mínima.
- Busca limitada a 25 resultados por provedor e timeout HTTP; falhas parciais
  são reportadas sem apagar resultados válidos do outro provedor.
- Não baixa PDFs, não contorna paywalls e não presume que metadados equivalem
  a texto integral ou revisão por pares. Verificar DOI, autoria, versão,
  periódico e texto integral antes de citar.

## Rotas novas (autenticadas)
- `POST /api/v4/academic/literature/search`
- `GET /api/v4/academic/literature?project_id=...&limit=...`
- `GET /api/v4/academic/literature/{record_id}`
- `POST /api/v4/academic/literature`
- `GET /api/v4/research-tools`

## Repositórios avaliados
- `obra/superpowers` (MIT): adotados princípios de especificação antes da
  implementação, tarefas pequenas, TDD, depuração sistemática e verificação.
  O plugin externo não é instalado nem executado pelo JARVIS.
- `roboflow/supervision` (MIT): adaptador opcional para anotação/zonas/tracking
  de resultados de modelos. Supervision não é detector; inferência/modelo fica
  separado. Dependência não é instalada automaticamente.
- `browser-use/browser-use` (MIT): política de navegação acadêmica pública,
  com allowlist e bloqueio explícito de login, submissões, downloads em massa,
  execução e bypass de controles. Não é instalado nem iniciado automaticamente.
  APIs bibliográficas são preferidas; navegador só quando uma página exigir
  renderização/interação legítima.

## Licenças e privacidade
O núcleo novo é código JARVIS. As três bibliotecas citadas são MIT segundo os
respectivos repositórios no momento da avaliação. A integração com ARS continua
somente leitura de metadados; seu conteúdo CC BY-NC 4.0 não é copiado nem
redistribuído. Nenhum segredo é enviado às APIs bibliográficas.

## Limitações conhecidas
- Crossref/OpenAlex requerem conexão à internet; a consulta falha de forma
  explícita quando offline. O catálogo local continua consultável.
- Não há ainda importação RIS/BibTeX/EndNote, busca semântica local ou extração
  de PDF. São próximas etapas, não capacidades já concluídas.
- browser-use e supervision são adaptadores opcionais e permanecem inativos
  até instalação/configuração explícita em ambiente isolado.
