# JARVIS 5.2 — Rede privada com OpenVPN

## Objetivo
Integrar o OpenVPN como transporte privado opcional entre o computador matriz e dispositivos JARVIS autorizados, sem expor a API diretamente à internet.

## O que esta versão implementa
- Catálogo do OpenVPN Community e descoberta local do executável.
- Leitura da versão instalada sem iniciar túneis.
- Painel PWA de estado da integração.
- Inspeção em memória de perfis `.ovpn`, identificando endpoints e diretivas sensíveis.
- Categoria de consentimento `vpn_access`, separada para futuras ações de instalação, matrícula de dispositivo, inicialização de túnel e mudanças de rede.
- Rotas autenticadas: `GET /api/v4/vpn/status` e `POST /api/v4/vpn/profiles/inspect`.

## Limites de segurança desta etapa
O JARVIS 5.2 não instala o OpenVPN, não gera nem guarda chaves/certificados, não importa perfis para o sistema, não inicia serviços, não altera firewall, NAT, rotas ou DNS e não abre portas no roteador. A aprovação de consentimento é apenas um registro; não executa a ação.

Não cole chaves privadas, certificados, senhas ou perfis reais no painel. A inspeção é destinada a um perfil de teste sem material secreto. O resultado não ecoa o conteúdo do perfil.

## Arquitetura planejada
1. Computador matriz: servidor JARVIS e servidor OpenVPN sob controle local.
2. Dispositivos: um perfil e uma identidade criptográfica exclusivos por dispositivo.
3. Acesso: somente à sub-rede/serviços JARVIS necessários; sem encaminhamento de todo o tráfego por padrão.
4. Revogação: remover a identidade de um dispositivo perdido/retirado, sem reutilizar certificados compartilhados.
5. Administração: interface de gerenciamento OpenVPN restrita a socket local ou localhost, nunca exposta à rede pública.
6. API JARVIS: HTTPS permanece obrigatório; a VPN não substitui autenticação da aplicação.

## Próxima etapa necessária
Antes de provisionar a VPN real, é necessário definir onde ficará o servidor e qual o endereço público/privado de acesso. A escolha entre computador Windows matriz e servidor remoto altera a topologia, DNS, disponibilidade e regras de rede. Nenhuma mudança de rede será aplicada automaticamente.

## Fonte upstream
- Repositório: https://github.com/OpenVPN/openvpn
- Documentação de configuração: https://openvpn.net/community-docs/creating-configuration-files-for-server-and-clients/
- Interface de gerenciamento: https://openvpn.net/community-docs/management-interface/
- O upstream descreve o daemon OpenVPN como software livre sob GPLv2. Esta integração é um adaptador de controle/inspeção e não incorpora o código-fonte do daemon.
