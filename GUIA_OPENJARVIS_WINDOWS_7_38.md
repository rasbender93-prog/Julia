# OpenJarvis + JARVIS/Julia 7.38 — Windows

## Arquitetura

- **OpenJarvis**: motor local de inferência/agentes, instalado e atualizado separadamente conforme a distribuição oficial.
- **JARVIS 7.38**: memória operacional, módulos de engenharia, autenticação, interface Julia e ponte de integração.
- **Android**: cliente HTTPS/PWA ou projeto Capacitor já presente em `android-client/`; o Windows permanece como host principal.

A ponte desta versão chama apenas `jarvis ask --agent orchestrator <mensagem>` por `subprocess` com `shell=False`, timeout de 90 s e limite de entrada. Não expõe shell, execução de código, ferramentas arbitrárias nem acesso aos agentes privilegiados do OpenJarvis.

## Instalação recomendada

1. Instale/atualize o OpenJarvis no Windows seguindo a documentação oficial e revise o script PowerShell antes de executá-lo:
   https://open-jarvis.github.io/OpenJarvis/getting-started/install/
2. Abra PowerShell e verifique `jarvis --version` e `jarvis doctor`.
3. Instale JARVIS 7.38 com `Instalar-JARVIS.bat` e inicie com `Iniciar-JARVIS.bat`.
4. Abra a interface local e confira `GET /api/v738/openjarvis/status` (autenticação JARVIS necessária).
5. Se o executável não estiver no PATH, defina `JARVIS_OPENJARVIS_EXE` para o caminho completo do executável `jarvis.exe` antes de iniciar o servidor.

Não há instalador combinado nem binário assinado produzido por este pacote. A instalação do OpenJarvis é independente; JARVIS não baixa nem executa instaladores de terceiros silenciosamente.

## Android

- Use o cliente `android-client/` existente ou a PWA no navegador.
- Para parear, o servidor deve estar publicado por HTTPS com certificado válido. A rota existente `/api/v4/devices/pairing-qr` exige HTTPS e cria um código de uso único com expiração curta; `/api/v4/devices/pair` resgata o código e devolve um token de sessão.
- O token deve ficar no armazenamento seguro do cliente; não o inclua em URLs, QR Codes persistentes, logs ou capturas.
- A sessão móvel usa os endpoints restritos `/api/v4/device-session/*`; revogação pode ser feita por dispositivo.
- Para acesso fora da rede local, configure uma VPN privada ou proxy HTTPS administrado pelo usuário. Não exponha diretamente a porta do servidor à Internet.

## Capacidades e limites móveis

`GET /api/v738/mobile/capabilities` publica o manifesto de capacidades. A integração é deliberadamente explícita: chat autenticado, estado de tarefas, troca manual de arquivos e sincronização cifrada. Não há escuta contínua, captura silenciosa de tela, leitura automática de SMS/chamadas/contatos nem controle irrestrito de outros aplicativos Android. Abrir um app ou executar uma ação no telefone deve ocorrer por escolha do usuário no próprio Android.

## Verificação

- `GET /api/v738/openjarvis/status`: detecta CLI e versão.
- `POST /api/v738/openjarvis/ask`: encaminha uma mensagem ao agente conversacional `orchestrator`.
- `GET /api/v738/mobile/capabilities`: lista recursos móveis e restrições.

O sucesso dos testes locais não substitui a validação no Windows real, no Android Studio, nem o teste de rede HTTPS entre dispositivos.
