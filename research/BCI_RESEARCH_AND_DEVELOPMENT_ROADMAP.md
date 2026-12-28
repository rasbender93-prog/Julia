# JARVIS — Plano de pesquisa e desenvolvimento de interface cérebro-computador (BCI)

**Versão:** 1.0 — 27/12/2026  
**Escopo:** pesquisa, arquitetura de software e prototipagem conceitual. Não é dispositivo médico nem instrução de montagem de hardware ligado ao corpo.

## 1. Objetivo e limites

Investigar uma interface cérebro-computador não invasiva que possa, no futuro, permitir seleção simples de comandos no JARVIS e receber retorno do sistema. O plano começa com pesquisa e simulação de dados públicos/sintéticos. Qualquer teste humano, aquisição de sinais fisiológicos ou uso de equipamento EEG deve ocorrer apenas com dispositivo comercial apropriado, supervisão adulta e orientação de instituição/profissional qualificado. Não construir eletrodos, amplificadores ou circuitos elétricos conectados ao corpo; não usar estimulação elétrica, magnética, ultrassônica ou outra forma de neuromodulação.

## 2. O que a literatura indica

- EEG é a opção não invasiva mais portátil e com maior maturidade prática, mas tem resolução espacial limitada, artefatos e variação entre pessoas e sessões.
- fNIRS mede alterações hemodinâmicas, pode complementar EEG em pesquisa, mas responde mais lentamente e costuma exigir equipamento mais complexo.
- Paradigmas estudados incluem P300, SSVEP e imagética motora. A seleção deve ser baseada em evidência, conforto, acessibilidade e carga cognitiva; não se presume que o usuário consiga controlar qualquer sistema apenas por “pensar”.
- Sistemas de comunicação com LLM podem apoiar sugestão de palavras, correção e expansão de intenções, mas a IA não deve converter uma estimativa neural incerta em ação irreversível.
- A saída ao usuário pode ser entregue por canais convencionais — tela, texto, voz ou vibração/háptica de baixa intensidade em periférico comercial. Este projeto não contempla transmitir conteúdo diretamente ao cérebro nem estimulação neural.

## 3. Arquitetura-alvo (conceitual)

1. **Aquisição:** dispositivo EEG comercial não invasivo, com API/SDK documentada; nenhum hardware caseiro conectado ao corpo.
2. **Transporte:** fluxo local, autenticado e criptografado; sem upload por padrão.
3. **Qualidade do sinal:** detecção de perda de contato, movimento e ruído; recusa de operar quando a qualidade estiver abaixo do limite.
4. **Decodificação:** primeiro modelos de referência e datasets públicos; depois avaliação offline. Não interpretar pensamentos, emoções, intenção privada ou diagnóstico.
5. **Camada de intenção:** converter apenas classes discretas de baixa consequência (ex.: próximo/anterior/selecionar) e exigir confirmação visual/sonora.
6. **JARVIS:** adaptador independente, desligado por padrão, com interruptor físico/lógico de parada e trilha de auditoria.
7. **Feedback:** tela, texto, voz e periférico háptico comercial; sem estimulação neural.

## 4. Plano por fases

### Fase A — revisão de literatura e requisitos
- Mapear EEG, fNIRS, P300, SSVEP e imagética motora.
- Comparar validade externa, precisão, latência, carga de treino, conforto, custo total e requisitos de manutenção.
- Definir casos de uso simples e acessíveis; documentar o que o sistema não pode inferir.
- Entregável: matriz de evidências e requisitos.

### Fase B — simulação sem pessoas
- Criar fluxo de dados sintéticos e reprodutíveis.
- Testar filtros, extração de características, classificação, calibração e rejeição de baixa confiança.
- Medir falsos positivos, falsos negativos, latência e estabilidade entre sessões simuladas.
- Entregável: benchmark offline sem dados biométricos reais.

### Fase C — interoperabilidade de software
- Avaliar formatos e protocolos abertos de streaming científico, mantendo o adaptador separado do núcleo.
- Criar interface de plugin com estado `disabled` por padrão.
- Não conectar periféricos até revisão de segurança e consentimento.

### Fase D — avaliação de hardware comercial
- Apenas levantamento documental de dispositivos EEG não invasivos comerciais, documentação, SDK, política de dados, compatibilidade Windows, disponibilidade no Brasil e classificação/regulação aplicável.
- Não comprar nem testar hardware sem aprovação do responsável e revisão especializada.
- Nenhum implante, procedimento invasivo ou estimulação.

### Fase E — protótipo supervisionado
- Somente após revisão ética e de segurança apropriada.
- Comandos de baixa consequência; confirmação antes de executar; nunca controlar veículos, máquinas, robôs físicos ou sistemas críticos.
- Saídas exclusivamente por interface convencional.

## 5. Critérios de aceitação

- Dados ficam locais por padrão e são apagáveis/exportáveis pelo usuário.
- Consentimento específico por sessão; nenhum monitoramento contínuo.
- A interface mostra qualidade do sinal, confiança e estado de pausa.
- O sistema pode recusar uma classificação e pedir outro método de entrada.
- Nenhuma ação externa é executada apenas por um sinal neural ambíguo.
- Testes reportam resultados negativos e limitações, não apenas acurácia média.

## 6. Cadência de atualização

Revisão trimestral da literatura, padrões, interoperabilidade e documentação dos fabricantes. Cada revisão deve registrar data de busca, bases consultadas, critérios de inclusão, estudos novos, riscos, mudanças propostas e decisão humana de aceitar ou rejeitar alterações. Não instalar firmware, modelos ou drivers automaticamente.

## 7. Fontes iniciais consultadas

- Frontiers in Human Neuroscience (2026), *Brain computer interface: an update for the clinicians*: modalidades, desafios de generalização, variabilidade entre sessões, treino e privacidade neural. https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2026.1777024/full
- Trends in Neurosciences (2026), *A holistic perspective on noninvasive brain–computer interfaces*: avanços e limites dos sistemas não invasivos. https://doi.org/10.1016/j.tins.2026.04.009
- IEEE Brain, Standards: iniciativas de padronização para BCI/EEG e uso responsável de dados. https://brain.ieee.org/resources/standards/
- UNESCO, *Recommendation on the Ethics of Neurotechnology*: direitos, privacidade e governança. https://www.unesco.org/en/legal-affairs/recommendation-ethics-neurotechnology
- FDA, *Regulatory Considerations for BCI Devices*: segurança, confiabilidade de eletrodos e avaliação de risco. https://www.fda.gov/media/116776/download

## 8. Decisão técnica para JARVIS

A primeira implementação será somente um **BCI Research Sandbox** com dados sintéticos e interfaces de plugin. A seleção de hardware fica pendente de avaliação documental e autorização do responsável. A transmissão de respostas diretamente ao cérebro está fora do escopo; o projeto utilizará tela, áudio e feedback háptico convencional.
