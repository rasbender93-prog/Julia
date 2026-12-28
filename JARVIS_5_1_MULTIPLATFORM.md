# JARVIS 5.1 — Multiplataforma

## Disponibilidade por dispositivo

| Plataforma | Forma de uso na 5.1 | Observação |
|---|---|---|
| Android | PWA instalável em Chrome/Edge compatível | Ícone na tela inicial, janela standalone e layout celular. |
| Tablet Android | Mesma PWA | Layout de duas colunas em larguras adequadas; toque, teclado e orientação paisagem. |
| iPad | PWA pelo Safari | Compartilhar → Adicionar à Tela de Início; algumas funções de instalação diferem do Android. |
| Windows 10/11 | PWA instalável no Edge/Chrome | Abre em janela própria; continua usando o servidor JARVIS. |
| Windows desktop | Navegador | Continua disponível sem instalar. |

## Arquitetura recomendada

- **Computador matriz Windows:** executa FastAPI, banco local, modelos locais e integrações autorizadas.
- **Android/tablet/Windows cliente:** interface PWA, sem replicar chaves de API ou banco de dados.
- **Acesso na mesma rede:** usar IP privado do computador matriz e token.
- **Acesso remoto:** VPN privada (por exemplo, Tailscale ou WireGuard) e HTTPS. Não expor diretamente a porta da API à internet.
- **Offline:** o shell e os arquivos estáticos podem abrir do cache; chat, sincronização e funções do servidor precisam de conexão.

## Instalação inicial no Android

1. Inicie o JARVIS no computador Windows com `run_windows.ps1` ou `run_windows.bat`.
2. Conecte celular e computador à mesma rede Wi-Fi.
3. Descubra o IPv4 privado do computador com `ipconfig`.
4. No Chrome Android, abra `http://IP_PRIVADO:8765` para uso na rede local.
5. Para instalação PWA confiável, disponibilize o servidor via HTTPS privado (VPN/reverse proxy com certificado válido); service workers e instalação exigem contexto seguro, exceto localhost.
6. No Chrome, abra o menu e escolha **Instalar app** ou **Adicionar à tela inicial**.
7. Informe o endereço do servidor e token configurado no `.env`. O token fica na sessão do navegador; não o compartilhe.

## Instalação no Windows

1. Abra o endereço HTTPS do JARVIS no Edge ou Chrome.
2. Use o ícone de instalação na barra de endereço ou menu → **Instalar JARVIS**.
3. O aplicativo abre em janela própria e pode ser fixado na barra de tarefas.
4. O servidor pode continuar no mesmo PC ou em outro computador confiável.

## Limites desta versão

A 5.1 é uma PWA responsiva; não é ainda um APK/AAB Android nem um instalador MSI/EXE Windows. Recursos que exigem hardware local do computador matriz (captura de tela, abertura de programas, GPU e arquivos) são executados no servidor e não no celular. A experiência PWA no iOS/iPadOS possui limitações próprias do navegador.

## Segurança e privacidade

- Não use HTTP em redes públicas.
- Não faça port-forwarding da porta 8765.
- Prefira VPN privada com HTTPS para acesso fora de casa.
- Use token longo, único e não reutilizado.
- O service worker armazena somente o shell estático; chamadas `/api/` não são armazenadas em cache.
