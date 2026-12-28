# Gerar o instalador Windows do JARVIS

## Requisitos
- Windows 10/11 de 64 bits.
- Python 3.11 ou 3.12 (instalador oficial: https://www.python.org/downloads/windows/). Durante a instalação, marque **Add Python to PATH**.
- Inno Setup 6 (https://jrsoftware.org/isdl.php). Instale a edição padrão; o script procura `ISCC.exe` no caminho padrão.
- Internet apenas durante a primeira compilação para instalar dependências Python.

Não é necessário instalar PyInstaller manualmente: `build.ps1` instala-o em um ambiente virtual isolado do projeto.

## Compilação
1. Extraia o ZIP completo para uma pasta local, por exemplo `C:\JARVIS`.
2. Abra PowerShell nessa pasta.
3. Execute:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\packaging\windows\build.ps1
```

4. O instalador será criado em `dist-installer\JARVIS-Setup-6.8.0.exe`.

## Dados e diagnóstico
- Configuração, token local, histórico e memória ficam em `%LOCALAPPDATA%\JARVIS`.
- O log de inicialização fica em `%LOCALAPPDATA%\JARVIS\jarvis.log`.
- A desinstalação preserva os dados do usuário.
- O servidor escuta apenas em `127.0.0.1`; para conectar Android, configure separadamente um servidor HTTPS seguro.

## Modelo de IA
O instalador não inclui um modelo de linguagem. Para conversa local, instale Ollama em https://ollama.com/download/windows e baixe um modelo compatível (por exemplo, `ollama pull llama3.2`). Alternativamente, configure um provedor de IA suportado no arquivo `%LOCALAPPDATA%\JARVIS\.env`; chaves de API nunca devem ser colocadas no chat.

## Observação
A compilação final do `.exe` deve ocorrer no Windows. PyInstaller não gera executáveis Windows a partir deste ambiente Linux.
