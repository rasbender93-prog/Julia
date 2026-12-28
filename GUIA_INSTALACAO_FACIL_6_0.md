# JARVIS 6.0 — instalação simples no Windows e Android

## Windows 10/11 (instalação guiada)
1. Instale Python 3.11 ou superior pelo site oficial https://www.python.org/downloads/windows/ . Marque **Add Python to PATH**.
2. Extraia o ZIP completo para uma pasta de usuário, por exemplo `Documentos\JARVIS` (não execute dentro do ZIP).
3. Dê duplo clique em `Instalar-JARVIS.bat`. O instalador cria ambiente Python isolado, instala dependências e gera um token local aleatório. Opcionalmente cria atalho na Área de Trabalho.
4. Dê duplo clique em `Iniciar-JARVIS.bat` e abra `http://127.0.0.1:8765`.
5. Para parar, feche a janela do servidor com Ctrl+C.

O modo padrão escuta somente no próprio computador. Não altera firewall, roteador, VPN, serviços de inicialização nem instala Python automaticamente. Não execute como administrador.

### Acesso pelo Android na mesma rede Wi-Fi
1. No Windows, use `Iniciar-JARVIS-Rede-Local.bat` e confirme digitando `SIM`. O servidor passará a escutar na rede local; isso não cria regra de firewall.
2. Descubra o IPv4 do computador com `ipconfig` (adaptador Wi-Fi) e no Chrome Android acesse `http://IP_DO_PC:8765`.
3. Se o firewall bloquear, não desative o firewall. A regra de entrada deve ser criada manualmente, apenas para TCP 8765, perfil **Privado**, e escopo limitado ao IP do celular/rede doméstica. Em redes públicas, não use esse modo.
4. Para instalação como PWA, a origem deve usar HTTPS válido (ou localhost). HTTP por IP local pode permitir teste no navegador, mas não garante a opção Instalar. Não exponha a porta à internet.

## Android — instalar como aplicativo (PWA)
O ZIP do projeto **não é APK**. Não há instalação direta tocando no ZIP. Primeiro o servidor precisa estar em execução e a interface precisa ser servida por uma origem HTTPS confiável.
1. Abra no Chrome Android o endereço HTTPS do JARVIS.
2. Abra o menu ⋮ e escolha **Instalar app** ou **Adicionar à tela inicial** (o texto varia conforme Chrome/Android).
3. Confirme. O ícone JARVIS aparecerá na tela inicial.
4. Se a opção não aparecer, verifique HTTPS válido, manifesto e service worker; use **Adicionar à tela inicial** como alternativa quando oferecida.

PWA é uma experiência instalável, não APK nativo. A aplicação depende do servidor para APIs, chat e tarefas; o cache offline cobre apenas a interface estática. Sem um servidor sempre ligado, o Android não consegue acessar o núcleo quando o PC está desligado.

## Segurança e custos
- A instalação não compra hospedagem, não cria contas, não gera cobranças e não altera a rede automaticamente.
- Não encaminhe a porta 8765 no roteador. Para acesso remoto futuro, implante VPN privada e HTTPS após configuração deliberada.
- Nunca compartilhe `.env` ou token. Se suspeitar de exposição, gere outro token.
- O primeiro `pip install` exige internet e pode baixar dependências.
