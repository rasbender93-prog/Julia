# JARVIS 5.9 — Instalação no Android

## Antes de começar: o que é o ZIP

`JARVIS_5_9_Recovery_PWA.zip` é o pacote do projeto (código-fonte e servidor), **não é um APK**. Não se instala tocando no ZIP e não se deve usar um instalador APK de terceiros. O JARVIS é acessado pelo navegador como PWA depois que o servidor estiver executando em algum computador/servidor.

Como ainda não há equipamento servidor permanente, o pacote sozinho não deixa o JARVIS disponível no Android. Primeiro é necessário executar o servidor em um computador que esteja ligado. Se o computador desligar, o acesso pela rede local deixa de funcionar. Acesso fora de casa dependerá de um servidor permanente e VPN/HTTPS configurados posteriormente.

## A. Preparar o servidor no Windows

1. Baixe o ZIP no Windows e extraia para uma pasta, por exemplo `C:\JARVIS`.
2. Instale Python 3.11 ou superior, se ainda não estiver instalado.
3. Abra a pasta extraída e execute `run_windows.bat` (ou siga o README se a política do Windows impedir o script).
4. Configure o token administrativo conforme o `.env.example`/README. Não compartilhe esse token nem o coloque em capturas de tela.
5. Mantenha o computador e o servidor ligados durante o uso.
6. Para primeiro teste, use `http://127.0.0.1:8765` no próprio computador.

## B. Abrir no Android na mesma rede Wi-Fi

1. Conecte o Android e o computador à mesma rede Wi-Fi.
2. Descubra o endereço IP local do computador nas configurações de rede do Windows (por exemplo, `192.168.x.x`).
3. Use no Chrome Android `http://IP-DO-COMPUTADOR:8765` somente para teste em rede local confiável. Não encaminhe a porta 8765 no roteador nem exponha esse endereço à internet.
4. Para instalação PWA, o navegador exige contexto seguro: HTTPS válido ou localhost. Um endereço HTTP com IP local normalmente permite apenas teste no navegador, não instalação PWA confiável. Configure HTTPS privado corretamente antes de instalar; não ignore avisos de certificado.

## C. Instalar a PWA no Chrome Android

Com o JARVIS servido por HTTPS válido:

1. Abra o endereço HTTPS do JARVIS no Chrome.
2. Abra o menu de três pontos.
3. Toque em **Instalar app** ou **Adicionar à tela inicial** (o texto varia conforme versão do Chrome e estado da PWA).
4. Confirme a instalação.
5. O ícone JARVIS aparecerá na tela inicial ou na lista de aplicativos. Abra-o por esse ícone.

A instalação PWA cria um atalho/app web; não instala um APK nativo. O service worker armazena apenas o shell estático. Chat, sincronização e operações de servidor precisam de conexão com o servidor.

## D. Situação atual e segurança

- Não há servidor remoto permanente implantado.
- Não há VPN OpenVPN configurada ou ativa.
- Não existe sincronização automática em segundo plano entre aparelhos ainda.
- Não abra a porta 8765 para a internet, não configure port forwarding e não desative o firewall.
- Não compartilhe token administrativo, token de sessão, certificados ou arquivos `.ovpn` privados.
- A instalação PWA não contorna a necessidade de servidor ligado.

## Solução de problemas

- **Página não abre:** confirme que o servidor está executando e que os dois dispositivos estão na mesma Wi-Fi.
- **Acesso local funciona, instalação não aparece:** verifique se o endereço usa HTTPS válido, se o manifest e service worker estão disponíveis e se o navegador oferece instalação.
- **Aplicativo abre, mas dados não carregam offline:** esperado; apenas o shell estático é armazenado em cache.
- **Acesso externo não funciona:** esperado nesta etapa; requer nó permanente, domínio/HTTPS e VPN/rede privada devidamente implantados.
