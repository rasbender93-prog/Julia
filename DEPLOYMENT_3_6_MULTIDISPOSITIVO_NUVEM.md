# JARVIS 3.6 — interface multiplataforma e nuvem

## O que mudou
- Interface responsiva para desktop, tablet e celular.
- PWA instalável em navegadores compatíveis; o shell visual pode abrir offline, mas recursos e dados exigem conexão ao servidor.
- Endereço do computador matriz configurável na tela inicial. O endereço é salvo no dispositivo; o token fica somente na sessão do navegador.
- Indicador de conectividade e painel que informa quais serviços locais/externos estão configurados.
- CORS opcional com allow-list de origens exatas; não aceita curingas.
- Planejamento cinematográfico agora gera cinco cenas com tempos, intenção narrativa, prompts de imagem/vídeo, direção de câmera e manifesto de assets 2D/3D/áudio.

## Topologia recomendada
1. Um computador matriz Windows executa FastAPI, Ollama (se utilizado), banco SQLite, arquivos e adaptadores locais.
2. Android, tablet e outros computadores acessam o mesmo servidor pela rede local ou por VPN privada.
3. Para acesso remoto, preferir Tailscale com HTTPS privado/Serve. Não abrir a porta 8765 diretamente no roteador nem publicar o painel na internet.
4. Se o frontend estiver em outra origem, preencher `JARVIS_ALLOWED_ORIGINS` com a origem exata do frontend, por exemplo `https://jarvis-ui.exemplo.com`. Deixe vazio para same-origin.
5. Defina `JARVIS_ACCESS_TOKEN` com segredo longo e aleatório; nunca coloque tokens ou chaves em links, no Git ou em arquivos compartilhados.

## Instalação como aplicativo
- Acesse o JARVIS por HTTPS (ou localhost para desenvolvimento).
- No Android/Chrome, use o menu do navegador e escolha instalar/adicionar à tela inicial quando a opção estiver disponível.
- No desktop, use a opção de instalação do navegador compatível.
- O service worker armazena apenas shell estático. Respostas `/api/`, token, histórico, imagens e arquivos não são colocados no cache offline.

## Nuvem e sincronização: limites desta versão
- A nuvem é acessada por conectores/provedores externos a partir do computador matriz (por exemplo, APIs de IA/mídia e Kaggle, quando configurados).
- O estado comum entre dispositivos vem de todos acessarem o mesmo servidor e o mesmo SQLite.
- Não há replicação multi-servidor, sincronização offline de dados, armazenamento S3/Drive, balanceamento, alta disponibilidade ou autenticação individual por usuário nesta versão.
- Não execute duas instâncias independentes esperando que o histórico se sincronize automaticamente.
- O painel informa essa limitação explicitamente.

## CORS e teste
`JARVIS_ALLOWED_ORIGINS` aceita origens separadas por `;`, sem caminhos, credenciais ou curingas. Após editar `.env`, reinicie o serviço. Para o uso mais simples e seguro, sirva a interface e a API pela mesma origem.

## Segurança operacional
- VPN privada + HTTPS é preferível a exposição pública.
- Atualize Windows, Python e dependências; faça backup protegido do SQLite e dos diretórios de projeto.
- Limite acesso ao computador matriz e ao arquivo `.env`.
- Revise cada envio para provedores de nuvem: prompt, imagem e outros dados podem sair do computador conforme o serviço escolhido.
