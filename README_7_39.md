# JARVIS 7.39

## Objetivo
Julia passa a ter sessões conversacionais persistentes e recuperáveis entre dispositivos que acessem o mesmo servidor JARVIS com autenticação válida.

## Instalação
1. Extraia o ZIP em uma pasta de trabalho.
2. Preserve o arquivo `.env` privado se já existir; não compartilhe tokens.
3. Instale dependências conforme `requirements.txt` e o guia Windows 7.38.
4. Configure `JARVIS_ACCESS_TOKEN` e a rede HTTPS antes de parear dispositivos.
5. Inicie pelo `Iniciar-JARVIS.bat` ou `run_windows.bat`.
6. Abra o workspace e crie uma sessão Julia.
7. No Android, abra o mesmo endereço HTTPS, autentique-se e selecione a sessão salva.

## Recursos
- Sessões e mensagens compartilhadas no banco SQLite local do servidor.
- Resumo contextual editável e salvo mediante confirmação explícita.
- Identificação do dispositivo que enviou cada mensagem.
- Resposta conversacional encaminhada ao OpenJarvis CLI pelo bridge fixo 7.38.
- Leitura de respostas por voz e ditado opcional no navegador.

## Limitações honestas
- A sessão compartilhada exige conectividade com o servidor matriz; não é sincronização offline/peer-to-peer.
- O Android utiliza a interface web/PWA e não recebe acesso genérico aos aplicativos instalados.
- Ditado depende do suporte do navegador e de permissão solicitada na ação do usuário; áudio não é armazenado pela JARVIS.
- A voz sintetizada usa recursos do navegador/dispositivo, não uma voz neural própria da Julia.
- OpenJarvis precisa estar instalado separadamente no Windows e configurado no PATH ou em `JARVIS_OPENJARVIS_EXE`.
- Não foram realizados testes em dispositivo Android físico nem no Windows real neste ambiente.
