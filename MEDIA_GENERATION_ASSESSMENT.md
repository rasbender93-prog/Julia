# JARVIS 3.4 — avaliação da camada de imagens e vídeos

## Referência externa

O repositório `wide-trace/open-higgsfield` descreve um estúdio com catálogo de modelos orientado por capacidades, formulário unificado para imagem/vídeo, submissão exclusivamente no servidor, consulta periódica de tarefas e galeria. A documentação também indica que o cliente não chama diretamente a API de geração e que credenciais ficam sob gestão do servidor.

Referências:
- https://github.com/wide-trace/open-higgsfield
- https://github.com/wide-trace/open-higgsfield/blob/main/src/openhiggsfield/openhiggsfield-app.tsx

## Decisão de propriedade intelectual

A página consultada não apresenta licença de software identificável. Por prudência, JARVIS 3.4 não copia nem incorpora código-fonte, componentes, catálogo ou assets desse projeto. A implementação própria aproveita apenas conceitos arquiteturais gerais: adaptador de provedor, catálogo explícito, validação por tipo de mídia e tarefas assíncronas.

## Entregue na versão 3.4

- Camada independente `jarvis/media_generation.py`.
- Provedor compatível com o padrão de API descrito no README do projeto de referência.
- Allow-list separada para modelos de imagem e vídeo, configurada no `.env`.
- Credenciais exclusivamente no servidor; não são devolvidas à interface.
- Requisição autenticada, confirmação explícita antes do envio e aviso de possível consumo de créditos.
- Geração por texto para imagem e vídeo; proporções predefinidas; duração de vídeo limitada a 5, 8 ou 10 segundos.
- Consulta manual de estado e leitura de URLs HTTPS de saída.
- Histórico SQLite com metadados, sem armazenar cópias dos arquivos gerados.
- Inclusão do repositório na revisão semanal supervisionada.

## Configuração

Definir no `.env`:
- `JARVIS_MEDIA_PROVIDER=open_higgsfield`
- `JARVIS_MEDIA_API_BASE_URL=https://...`
- `JARVIS_MEDIA_API_KEY=...`
- `JARVIS_MEDIA_IMAGE_MODELS=model-a;model-b`
- `JARVIS_MEDIA_VIDEO_MODELS=model-c;model-d`

Os IDs são exemplos de formato, não recomendações nem modelos garantidos. Inserir somente IDs confirmados na própria conta/provedor. Reiniciar o servidor após editar o arquivo. Não colocar a chave no navegador, em mensagens, no Git ou em arquivos compartilhados.

## Limitações conhecidas

- Nenhuma credencial real foi usada; o contrato foi testado com respostas simuladas.
- A compatibilidade depende do endpoint e do formato de resposta do provedor efetivamente contratado.
- Sem descoberta automática de modelos.
- Sem upload de imagem, áudio ou vídeo de referência; sem image-to-image ou image-to-video.
- Sem edição, extensão, multi-shot ou áudio nativo.
- Sem transferência dos resultados para armazenamento local; URLs são mantidas como metadados.
- A consulta de estado é manual nesta versão; não há worker de polling contínuo.
- A chave em `.env` é um segredo local em texto simples; o diretório deve ter acesso restrito e o arquivo não pode ser enviado ao Git.

## Validação

- `python -m compileall -q jarvis tests`: aprovado.
- `node --check jarvis/static/app.js`: aprovado.
- `PYTHONPATH=. pytest -q`: 22 testes aprovados.
- Teste de API com provedor desativado: aprovado.
- Não foram realizados testes com serviço remoto real, Windows físico, geração paga ou mídia de referência.

## Próxima evolução sugerida — 3.5

1. Catálogo de modelos carregado de configuração estruturada, com capacidades por modelo.
2. Worker de consulta de tarefas com limite de tempo, backoff e recuperação após reinício.
3. Upload privado e assinado de referências, sem URLs públicas permanentes.
4. Galeria com miniaturas, favoritos e download validado.
5. Adaptadores adicionais para provedores de imagem/vídeo, cada um com testes de contrato.
6. Fluxo de projeto audiovisual: roteiro, storyboard, prompts por cena, geração, revisão humana e montagem final.


## Atualização 3.5 — TripoSplat e Cinematic Skill

### TripoSplat
O repositório oficial descreve inferência de uma imagem 2D para Gaussian splats com número configurável de elementos, exportação PLY/SPLAT e workflow ComfyUI. O código e os pesos são declarados MIT. JARVIS integra um adaptador local separado; não incorpora os arquivos do repositório. O adaptador exige checkout e cinco checkpoints configurados pelo operador, e só inicia inferência após confirmação. A representação Gaussian splat não equivale a malha poligonal imprimível nem a projeto CAD.

### Cinematic Skill
O repositório MIT monta filmes narrados por código, sincronizando roteiro, voz, imagens com licença registrada, movimento de câmera, efeitos sonoros, mixagem e legendas. O JARVIS inclui planejamento de produção com cinco blocos narrativos e quatro pontos de aprovação. A execução do renderer upstream permanece opcional e manual; a versão atual não clona o repositório nem instala dependências por conta própria.

### Referências e licenças
- TripoSplat: https://github.com/VAST-AI-Research/TripoSplat — MIT; https://github.com/VAST-AI-Research/TripoSplat/blob/main/LICENSE
- Cinematic Skill: https://github.com/Moh4696/cinematic-skill — MIT; https://github.com/Moh4696/cinematic-skill/blob/main/LICENSE

### Limitações de validação
Nenhuma inferência TripoSplat real foi executada: não há checkpoints nem ambiente GPU nesta validação. O planejamento cinematográfico foi testado localmente, mas o renderizador completo, TTS e FFmpeg não foram executados como pipeline integrado.
