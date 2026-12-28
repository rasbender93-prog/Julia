# JARVIS 6.0

## Instalação simplificada
- Assistente PowerShell de instalação para Windows, com ambiente virtual isolado.
- Geração local de token aleatório na primeira instalação, sem exibi-lo no terminal.
- Atalho opcional na Área de Trabalho.
- Inicialização padrão em loopback (127.0.0.1).
- Acesso pela rede local separado, com confirmação digitada; nenhuma regra de firewall é criada.
- Guia específico para Android/PWA esclarecendo requisitos HTTPS e a diferença entre PWA e APK.
- Identidade da aplicação, manifesto e cache atualizados para 6.0.

## Limitações
- O instalador requer Python 3.11+ já instalado e conexão à internet para dependências.
- Não gera instalador MSI/EXE nem APK nativo.
- PWA exige origem segura HTTPS ou localhost; o ZIP não configura domínio, certificado ou VPN.
- O instalador não altera firewall, roteador, VPN, serviços de inicialização ou políticas do Windows.
