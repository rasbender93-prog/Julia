# JARVIS 6.1 — Guia rápido de instalação

## Windows: instalador gráfico

O release de Windows contém `JARVIS-Setup-6.1.0.exe`. Execute como usuário normal; não use “Executar como administrador”. O instalador coloca o aplicativo em `%LOCALAPPDATA%\\Programs\\JARVIS`, cria atalhos e não configura firewall, roteador, VPN ou inicialização automática. O servidor desktop escuta somente em `127.0.0.1`.

Se o instalador ainda não estiver disponível no pacote que você recebeu, use o método fonte: extraia o ZIP, instale Python 3.11+, execute `Instalar-JARVIS.bat` e depois `Iniciar-JARVIS.bat`.

## Android: APK

O release CI disponibiliza `app-debug.apk` para teste. Instale apenas APK obtido do artefato oficial do projeto. O Android pode pedir autorização pontual para instalar apps dessa fonte; não habilite fontes desconhecidas globalmente. Após instalar, abra JARVIS e informe o endereço HTTPS válido do servidor. O cliente é uma interface; não contém nem hospeda o núcleo JARVIS.

O APK debug é para testes. A distribuição estável requer AAB/APK assinado com chave de publicação controlada pelo responsável. Não compartilhe a chave nem a senha de assinatura.

## PWA alternativa

Abra a URL HTTPS do servidor no Chrome e escolha Instalar app / Adicionar à tela inicial. O serviço do JARVIS precisa estar ativo para as operações de API.

## Requisitos e limites
- Windows instalador: Windows 10/11 64-bit, permissões normais de usuário; o primeiro build/instalação de dependências pode exigir internet.
- Android: Android 8.0+ (API 26), internet e servidor HTTPS acessível.
- Não é criado servidor na nuvem, conta paga, regra de firewall, port-forwarding ou configuração de VPN.
- Não use endereço HTTP em rede pública. Certificados inválidos são recusados pelo cliente Android.
