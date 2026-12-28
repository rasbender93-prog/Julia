"""Cinematic project planning and optional local cinematic-skill detection."""
from pathlib import Path
from .config import ROOT, env

REPO = "https://github.com/Moh4696/cinematic-skill"

def capabilities() -> dict:
    root_text = env("JARVIS_CINEMATIC_SKILL_DIR", "").strip()
    root = Path(root_text).expanduser() if root_text else None
    scripts = root / "skills" / "cinematic-film" / "scripts" if root else None
    ready = bool(scripts and (scripts / "render.py").is_file() and (scripts / "new_project.py").is_file())
    return {
        "reference": REPO,
        "installed": ready,
        "requirements": ["Python dependencies from upstream requirements.txt", "FFmpeg on PATH", "Node.js 22.20+ only for the upstream skill installer"],
        "workflow": ["research and script", "beat table approval", "voice and timing", "licensed visual assets", "scene and camera animation", "draft review", "sound, captions and final render"],
        "features": ["narrated documentary", "science/engineering explainer", "history", "product story", "animated diagrams"],
        "note": "JARVIS creates a production plan. The upstream renderer is not executed automatically; installation and final rendering remain separately supervised.",
    }


def make_plan(title: str, topic: str, duration: int = 90, style: str = "explainer") -> dict:
    if not title.strip() or not topic.strip() or len(title) > 120 or len(topic) > 2500:
        raise ValueError("Informe título e tema dentro dos limites.")
    if duration not in {30, 60, 90, 120, 180}:
        raise ValueError("Duração permitida: 30, 60, 90, 120 ou 180 segundos.")
    if style not in {"documentary", "explainer", "engineering", "history", "product"}:
        raise ValueError("Estilo de produção inválido.")
    stages = [
        ("Abertura", 0.00, 0.10, "Criar uma pergunta visual e apresentar a ideia central.", "Plano de abertura, título e elemento visual memorável."),
        ("Contexto", 0.10, 0.30, "Situar o espectador no tempo, lugar ou problema.", "Mapa, fotografia licenciada, ilustração ou cenário 3D."),
        ("Desenvolvimento", 0.30, 0.65, "Explicar o mecanismo ou sequência principal em etapas.", "Diagramas animados, close-ups, imagens geradas e objetos 3D."),
        ("Evidências", 0.65, 0.85, "Comparar, demonstrar ou contextualizar as evidências.", "Gráficos, documentos, legendas e visualizações 3D."),
        ("Conclusão", 0.85, 1.00, "Retomar a pergunta e fechar a narrativa.", "Plano final, síntese, créditos e fontes."),
    ]
    beats=[]
    for i,(name,a,b,narration,visual) in enumerate(stages,1):
        t0=round(duration*a,1); t1=round(duration*b,1)
        beats.append({
            "scene":i,"name":name,"start_seconds":t0,"end_seconds":t1,
            "purpose":narration,"visual":visual,
            "image_prompt":f"Cena {i} de um filme {style} intitulado {title}. Tema: {topic}. Etapa: {name}. Criar composição cinematográfica coerente, legível, sem texto embutido, com identidade visual consistente.",
            "video_prompt":f"Animar a cena {i} ({name}) de {title}: {visual} Movimento de câmera suave e intencional, continuidade visual, sem cortes bruscos; duração aproximada de {max(3,int(t1-t0))} segundos.",
            "camera_direction":["establishing shot com movimento lento","travelling ou zoom moderado para revelar contexto","close-ups e movimentos guiados pela explicação","movimento lateral para comparar elementos","recuo suave e encerramento" ][i-1],
            "asset_slots":["imagem_gerada_ou_licenciada","referencia_3d_opcional","narracao","legenda"]
        })
    return {
        "title":title.strip(),"topic":topic.strip(),"duration_seconds":duration,"style":style,
        "workflow":"JARVIS unified creative pipeline; compatible conceptually with TripoSplat and cinematic-skill",
        "beats":beats,
        "asset_manifest":{
            "2d_images":{"source":"provedor de geração, imagem própria ou arquivo com licença compatível","use":"quadros, texturas e elementos gráficos"},
            "3d_gaussian_splats":{"source":"TripoSplat local, quando instalado","formats":["PLY","SPLAT"],"use":"referência visual ou cenário em visualizador compatível","limitation":"não é malha CAD e ainda exige conversão/renderizador compatível para composição cinematográfica"},
            "cinematic_scene":{"source":"projeto de cena e renderizador cinematic-skill, quando instalado","use":"composição 2D, câmera, títulos, narração e montagem"},
            "audio":{"source":"narração gravada ou TTS autorizado; trilha própria/licenciada","use":"sincronização, efeitos e mixagem"}
        },
        "approval_gates":["aprovar roteiro e tabela de batidas","aprovar identidade visual e direitos dos assets","aprovar rascunho de 30 segundos","aprovar exportação final"],
        "rights_policy":"Preferir material próprio, domínio público ou licenças compatíveis; registrar origem, autor e licença de cada asset. Não usar material sem autorização.",
        "output_target":"MP4 1920x1080, legendas SRT e arquivo de créditos; configuração ajustável conforme hardware.",
        "automation_status":"planejamento e manifesto de assets disponíveis; geração, composição 3D e render final ainda dependem de adaptadores e validação separados"
    }
