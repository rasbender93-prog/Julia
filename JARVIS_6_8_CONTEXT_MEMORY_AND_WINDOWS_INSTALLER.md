# JARVIS 6.8 — Memória contextual e instalador Windows

## Memória contextual local

A 6.8 adiciona memória SQLite/FTS5 com três escopos: `project`, `preference` e `knowledge`. Uma proposta fica pendente e **não aparece na busca** até aprovação explícita. A busca só consulta itens aprovados. Cada item pode ser removido individualmente. O conteúdo não é enviado a serviços externos nem sincronizado automaticamente.

Endpoints autenticados (token JARVIS):
- `POST /api/v4/memory/proposals` — propor item para revisão.
- `GET /api/v4/memory?include_pending=false&limit=50` — listar itens.
- `POST /api/v4/memory/search` — busca FTS5 com filtro opcional de escopo.
- `POST /api/v4/memory/{id}/approve` — aprovar persistência e indexação.
- `DELETE /api/v4/memory/{id}` — remover item e índice.

## Instalador Windows

O pipeline `packaging/windows/build.ps1` cria o bundle com PyInstaller e empacota o instalador com Inno Setup. O instalador é por usuário (`PrivilegesRequired=lowest`) e não instala serviços, não abre portas e não configura inicialização automática. A compilação final do `.exe` deve ocorrer num runner Windows; um ambiente Linux não produz um instalador Windows confiável.

Para compilar em Windows 10/11 com Python 3.11+ e Inno Setup 6:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\packaging\windows\build.ps1
```

Saída esperada: `dist-installer/JARVIS-Setup-6.8.0.exe`.

O workflow GitHub Actions `windows-installer-6.8.yml` também executa testes e publica o instalador como artefato de workflow. Não há assinatura Authenticode nesta etapa; o Windows pode exibir aviso de editor desconhecido.
