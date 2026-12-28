# Avaliação técnica: THUSI-Lab/GameScaling

Repositório: https://github.com/THUSI-Lab/GameScaling  
Modelo/pesos: https://huggingface.co/THUSI-Lab/GameScaling

## Parecer

**Recomendação: adotar como referência de pesquisa e prototipagem em jogos não violentos, não como controlador irrestrito do computador.**

O projeto é tecnicamente interessante porque usa um modelo visão-linguagem treinado para receber quadros do jogo e histórico curto de ações, devolvendo blocos temporais de comandos. O cliente expõe uma API compatível com vLLM, prompt de jogo, parser de ações, exemplo e testes offline. Isso fornece um padrão útil para separar percepção, política e execução.

## Pontos fortes

- Ciclo fechado de observação e ação, com histórico de quadros e ações.
- Cliente de inferência relativamente separado do servidor de modelo.
- Parser dedicado e testes offline.
- Checkpoints em tamanhos distintos; o catálogo inclui variantes de 0.8B, 2B, 9B e 27B.
- Avaliação documentada em Minecraft/OpenHA, ViZDoom, OmniGameArena e GameWorld.

## Limitações práticas

- O repositório principal não inclui pesos do modelo nem código de treinamento; os checkpoints ficam no Hugging Face.
- O harness de avaliação depende de ambientes e ativos externos.
- A documentação de avaliação descreve infraestrutura de referência muito alta (nó com 8 GPUs NVIDIA, 96 núcleos de CPU e 512 GB de RAM), portanto não é um pacote plug-and-play para um PC comum.
- O projeto fornece uma política de ações de teclado/mouse; conectá-la diretamente ao desktop daria poderes excessivos e exigiria uma camada forte de permissões.
- Resultados de benchmarks têm protocolos e limitações próprios; não devem ser generalizados para qualquer jogo.

## Integração proposta no JARVIS

1. Começar com jogos próprios, offline, de lógica, plataforma simples ou ambientes de simulação não violentos.
2. Manter captura de tela sob demanda e janela-alvo explicitamente selecionada.
3. Executar ações em ambiente isolado, com limites de tempo e teclas permitidas.
4. Não conectar o agente a jogos competitivos, compras, chats públicos ou contas de terceiros.
5. Medir latência, taxa de ações inválidas, conclusão de tarefas e uso de GPU antes de considerar modelos maiores.

## Decisão

A arquitetura de GameScaling é uma boa referência para um futuro módulo `GameLab`, mas a versão atual do JARVIS mantém somente testes de teclado supervisionados. Não copiamos nem ativamos rotinas de combate, mira ou disparo presentes em alguns exemplos/ambientes do ecossistema. O uso inicial deve se limitar a tarefas benignas e ambientes autorizados.

## Fontes consultadas em 21/12/2026

- README do repositório e descrição do cliente de inferência.
- `gamescaling/policy.py`, `gamescaling/action.py`, `gamescaling/prompt.py` e `tests/test_core.py`.
- `evaluation/README.md`, com ambientes, protocolos e requisitos de hardware.
