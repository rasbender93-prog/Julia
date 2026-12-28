# JARVIS 6.8.1

- Corrigido armazenamento persistente em `%LOCALAPPDATA%\JARVIS` para builds congelados do Windows.
- Configuração `.env` e banco SQLite permanecem fora do bundle temporário do PyInstaller.
- Adicionado log local em `jarvis.log` para diagnóstico sem janela de console.
- Ajustado perfil de conversa para português brasileiro mais natural, contextual e conciso, sem antropomorfismo.
- Build Windows reforçado com verificação explícita de falhas de dependências, PyInstaller e Inno Setup.
- Dados do usuário preservados ao desinstalar.
