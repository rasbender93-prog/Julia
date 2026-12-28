# JARVIS 4.9 — Engineering Lab & GLB Export

## Entrega
A 4.9 preserva o núcleo paramétrico 4.8 e acrescenta exportação nativa de cenas validadas para glTF 2.0 binário (`.glb`), sem dependência Python externa e sem executar Blender, scripts de terceiros ou serviços remotos.

### Rotas
- `GET /api/v4/engineering/3d/capabilities`
- `POST /api/v4/engineering/3d/scenes`
- `POST /api/v4/engineering/3d/scenes/{scene_id}/glb` — recebe a mesma estrutura de cena e retorna `model/gltf-binary` com nome `{scene_id}.glb`.

### Geometrias e unidades
Caixa, esfera, cilindro, cone e toro. Dimensões e posições são convertidas de m/cm/mm para metros no GLB. A orientação de rotação é exportada como quaternion. Materiais PBR recebem a cor, rugosidade e metalicidade definidas no manifesto.

### Limitações
- A API exporta GLB; ainda não oferece editor visual interativo embutido, importação de malhas externas, rigging, animação, simulação física ou análise estrutural.
- O exportador gera malhas procedurais simples; não é CAD paramétrico industrial nem ferramenta de certificação.
- A geometria de cada primitiva é uma aproximação poligonal adequada para visualização e prototipagem inicial.
- Nenhum repositório externo da lista é instalado ou executado automaticamente.

## Matriz de avaliação dos repositórios sugeridos

| Repositório | Papel potencial | Decisão nesta linha |
|---|---|---|
| `stablyai/orca` | Orquestração de agentes, worktrees, revisão de diffs e execução local/remota | Referência de UX/orquestração; não entregar controle de terminal irrestrito ao agente. Exigir permissões por tarefa e revisão humana. |
| `Niko1221/Strata` | Inferência local com distribuição de carga entre GPU, RAM e SSD | Adaptador futuro de provedor local, condicionado a benchmark e detecção de hardware; não presumir compatibilidade ou desempenho. |
| `magnitudedev/magnitude` | Inferência local multiplataforma e otimização de modelos | Candidato a backend local alternativo; comparar latência, memória, formatos e API antes de escolher um padrão. |
| `zemul/wifi-optimizer` | Diagnóstico e otimização de Wi-Fi | Só diagnóstico local e leitura por padrão; qualquer alteração de rede deve ser explicitamente autorizada, reversível e registrada. |
| `KevinB2212/wifi-radar` | Detecção de movimento por variações de sinal Wi-Fi | Não integrar vigilância ou inferência de presença de pessoas. Pode ser citado apenas como referência de pesquisa de sinais, sem coleta ambiental. |
| `runpod/runpod-plugins-official` | Skills/MCP para infraestrutura GPU remota | Adaptador futuro opt-in, com cotação, limite de gasto, aprovação humana, isolamento e descarte de dados. Nenhum pod é criado nesta versão. |
| `harry0703/MoneyPrinterTurbo` | Pipeline de vídeo a partir de texto | Referência para pipeline audiovisual; manter atribuição, direitos de mídia, revisão de conteúdo e publicação manual. Não automatizar postagem. |
| `opentoonz/opentoonz` | Animação 2D | Integração futura por exportação/importação de sequências e projeto; verificar licenças de bibliotecas e assets de terceiros. |
| `freemocap/freemocap` | Captura de movimento para pesquisa/educação | Adaptador futuro para arquivos de movimento consentidos; atenção à licença AGPL-3.0 e à privacidade biométrica. |
| `NatronGitHub/Natron` | Composição audiovisual baseada em nós | Integração futura por sequência de imagens e composição; revisar GPL e licenças dos componentes distribuídos. |
| `criptogus/juridico-open` | Legislação brasileira versionada e pesquisa jurídica com fontes | Candidato a corpus local com proveniência; nunca afirmar cobertura ou vigência total, validar texto em fonte oficial e não substituir profissional habilitado. |
| `morluto/rea` | Engenharia reversa assistida por agente | Não executar análise de binários ou engenharia reversa automatizada; limitar eventual uso futuro a documentação e inspeção de software próprio/autorizado. |

## Licenças e conformidade
- Orca: MIT; Strata: MIT; Magnitude: Apache-2.0; RunPod plugin: confirmar licença/termos por componente e serviço antes de redistribuir.
- OpenToonz: BSD-3-Clause, com licenças adicionais em diretórios de terceiros.
- FreeMoCap: AGPL-3.0; Natron: GPL-2.0-or-later para código-fonte, pacotes binários podem incluir componentes GPL-3.0/LGPL/Apache.
- MoneyPrinterTurbo e Jurídico Open indicam MIT; verificar conteúdo, modelos e mídia separadamente.
- REA indica MIT; licença permissiva não autoriza acesso a sistemas ou dados de terceiros.

## Segurança operacional
- Agentes não recebem shell irrestrito, credenciais, tokens ou acesso geral à rede.
- Diagnóstico Wi-Fi permanece somente leitura por padrão; alterações exigem autorização específica, registro e plano de reversão.
- Captura de movimento requer consentimento de todas as pessoas envolvidas e processamento local por padrão.
- Serviços GPU remotos devem exigir consentimento explícito, orçamento máximo e política de retenção.
- Pesquisa jurídica deve preservar URL, data de consulta, versão do texto e ressalva de que OCR/conversão podem conter erros.
