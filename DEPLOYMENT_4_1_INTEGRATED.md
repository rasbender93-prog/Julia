# Implantação — JARVIS 4.1 Integrado

## 1. Preservação e backup
Antes de substituir qualquer pasta, faça cópia integral do projeto atual e do
arquivo SQLite. Esta distribuição mantém os arquivos do JARVIS 3.7 e adiciona
a camada `jarvis/unified`; não migra nem apaga o banco.

## 2. Ambiente
Requer Python 3.11 ou 3.12 conforme o README original. No Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Configure `JARVIS_ACCESS_TOKEN` com segredo aleatório forte antes de iniciar.
Configure o endereço NOMAD/MiroFish apenas se esses serviços já estiverem
instalados e restritos à rede confiável.

## 3. Iniciar
```powershell
.\run_windows.bat
```
A interface original permanece. As rotas adicionais são `/api/v4/*` e usam
o mesmo Bearer token do JARVIS 3.7.

## 4. Verificação
```powershell
pytest -q
```
O pacote foi validado com 43 testes aprovados no ambiente de construção.
Recomenda-se repetir a suíte no Windows de destino antes de habilitar serviços
externos.

## 5. Integrações NOMAD e MiroFish
Defina `JARVIS_NOMAD_BASE_URL` e `JARVIS_MIROFISH_BASE_URL` em `.env`.
A rota `/api/v4/integrations` faz somente uma verificação HTTP da raiz.
Não executa RAG, não injeta dados no NOMAD e não inicia simulações no MiroFish.
Essas operações exigem validar a API da versão exata instalada, seus esquemas,
autenticação e limites. Não abrir as portas desses serviços à internet.

## 6. Próxima fase
- Confirmar APIs upstream e construir conectores versionados.
- Indexar fontes offline de NOMAD no pipeline RAG com proveniência.
- Habilitar simulações MiroFish com aprovação e isolamento.
- Conectar a configuração de avatar ao componente de renderização 3D e ao TTS.
