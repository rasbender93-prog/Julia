# JARVIS 4.7 — Ecosystem & Learning Studio

## Objetivo
Ampliar o JARVIS com capacidades educacionais, multimídia, 3D, automação e revisão defensiva sem transformar repositórios externos em dependências obrigatórias. A interface e a política de execução continuam no JARVIS.

## Avaliação dos repositórios
| Repositório | Decisão 4.7 | Limite |
|---|---|---|
| yt-dlp | Descoberta de instalação; metadados apenas | Downloads desativados; somente mídia autorizada poderá ser tratada em futura integração |
| img2threejs | Diretório opcional detectável | Não executa agentes ou gera GLB sem ambiente validado |
| Impeccable | Diretrizes de critique/audit adotadas | Skills externas não são instaladas automaticamente |
| DeepTutor_Seu | Padrões de tutoria considerados | Não duplicar seu backend; integração futura por API versionada |
| gpu-unlock | Não integrado | Requer módulo de kernel e alterações no boot; nenhuma modificação de baixo nível |
| Postiz | Descoberta de URL opcional | Publicação e agendamento desativados; autorização humana e OAuth oficial exigidos |
| n8n | Descoberta de URL opcional | Workflows não executam por descoberta; execução futura com allowlist e aprovação |
| anatomy | Diretrizes para ilustrações isométricas educacionais | Runtime 3D externo opcional; não promete modelos humanos anatômicos validados |
| AutoHedge | Não integrado | JARVIS mantém-se em educação financeira e não incorpora execução autônoma de operações financeiras |
| Strix | Revisão defensiva passiva local | Sem exploração dinâmica ou teste de sistemas de terceiros |
| book-to-skill | Esquema nativo de skill de estudo | Somente materiais próprios/licenciados; não reproduzir livros protegidos |

## Novidades nativas
- `GET /api/v4/ecosystem`: estado das integrações opcionais, sem iniciar processos externos.
- `POST /api/v4/learning/study-plan`: roteiro de aprendizagem em cinco etapas.
- `POST /api/v4/learning/skill-outline`: estrutura de skill com objetivos, conceitos, regras e anti-padrões.
- `GET /api/v4/security/passive-audit`: auditoria passiva de configuração local.
- Variáveis opcionais para URLs n8n/Postiz e diretórios DeepTutor/img2threejs/book-to-skill.

## Política operacional
- Sem publicação, postagem, envio de mídia ou execução de workflow sem ação explícita e confirmação.
- Sem download automático de vídeos ou conteúdo protegido.
- Sem execução de código de terceiros ao apenas consultar status.
- Sem varredura ativa de segurança em alvos externos.
- Sem alterações em kernel, firmware, bootloader ou driver.
- Nenhuma chave/token é exibida pelos endpoints de status.

## Próxima etapa técnica
Validar contratos de API das instâncias n8n e Postiz, construir um editor de fluxos com aprovação humana, conectar gerador 3D após escolher o runtime de modelagem e acrescentar o painel visual de pesquisa/aprendizagem.
