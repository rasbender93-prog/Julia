# JARVIS 7.46 — consumo atômico de aprovações

- Corrigida a janela de corrida no executor supervisionado: a aprovação de etapa é consumida por atualização SQL condicional antes da execução.
- Estado `running` passa a representar explicitamente uma etapa cujo ticket foi consumido.
- Requisições repetidas ou concorrentes com o mesmo `approval_id` são rejeitadas.
- Mantida a retomada segura: nova tentativa exige novo ticket de aprovação.
- Adicionado teste para rotação do ticket na retomada.
- Versão atualizada para 7.46.0.

Validação: 378 testes Python aprovados no ambiente de desenvolvimento. Android, Blender e encoder neural com pesos reais permanecem pendentes de validação nos ambientes correspondentes.
