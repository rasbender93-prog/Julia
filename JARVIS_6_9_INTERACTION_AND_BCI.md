# JARVIS 6.9 — Interação adaptativa, interoperabilidade e pesquisa BCI

## Personalidade contextual
O módulo `jarvis/conversation_adaptation.py` fornece sinais linguísticos conservadores para adaptar tom, profundidade e reconhecimento de possível ironia/sarcasmo. São hipóteses de baixa confiança, não leitura emocional. A resposta final continua dependente do contexto conversacional e do modelo configurado.

## Conversas com outras IAs
`jarvis/ai_conversation_bridge.py` começa com importação explícita de conversas exportadas pelo próprio usuário. Conectores por API só poderão ser habilitados após autorização, documentação oficial, revisão de escopos e controles de privacidade. Não acessa sessões, cookies, senhas ou histórico privado de outras plataformas em segundo plano.

## Interface cérebro-computador
Ver `research/BCI_RESEARCH_AND_DEVELOPMENT_ROADMAP.md`. O sandbox (`jarvis/bci_sandbox.py`) é sintético e desligado por padrão. Não há conexão de hardware, aquisição de EEG, estimulação neural ou comando autônomo. A saída planejada é convencional: tela, texto, áudio e periférico háptico comercial.

## Instalação simplificada
1. Instale Python 3.11 ou 3.12, 64 bits, em https://www.python.org/downloads/windows/ (marque Add Python to PATH).
2. Extraia o ZIP numa pasta do usuário.
3. Dê duplo clique em `Instalar-JARVIS.bat`.
4. Use o atalho criado na área de trabalho.

O instalador prepara o ambiente Python local e as dependências. A compilação de um instalador Windows `.exe` requer um runner Windows; este pacote contém o projeto e o script, não um `.exe` já compilado.
