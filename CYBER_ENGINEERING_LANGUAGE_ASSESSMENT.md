# JARVIS 3.3 — avaliação e integração de cibersegurança, engenharia e linguagem

## Repositórios analisados

### Universidade-Livre/ciencia-da-computacao

A especialização de cibersegurança organiza fundamentos, criptografia, segurança de aplicações, SAST/DAST/IAST, SIEM, forense digital e LGPD. Foi incorporada como trilha temática de aprendizagem, sem copiar o material didático.

### AFilipe-IT/CyberSecurity

O portfólio reúne análise de pacotes, firewall, Wireshark, IDS/IPS e um projeto de detecção com aprendizado de máquina. O projeto IPS descrito no repositório inclui captura em tempo real, geração de tráfego de teste e bloqueio automático por regras de firewall. O JARVIS não replica bloqueio automático nem geração de tráfego malicioso: a evolução proposta é análise passiva de dados sintéticos/PCAP autorizados, alertas explicáveis e contenção sempre sujeita a revisão humana.

## Implementado em 3.3

- Catálogo defensivo de estudos, com os dois repositórios como fontes.
- Inventário declarativo das dependências do próprio JARVIS; não instala, não acessa a rede e não afirma que detectou CVEs.
- Agentes especializados em engenharia mecânica, engenharia elétrica e CAD/impressão 3D.
- Brief de projeto multidisciplinar com etapas de requisitos, conceito, cálculo preliminar, simulação, revisão e protótipo supervisionado.
- Simulador ideal de divisor resistivo limitado a 0–24 V.
- Gerador paramétrico de código OpenSCAD para uma caixa genérica não estrutural. O código-fonte é apresentado para revisão; não gera STL nem envia nada à impressora.
- Preferência de linguagem versionada (acolhedora, equilibrada ou técnica), armazenada localmente.
- Revisão de linguagem marcada a cada 30 dias. A revisão não altera preferências sem consentimento.
- Inclusão dos dois repositórios de cibersegurança e dos três orquestradores anteriores na revisão semanal de repositórios.

## Limites deliberados

- Cibersegurança: apenas sistemas próprios ou ambientes autorizados; sem exploração de terceiros, evasão, persistência, coleta de credenciais ou bloqueio automático.
- Engenharia elétrica: cálculos conceituais de baixa tensão; nada de instruções de ligação à rede elétrica.
- Engenharia mecânica: nesta versão, catálogo, requisitos e planejamento; cálculos mecânicos avançados e simulação FEM ficam para uma etapa posterior com hipóteses e limites explícitos.
- CAD: protótipo simples em OpenSCAD; ainda não há integração direta com FreeCAD, Blender, fatiadores, exportação STL/STEP ou controle de impressora.
- Fabricação: nenhum modelo é certificado. Peças estruturais, de suporte, segurança ou uso crítico exigem profissional habilitado e validação apropriada.
- Linguagem: a versão e o perfil são locais e controlados pelo usuário. A atualização periódica é uma revisão sugerida, não uma mudança autônoma do modelo remoto.

## Próximas etapas recomendadas

1. Criar pipeline de análise de dependências em CI com lockfile e relatório SBOM.
2. Adicionar ingestão offline de PCAP/datasets sintéticos e painel de alertas, sem ações de bloqueio.
3. Adicionar fluxo de requisitos mecânicos e simulação numérica em ambiente de teste.
4. Integrar FreeCAD/OpenSCAD de modo opcional e gerar exportações revisáveis; validar malha antes de qualquer impressão.
5. Criar pacote de avaliação de conversação (clareza, respeito, adequação de tom e consistência), sem armazenar dados sensíveis desnecessários.
6. Implementar agentes externos somente depois de sandbox por tarefa, limites de permissões e revisão de diffs.
