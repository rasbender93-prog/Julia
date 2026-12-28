# JARVIS 7.4 — Release integrada

Esta versão reúne as bases 7.0 a 7.4 numa única árvore de código. Leia `JARVIS_7_0_7_4_ROADMAP.md` para estado real e limitações.

## Instalação
Use `Instalar-JARVIS.bat` no Windows conforme `GUIA_INSTALACAO_6_1.md`. Recomenda-se fazer backup da pasta de dados e do arquivo `.env` antes de atualizar. Não sobrescreva nem descarte o banco de dados local.

## Verificação
```powershell
python -m pytest -q tests
python -m compileall -q jarvis
```

## Limites explícitos
- Os conectores de terceiros estão registrados, mas não autenticam nem chamam APIs remotas nesta versão.
- O laboratório BCI opera exclusivamente com dados sintéticos.
- A avaliação de hardware é documental.
- Voz, câmera e BCI física não são ativadas por este pacote.
- O pacote contém código-fonte; não contém APK/AAB ou EXE/instalador Windows compilado e validado.
