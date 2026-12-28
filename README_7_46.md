# JARVIS 7.46 — execução supervisionada concorrente

## Alteração principal
O consumo da aprovação de etapa agora é atômico: o executor muda `awaiting_approval` para `running` por meio de um `UPDATE` condicional antes de iniciar a ferramenta. Duas requisições concorrentes não podem consumir o mesmo `approval_id`.

## Recuperação
Uma etapa em falha pode ser retomada. A retomada gera um novo `approval_id`, limpa a mensagem de erro anterior e volta a exigir autorização explícita.

## Validação executada
- Suíte Python completa: 378 testes aprovados no ambiente de desenvolvimento.
- O teste de replay confirma que uma aprovação já consumida não pode ser reutilizada.
- O teste de retomada confirma a rotação do identificador de aprovação.

## Limites ainda não validados
- Build Android/Gradle e teste em aparelho físico.
- Execução do Blender, exportação/reimportação GLB e validação visual do rig.
- Encoder SentenceTransformers com pesos locais reais.
