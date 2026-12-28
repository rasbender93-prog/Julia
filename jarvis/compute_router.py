"""Policy-based compute placement advice; never dispatches jobs or uploads data."""
from __future__ import annotations

WORKLOADS={
 "chat_inference":{"label":"Inferência conversacional","local":True,"gpu_preferred":False,"cloud_options":["api_provider"],"data":"prompt/contexto"},
 "3d_reconstruction":{"label":"Reconstrução 3D","local":True,"gpu_preferred":True,"cloud_options":["kaggle_or_gpu_cloud"],"data":"imagem de entrada e parâmetros"},
 "video_generation":{"label":"Geração de vídeo","local":False,"gpu_preferred":True,"cloud_options":["media_provider"],"data":"prompt e parâmetros; mídia de referência somente se enviada explicitamente"},
 "test_suite":{"label":"Testes automatizados","local":True,"gpu_preferred":False,"cloud_options":["kaggle_or_ci"],"data":"código e logs do projeto"},
 "batch_research":{"label":"Pesquisa em lote","local":True,"gpu_preferred":False,"cloud_options":["api_provider"],"data":"consultas e fontes selecionadas"},
}

def recommend(workload:str, privacy:str="restricted", gpu_available:bool=False, ram_gb:int=16, budget:str="unknown") -> dict:
    if workload not in WORKLOADS: raise ValueError("Tipo de tarefa não reconhecido.")
    if privacy not in {"local_only","restricted","public"}: raise ValueError("Nível de privacidade inválido.")
    if budget not in {"unknown","low","normal","flexible"}: raise ValueError("Perfil de orçamento inválido.")
    w=WORKLOADS[workload]
    if privacy=="local_only":
        if w["local"]:
            choice="local"; why="A política local_only impede envio de dados a serviços externos."
        else:
            choice="unavailable_under_local_only"; why="Este tipo de geração depende de provedor externo; a política local_only impede sua execução nesta configuração."
    elif workload=="video_generation":
        choice="media_provider"; why="A geração de vídeo depende de provedor externo configurado; confirmar custo e dados enviados."
    elif workload=="3d_reconstruction" and (not gpu_available or ram_gb<16):
        choice="kaggle_or_gpu_cloud"; why="A tarefa pode exigir GPU e memória; avaliar ambiente de nuvem após revisar dados e quota."
    elif workload=="test_suite" and budget in {"low","unknown"}:
        choice="local"; why="Testes do repositório são preferencialmente locais e não exigem envio do código."
    elif workload=="chat_inference" and gpu_available and ram_gb>=16:
        choice="local"; why="Há indicação de recursos locais suficientes; confirmar modelo e VRAM disponíveis."
    else:
        choice="local" if w["local"] else w["cloud_options"][0]
        why="Preferir execução local quando compatível; serviços externos exigem aprovação e avaliação de custo."
    return {"workload":workload,"label":w["label"],"privacy":privacy,"recommendation":choice,"reason":why,"data_that_may_leave_device": "nenhum" if choice=="local" else w["data"],"estimated_cost":"não estimado; consultar o provedor antes do envio","dispatch_performed":False,"approval_required_before_external_use":choice not in {"local", "unavailable_under_local_only"},"constraints":["não transfere arquivos automaticamente","não inicia instâncias nem consome créditos","local_only bloqueia recomendações de nuvem"]}
