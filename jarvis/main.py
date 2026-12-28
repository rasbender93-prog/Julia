import json
import base64
import socket
import requests
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .config import ROOT, env
from .security import verify_token
from .database import init_db, save_message, get_history, clear_history, audit
from .ai_router import chat_with_metadata, available_providers
from .hardware import profile
from .computer import launch_app, screen_capture, get_screen_info, allowed_apps
from .kaggle_cloud import cli_status as kaggle_status, prepare_job as kaggle_prepare, submit_job as kaggle_submit, job_status as kaggle_job_status, download_output as kaggle_output
from .game_tools import launch_game, run_input_test
from .cyber_defense import local_security_posture, incident_guidance, learning_path as cyber_learning_path_data, local_dependency_inventory as cyber_dependency_inventory
from .robotics import capabilities as robotics_capabilities, simulate_step
from .biomechanics import joint_angle
from .academic import research_map
from .weekly_review import run_review
from .integrations import openclaude_status
from . import orchestration, backup_manager, agent_runtime, compute_router
from . import engineering, language_interface, media_generation, triposplat_adapter, cinematic_studio, offline_sync, device_sync, device_transport, openjarvis_bridge_v738, julia_conversation_v739, julia_workspace_v740, julia_multimodal_v741, julia_workspace_v742, julia_workspace_v743, julia_workspace_v744, julia_workspace_v745

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle moderno do FastAPI; substitui eventos on_event depreciados."""
    init_db()
    from .memory_context import init_memory
    init_memory()
    from .research_workspace_v75 import init_workspace
    init_workspace()
    from .research_intelligence_v76 import init_v76
    init_v76()
    from .research_synthesis_v77 import init_v77
    init_v77()
    from .knowledge_graph_v78 import init_v78
    init_v78()
    from .signal_lab_v79 import init_v79
    init_v79()
    from .ml_research_v711 import init_v711
    init_v711()
    from .bioinformatics_v712 import init_v712
    init_v712()
    from .bioinformatics_v713 import init_v713
    init_v713()
    from .bioinformatics_v714 import init_v714
    init_v714()
    from .bioinformatics_v715 import init_v715
    init_v715()
    from .carbon_genomics_v716 import init_v716
    init_v716()
    from .biopolymer_genomics_v717 import init_v717
    init_v717()
    from .multiomics_v718 import init_v718
    init_v718()
    from .genetics_lab_v719 import init_v719
    init_v719()
    from .research_evidence_v720 import init_v720
    init_v720()
    from .bioprocess_studio_v721 import init_v721
    init_v721()
    from .biomaterials_pipeline_v724 import init_v724
    init_v724()
    from .embedded_lab_v725 import init_v725
    init_v725()
    from .database import connect
    from .application_studio_v736 import init_operational_memory
    init_operational_memory()
    julia_conversation_v739.init_v739()
    julia_workspace_v740.init_v740()
    julia_multimodal_v741.init_v741()
    julia_workspace_v742.init_v742()
    julia_workspace_v743.init_v743()
    julia_workspace_v744.init_v744()
    julia_workspace_v745.init_v745()
    with connect() as c:
        c.execute("UPDATE triposplat_tasks SET status='interrupted', error='Servidor reiniciado durante a tarefa.' WHERE status='running'")
    yield

# Compatibility lineage: JARVIS 6.8 legacy routes remain supported (version="0.6.8").
app = FastAPI(title="JARVIS 7.45 Julia Adaptive Workspace", version="7.45.0", lifespan=lifespan)

# JARVIS 4.1 unified capability layer: additive routes, original 3.7 API preserved.
from .unified.api import router as v41_router
app.include_router(v41_router)
_allowed_origins = [x.strip().rstrip("/") for x in env("JARVIS_ALLOWED_ORIGINS", "").split(";") if x.strip()]
if _allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
        max_age=600,
    )
app.mount("/static", StaticFiles(directory=ROOT / "jarvis" / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    provider: str = "ollama"

class LaunchRequest(BaseModel):
    app_name: str = Field(min_length=1, max_length=80)
    confirmed: bool = False

class DesktopFocusRequest(BaseModel):
    window_id: str = Field(min_length=1, max_length=16)
    confirmed: bool = False

class BrowserOpenRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    confirmed: bool = False

class BrowserFormDraftRequest(BaseModel):
    fields: list[dict] = Field(min_length=1, max_length=8)
    confirmed: bool = False

class UIAInvokeV734Request(BaseModel):
    name: str = Field(default="", max_length=120)
    automation_id: str = Field(default="", max_length=80)
    confirmed: bool = False

class BrowserTabV734Request(BaseModel):
    index: int = Field(ge=0, le=29)
    confirmed: bool = False

class BrowserNavigateV734Request(BaseModel):
    index: int = Field(ge=0, le=29)
    url: str = Field(min_length=8, max_length=2048)
    confirmed: bool = False

class BrowserFormPreviewFillV734Request(BaseModel):
    index: int = Field(ge=0, le=29)
    fields: list[dict] = Field(min_length=1, max_length=20)
    confirmed: bool = False

class GameKeyProfileV734Request(BaseModel):
    game_id: str = Field(min_length=1, max_length=80)
    profile_id: str = Field(min_length=1, max_length=30)
    key: str = Field(min_length=1, max_length=12)
    confirmed: bool = False
    offline_single_player: bool = False

class GameKeyRequest(BaseModel):
    game_id: str = Field(min_length=1, max_length=80)
    key: str = Field(min_length=1, max_length=12)
    confirmed: bool = False
    offline_single_player: bool = False

class KagglePrepareRequest(BaseModel):
    username: str = Field(min_length=2, max_length=40)
    slug: str = Field(min_length=3, max_length=40)
    accelerator: str = "none"

class KaggleJobRequest(BaseModel):
    username: str = Field(min_length=2, max_length=40)
    slug: str = Field(min_length=3, max_length=40)
    confirmed: bool = False

class GameTestRequest(BaseModel):
    keys: list[str] = Field(min_length=1, max_length=5)
    duration_seconds: int = Field(ge=1, le=10)
    confirmed: bool = False
    offline_or_owned: bool = False
    nonviolent_game: bool = False

class IncidentRequest(BaseModel):
    summary: str = Field(min_length=5, max_length=2000)

class SimulationStepRequest(BaseModel):
    x: float = Field(ge=-100, le=100)
    y: float = Field(ge=-100, le=100)
    dx: float = Field(ge=-100, le=100)
    dy: float = Field(ge=-100, le=100)

class BiomechanicsRequest(BaseModel):
    a: list[float] = Field(min_length=2, max_length=2)
    b: list[float] = Field(min_length=2, max_length=2)
    c: list[float] = Field(min_length=2, max_length=2)

class LanguagePreferenceRequest(BaseModel):
    profile: str

class VoltageDividerRequest(BaseModel):
    vin: float = Field(ge=0, le=24)
    r1_ohms: float = Field(gt=0, le=1e9)
    r2_ohms: float = Field(gt=0, le=1e9)

class EnclosureRequest(BaseModel):
    width_mm: float = Field(ge=20, le=200)
    depth_mm: float = Field(ge=20, le=200)
    height_mm: float = Field(ge=10, le=100)
    wall_mm: float = Field(default=2.0, ge=1.2, le=5)
    corner_mm: float = Field(default=3.0, ge=0, le=10)

class EngineeringBriefRequest(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    discipline: str
    objective: str = Field(min_length=10, max_length=2000)


class MediaGenerationRequest(BaseModel):
    surface: str
    model: str = Field(min_length=1, max_length=100)
    prompt: str = Field(min_length=8, max_length=4000)
    aspect_ratio: str = "16:9"
    duration_seconds: int | None = Field(default=None, ge=5, le=10)
    confirmed: bool = False

class TripoSplatRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    image_base64: str = Field(min_length=100, max_length=14_000_000)
    gaussian_count: int = 65536
    output_format: str = "ply"
    confirmed: bool = False

class CinematicPlanRequest(BaseModel):
    title: str = Field(min_length=2, max_length=120)
    topic: str = Field(min_length=10, max_length=2500)
    duration_seconds: int = 90
    style: str = "explainer"

class OrchestrationTaskRequest(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(default="", max_length=5000)
    priority: str = "normal"
    assigned_to: str | None = None

class OrchestrationMessageRequest(BaseModel):
    recipient: str = Field(min_length=2, max_length=40)
    body: str = Field(min_length=1, max_length=5000)
    act: str = "inform"

class OrchestrationStateRequest(BaseModel):
    state: str
    note: str = Field(default="", max_length=1000)

class BackupRestoreRequest(BaseModel):
    backup_id: str = Field(min_length=10, max_length=80)
    confirmed: bool = False

class ComputePlanRequest(BaseModel):
    workload: str
    privacy: str = "restricted"
    gpu_available: bool = False
    ram_gb: int = Field(default=16, ge=1, le=2048)
    budget: str = "unknown"

class AgentExecuteRequest(BaseModel):
    action: str = "pytest_suite"
    confirmed: bool = False

@app.get("/workspace", response_class=HTMLResponse)
def workspace_page():
    return (ROOT / "jarvis" / "static" / "workspace.html").read_text(encoding="utf-8")

@app.get("/", response_class=HTMLResponse)
def index():
    return (ROOT / "jarvis" / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/sw.js")
def service_worker():
    return FileResponse(ROOT / "jarvis" / "static" / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})

@app.get("/health")
def health():
    return {"status": "ok", "service": "jarvis", "version": "7.8.0", "feature_line": "7.8"}


@app.get("/api/status")
def status(_=Depends(verify_token)):
    return {
        "status": "online",
        "providers": available_providers(),
        "hardware": profile(),
        "allowed_apps": list(allowed_apps().keys()),
        "integrations": {"openclaude": openclaude_status()}
    }


@app.get("/api/system/connectivity")
def system_connectivity(_=Depends(verify_token)):
    """Return safe capability metadata for clients; never expose secrets or local paths."""
    media = media_generation.capabilities()
    triposplat = triposplat_adapter.configuration()
    cinematic = cinematic_studio.capabilities()
    return {
        "version": "6.8.0",
        "feature_line": "7.4",
        "server_role": "primary-local-first",
        "storage": "SQLite no computador matriz; clientes compartilham o mesmo estado ao conectar ao mesmo servidor",
        "client_access": "same-origin ou origem explicitamente permitida em JARVIS_ALLOWED_ORIGINS",
        "remote_access_guidance": "Use VPN privada com HTTPS (por exemplo, Tailscale Serve); não exponha a porta da API diretamente à internet.",
        "services": {
            "local_ai": True,
            "external_media_provider": bool(media.get("enabled")),
            "triposplat_local": bool(triposplat.get("enabled")),
            "cinematic_skill_detected": bool(cinematic.get("installed")),
            "kaggle_cli_configured": bool(kaggle_status().get("authenticated_hint", False)),
        },
        "cloud_model": "provedores externos são chamados pelo servidor; arquivos e histórico permanecem no computador matriz, salvo envio explícito ao serviço escolhido",
        "sync_mode": "servidor único compartilhado; sincronização multi-servidor/replicação de banco ainda não implementada",
    }

@app.get("/api/integrations/openclaude")
def openclaude_integration(_=Depends(verify_token)):
    return openclaude_status()

@app.get("/api/history")
def history(_=Depends(verify_token)):
    return {"messages": get_history()}

@app.delete("/api/history")
def delete_history(_=Depends(verify_token)):
    clear_history()
    audit("clear_history", "Histórico apagado mediante solicitação autenticada")
    return {"ok": True}

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest, _=Depends(verify_token)):
    if req.provider not in available_providers():
        raise HTTPException(400, "Provedor indisponível ou não configurado.")
    save_message("user", req.message)
    try:
        from .conversation_engine_v70 import prepare_turn
        turn = prepare_turn(req.message)
        context_lines = [f"[{m['scope']}] {m['title']}: {m['content']}" for m in turn['context_memory']]
        guidance = turn['adaptation']['guidance']
        system_context = "\n\nContexto aprovado da memória JARVIS (use apenas se pertinente):\n" + "\n".join(context_lines) if context_lines else ""
        system_context += "\n\nDiretrizes conversacionais: " + " ".join(guidance)
        history = get_history()
        answer, metadata = chat_with_metadata([{"role":"system","content":system_context}] + history, req.provider)
        save_message("assistant", answer, metadata)
        return {"answer": answer, "provider": req.provider}
    except Exception as e:
        raise HTTPException(502, f"Falha no provedor de IA: {type(e).__name__}: {e}")

@app.get("/api/screen")
def screen(_=Depends(verify_token)):
    try:
        data = screen_capture()
        audit("screen_capture", "Captura sob demanda")
        return {"image": base64.b64encode(data).decode("ascii"),
                "info": get_screen_info()}
    except Exception as e:
        raise HTTPException(500, f"Falha na captura: {e}")

@app.get("/api/v731/desktop/adapters")
def desktop_peripheral_adapters(_=Depends(verify_token)):
    """Expose typed adapter templates; this endpoint does not connect to external apps."""
    from .desktop_peripheral_v731 import adapter_catalog
    return adapter_catalog()


@app.get("/api/v732/desktop/windows")
def desktop_agent_windows(_=Depends(verify_token)):
    """Lista títulos de janelas visíveis no agente Windows local; sem captura de tela."""
    from .desktop_agent_v732 import list_windows
    return list_windows()


@app.post("/api/v732/desktop/focus")
def desktop_agent_focus(req: DesktopFocusRequest, _=Depends(verify_token)):
    """Traz uma janela visível para frente somente após confirmação explícita."""
    from .desktop_agent_v732 import focus_window
    try:
        result = focus_window(req.window_id, req.confirmed)
        if result.get("focused"):
            audit("desktop_focus", f"Janela {req.window_id} selecionada pela Julia")
        return result
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(400, str(exc))


@app.post("/api/v733/browser/open")
def julia_browser_open(req: BrowserOpenRequest, _=Depends(verify_token)):
    from .browser_game_agent_v733 import open_site
    try:
        return open_site(req.url, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc:
        raise HTTPException(400, str(exc))

@app.post("/api/v733/browser/fill-draft")
def julia_browser_fill_draft(req: BrowserFormDraftRequest, _=Depends(verify_token)):
    from .browser_game_agent_v733 import fill_form_draft
    try:
        return fill_form_draft(req.fields, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc:
        raise HTTPException(400, str(exc))

@app.get("/api/v733/games")
def julia_allowed_games(_=Depends(verify_token)):
    from .browser_game_agent_v733 import list_games
    return list_games()

@app.post("/api/v733/games/press-key")
def julia_game_press_key(req: GameKeyRequest, _=Depends(verify_token)):
    from .browser_game_agent_v733 import press_game_key
    try:
        return press_game_key(req.game_id, req.key, req.confirmed, req.offline_single_player)
    except (ValueError, PermissionError, RuntimeError) as exc:
        raise HTTPException(400, str(exc))

@app.get("/api/v730/desktop/apps")
def desktop_adapter_apps(_=Depends(verify_token)):
    """Lista apenas nomes de aplicativos explicitamente autorizados; nunca expõe caminhos."""
    return {"apps": [{"id": name, "name": name} for name in sorted(allowed_apps().keys())],
            "mode": "allowlist",
            "notice": "A abertura exige confirmação explícita. Não há envio arbitrário de teclas ou cliques."}


@app.post("/api/launch")
def launch(req: LaunchRequest, _=Depends(verify_token)):
    if not req.confirmed:
        return {"approval_required": True,
                "message": f"Confirme a abertura do aplicativo '{req.app_name}'."}
    try:
        return {"approval_required": False, "result": launch_app(req.app_name)}
    except Exception as e:
        raise HTTPException(400, str(e))

@app.get("/api/network")
def network(_=Depends(verify_token)):
    host = socket.gethostname()
    return {"hostname": host, "port": 8765,
            "hint": "Use o IP local do computador na mesma rede Wi-Fi."}


@app.get("/api/cloud/kaggle/status")
def cloud_kaggle_status(_=Depends(verify_token)):
    return kaggle_status()

@app.post("/api/cloud/kaggle/prepare")
def cloud_kaggle_prepare(req: KagglePrepareRequest, _=Depends(verify_token)):
    try:
        return kaggle_prepare(req.username, req.slug, req.accelerator)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/cloud/kaggle/submit")
def cloud_kaggle_submit(req: KaggleJobRequest, _=Depends(verify_token)):
    try:
        return kaggle_submit(req.username, req.slug, req.confirmed)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/cloud/kaggle/status")
def cloud_kaggle_job_status(req: KaggleJobRequest, _=Depends(verify_token)):
    try:
        return kaggle_job_status(req.username, req.slug)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/cloud/kaggle/output")
def cloud_kaggle_output(req: KaggleJobRequest, _=Depends(verify_token)):
    try:
        return kaggle_output(req.username, req.slug)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/games/test-input")
def game_test_input(req: GameTestRequest, _=Depends(verify_token)):
    try:
        return run_input_test(req.keys, req.duration_seconds, req.confirmed, req.offline_or_owned, req.nonviolent_game)
    except Exception as e:
        raise HTTPException(400, str(e))


@app.get("/api/cyber/audit")
def cyber_audit(_=Depends(verify_token)):
    return local_security_posture()

@app.post("/api/cyber/incident-plan")
def cyber_incident_plan(req: IncidentRequest, _=Depends(verify_token)):
    try:
        return incident_guidance(req.summary)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.get("/api/robotics/status")
def robotics_status(_=Depends(verify_token)):
    return robotics_capabilities()

@app.post("/api/robotics/simulate")
def robotics_simulate(req: SimulationStepRequest, _=Depends(verify_token)):
    try:
        return simulate_step(req.x, req.y, req.dx, req.dy)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.get("/api/academic/research-map")
def academic_research_map(_=Depends(verify_token)):
    return research_map()

@app.post("/api/biomechanics/angle")
def biomechanics_angle(req: BiomechanicsRequest, _=Depends(verify_token)):
    try:
        return joint_angle(req.a, req.b, req.c)
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/maintenance/weekly")
def weekly_maintenance(_=Depends(verify_token)):
    try:
        return run_review()
    except Exception as e:
        raise HTTPException(502, f"Falha na revisão semanal: {type(e).__name__}")


# Multi-agent orchestration control plane. This release stores plans and messages;
# it intentionally does not spawn agent CLIs or execute their instructions.
@app.get("/api/orchestration/agents")
def orchestration_agents(_=Depends(verify_token)):
    return {"agents": orchestration.list_agents(), "execution_enabled": False}

@app.get("/api/orchestration/tasks")
def orchestration_tasks(_=Depends(verify_token)):
    return {"tasks": orchestration.list_tasks()}

@app.post("/api/orchestration/tasks")
def orchestration_create_task(req: OrchestrationTaskRequest, _=Depends(verify_token)):
    try:
        return orchestration.create_task(req.title, req.description, req.priority, req.assigned_to)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/orchestration/tasks/{task_id}/approve")
def orchestration_approve_task(task_id: str, _=Depends(verify_token)):
    try:
        result = orchestration.approve_task(task_id)
        if result is None:
            raise HTTPException(404, "Tarefa não encontrada.")
        return result
    except ValueError as e:
        raise HTTPException(409, str(e))

@app.post("/api/orchestration/tasks/{task_id}/state")
def orchestration_change_state(task_id: str, req: OrchestrationStateRequest, _=Depends(verify_token)):
    try:
        result = orchestration.update_task_state(task_id, req.state, req.note)
        if result is None:
            raise HTTPException(404, "Tarefa não encontrada.")
        return result
    except ValueError as e:
        raise HTTPException(409, str(e))

@app.get("/api/orchestration/tasks/{task_id}/messages")
def orchestration_task_messages(task_id: str, _=Depends(verify_token)):
    if orchestration.get_task(task_id) is None:
        raise HTTPException(404, "Tarefa não encontrada.")
    return {"messages": orchestration.list_messages(task_id)}

@app.post("/api/orchestration/tasks/{task_id}/messages")
def orchestration_send_message(task_id: str, req: OrchestrationMessageRequest, _=Depends(verify_token)):
    try:
        result = orchestration.add_message(task_id, req.recipient, req.body, req.act)
        if result is None:
            raise HTTPException(404, "Tarefa não encontrada.")
        return result
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/orchestration/events")
def orchestration_events(_=Depends(verify_token)):
    return {"events": orchestration.list_events()}


@app.get("/api/backup/list")
def backup_list(_=Depends(verify_token)):
    return {"backups": backup_manager.list_backups(), "location": "diretório local de backups no servidor"}

@app.post("/api/backup/create")
def backup_create(_=Depends(verify_token)):
    try:
        result=backup_manager.create_backup("manual via interface")
        audit("backup_created", result["id"])
        return result
    except Exception as e:
        raise HTTPException(500, f"Falha ao criar backup: {type(e).__name__}: {e}")

@app.get("/api/backup/verify/{backup_id}")
def backup_verify(backup_id: str, _=Depends(verify_token)):
    try:
        return backup_manager.verify_backup(backup_id)
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/backup/restore")
def backup_restore(req: BackupRestoreRequest, _=Depends(verify_token)):
    # Replacing a live SQLite database can race with concurrent requests. Restore is CLI-only.
    raise HTTPException(409, "Restauração somente offline: pare o servidor e use python -m jarvis.backup_manager restore <backup_id> --confirm.")

@app.post("/api/compute/recommend")
def compute_recommend(req: ComputePlanRequest, _=Depends(verify_token)):
    try: return compute_router.recommend(req.workload, req.privacy, req.gpu_available, req.ram_gb, req.budget)
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/orchestration/tasks/{task_id}/execute")
def orchestration_execute(task_id: str, req: AgentExecuteRequest, _=Depends(verify_token)):
    if req.action != "pytest_suite": raise HTTPException(400, "Ação de execução não permitida.")
    try: return agent_runtime.run_project_tests(task_id, req.confirmed)
    except LookupError as e: raise HTTPException(404, str(e))
    except PermissionError as e: raise HTTPException(403, str(e))
    except ValueError as e: raise HTTPException(409, str(e))

@app.get("/api/orchestration/runs")
def orchestration_runs(_=Depends(verify_token)):
    from .database import connect
    with connect() as c:
        rows=c.execute("SELECT id,task_id,agent_id,action,status,exit_code,created_at FROM agent_runs ORDER BY id DESC LIMIT 30").fetchall()
    return {"runs":[dict(r) for r in rows]}

@app.get("/api/cyber/learning-path")
def cyber_learning_path(_=Depends(verify_token)):
    return cyber_learning_path_data()

@app.get("/api/cyber/dependencies")
def cyber_dependencies(_=Depends(verify_token)):
    return cyber_dependency_inventory()

@app.get("/api/engineering/capabilities")
def engineering_capabilities(_=Depends(verify_token)):
    return engineering.capabilities()

@app.post("/api/engineering/electrical/voltage-divider")
def engineering_voltage_divider(req: VoltageDividerRequest, _=Depends(verify_token)):
    try:
        return engineering.voltage_divider(req.vin, req.r1_ohms, req.r2_ohms)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/engineering/cad/enclosure")
def engineering_cad_enclosure(req: EnclosureRequest, _=Depends(verify_token)):
    try:
        return engineering.enclosure_scad(req.width_mm, req.depth_mm, req.height_mm, req.wall_mm, req.corner_mm)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/engineering/design-brief")
def engineering_design_brief(req: EngineeringBriefRequest, _=Depends(verify_token)):
    try:
        return engineering.design_brief(req.title, req.discipline, req.objective)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/preferences/language")
def language_preferences(_=Depends(verify_token)):
    return language_interface.get_preferences()

@app.put("/api/preferences/language")
def update_language_preferences(req: LanguagePreferenceRequest, _=Depends(verify_token)):
    try:
        return language_interface.set_profile(req.profile)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/media/capabilities")
def media_capabilities(_=Depends(verify_token)):
    return media_generation.capabilities()

@app.post("/api/media/generate")
def media_generate(req: MediaGenerationRequest, _=Depends(verify_token)):
    if not req.confirmed:
        return {"approval_required": True, "message": "Confirme o envio. A geração pode consumir créditos ou saldo do provedor."}
    try:
        result = media_generation.submit(req.surface, req.model, req.prompt, req.aspect_ratio, req.duration_seconds)
        from .database import connect
        import json
        local_id = str(__import__("uuid").uuid4())
        with connect() as c:
            c.execute("INSERT INTO media_tasks(id,surface,model,prompt,status,submitted_at,provider_task_id,media_urls) VALUES(?,?,?,?,?,?,?,?)",
                      (local_id, req.surface, req.model, req.prompt, result["status"], result["submitted_at"], result["id"], "[]"))
        audit("media_generation_submitted", f"{req.surface}:{req.model}; task={local_id}")
        return {"approval_required": False, "local_id": local_id, **result}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except requests.RequestException as e:
        raise HTTPException(502, f"Falha de comunicação com o provedor: {type(e).__name__}")
    except RuntimeError as e:
        raise HTTPException(503, str(e))

@app.get("/api/media/tasks/{local_id}")
def media_task_status(local_id: str, _=Depends(verify_token)):
    from .database import connect
    import json
    with connect() as c:
        row = c.execute("SELECT * FROM media_tasks WHERE id=?", (local_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Tarefa não encontrada.")
    try:
        result = media_generation.task_status(row["provider_task_id"])
        with connect() as c:
            c.execute("UPDATE media_tasks SET status=?, media_urls=? WHERE id=?",
                      (result["status"], json.dumps(result["media_urls"]), local_id))
        return {"local_id": local_id, "surface": row["surface"], "model": row["model"],
                "prompt": row["prompt"], **result}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except requests.RequestException as e:
        raise HTTPException(502, f"Falha ao consultar tarefa: {type(e).__name__}")

@app.get("/api/media/history")
def media_history(_=Depends(verify_token)):
    from .database import connect
    import json
    with connect() as c:
        rows = c.execute("SELECT id,surface,model,prompt,status,submitted_at,media_urls FROM media_tasks ORDER BY submitted_at DESC LIMIT 30").fetchall()
    return {"tasks": [{**dict(r), "media_urls": json.loads(r["media_urls"] or "[]")} for r in rows]}


@app.get("/api/creative/capabilities")
def creative_capabilities(_=Depends(verify_token)):
    return {"triposplat": triposplat_adapter.configuration(), "cinematic": cinematic_studio.capabilities()}

@app.post("/api/creative/cinematic/plan")
def cinematic_plan(req: CinematicPlanRequest, _=Depends(verify_token)):
    try:
        plan = cinematic_studio.make_plan(req.title, req.topic, req.duration_seconds, req.style)
        audit("cinematic_plan_created", req.title[:120])
        return plan
    except ValueError as e:
        raise HTTPException(400, str(e))


def _run_triposplat_task(task_id: str, input_path: Path, gaussian_count: int, output_format: str):
    from .database import connect
    import shutil
    output_dir = (ROOT / "media_workspace" / "triposplat" / task_id).resolve()
    try:
        result = triposplat_adapter.run(str(input_path), str(output_dir), gaussian_count, output_format, confirmed=True)
        with connect() as c:
            c.execute("UPDATE triposplat_tasks SET status='completed', output_path=?, error=NULL WHERE id=?", (result["output"], task_id))
        audit("triposplat_completed", f"task={task_id}; format={output_format}")
    except Exception as e:
        with connect() as c:
            c.execute("UPDATE triposplat_tasks SET status='failed', error=? WHERE id=?", (f"{type(e).__name__}: {str(e)}"[:1200], task_id))
        audit("triposplat_failed", f"task={task_id}; {type(e).__name__}")

@app.post("/api/creative/triposplat/generate")
def triposplat_generate(req: TripoSplatRequest, _=Depends(verify_token)):
    if not req.confirmed:
        return {"approval_required": True, "message": "Confirme o processamento local. A inferência pode exigir bastante memória e GPU."}
    cfg = triposplat_adapter.configuration()
    if not cfg["enabled"]:
        raise HTTPException(503, "TripoSplat não configurado: " + ", ".join(cfg["missing"]))
    import base64, binascii, uuid, threading
    from io import BytesIO
    from PIL import Image
    import re
    raw = req.image_base64.split(",", 1)[-1]
    try:
        data = base64.b64decode(raw, validate=True)
        if len(data) > 10 * 1024 * 1024:
            raise ValueError("Imagem excede 10 MB.")
        img = Image.open(BytesIO(data))
        if img.format not in {"PNG", "JPEG", "WEBP"}:
            raise ValueError("Formato aceito: PNG, JPEG ou WebP.")
        img.verify()
    except (binascii.Error, ValueError, OSError) as e:
        raise HTTPException(400, f"Imagem inválida: {e}")
    if req.gaussian_count not in {32768, 65536, 131072, 262144} or req.output_format not in {"ply", "splat"}:
        raise HTTPException(400, "Parâmetros de saída inválidos.")
    workspace = ROOT / "media_workspace" / "inputs"
    workspace.mkdir(parents=True, exist_ok=True)
    ext = {"PNG":".png", "JPEG":".jpg", "WEBP":".webp"}[img.format]
    task_id = str(uuid.uuid4())
    input_path = workspace / f"{task_id}{ext}"
    input_path.write_bytes(data)
    from .database import connect
    with connect() as c:
        c.execute("INSERT INTO triposplat_tasks(id,input_name,status,created_at,output_format,gaussian_count) VALUES(?,?,?,?,?,?)",
                  (task_id, req.filename[:120], "queued", __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(), req.output_format, req.gaussian_count))
    thread = threading.Thread(target=_run_triposplat_task, args=(task_id, input_path, req.gaussian_count, req.output_format), daemon=True)
    with connect() as c:
        c.execute("UPDATE triposplat_tasks SET status='running' WHERE id=?", (task_id,))
    thread.start()
    audit("triposplat_submitted", f"task={task_id}; count={req.gaussian_count}")
    return {"local_id": task_id, "status": "running", "message": "Inferência local iniciada."}

@app.get("/api/creative/triposplat/tasks/{task_id}")
def triposplat_task(task_id: str, _=Depends(verify_token)):
    from .database import connect
    with connect() as c:
        row = c.execute("SELECT * FROM triposplat_tasks WHERE id=?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Tarefa não encontrada.")
    result = dict(row)
    if result.get("output_path"):
        path = Path(result["output_path"]).resolve()
        workspace = (ROOT / "media_workspace").resolve()
        result["output_available"] = path.is_file() and workspace in path.parents
        if result["output_available"]:
            result["output_path"] = str(path.relative_to(workspace))
    return result


class SyncOperationRequest(BaseModel):
    entity_type: str = Field(min_length=1, max_length=20)
    entity_id: str = Field(min_length=1, max_length=120)
    payload: dict
    base_version: int = Field(default=0, ge=0)

@app.get("/api/v4/sync/status")
def sync_status(_=Depends(verify_token)):
    return offline_sync.status()

@app.post("/api/v4/sync/queue")
def sync_queue(req: SyncOperationRequest, _=Depends(verify_token)):
    try: return offline_sync.enqueue(req.entity_type, req.entity_id, req.payload, req.base_version)
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v4/sync/export")
def sync_export(_=Depends(verify_token)):
    return offline_sync.export_bundle()

@app.post("/api/v4/sync/import")
def sync_import(bundle: dict, _=Depends(verify_token)):
    try: return offline_sync.import_bundle(bundle)
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 5.7: local device pairing, encrypted sync bundles and human-reviewed conflicts.
class PairRedeemRequest(BaseModel):
    code: str = Field(min_length=8, max_length=8)
    device_name: str = Field(min_length=1, max_length=80)

class SyncEncryptionRequest(BaseModel):
    passphrase: str = Field(min_length=12, max_length=256)

class ConflictRequest(BaseModel):
    entity_type: str = Field(min_length=1, max_length=20)
    entity_id: str = Field(min_length=1, max_length=120)
    local_version: int = Field(ge=0)
    remote_version: int = Field(ge=0)
    summary: str = Field(default="Conflito de versões", max_length=500)

class ConflictDecisionRequest(BaseModel):
    decision: str = Field(min_length=1, max_length=30)

@app.post("/api/v4/devices/pairing-code")
def devices_pairing_code(_=Depends(verify_token)):
    return device_sync.create_pairing_code()

class PairingQRRequest(BaseModel):
    server_url: str = Field(min_length=8, max_length=300)

@app.post("/api/v4/devices/pairing-qr")
def devices_pairing_qr(req: PairingQRRequest, _=Depends(verify_token)):
    """Create a short-lived QR enrollment payload; no network configuration is changed."""
    from urllib.parse import urlparse
    import base64, io, json
    try:
        u = urlparse(req.server_url.strip())
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise HTTPException(400, "O pareamento Android por QR exige endereço HTTPS válido, inclusive em rede local.")
        base = f"{u.scheme}://{u.netloc}"
        pairing = device_sync.create_pairing_code()
        payload = {"type":"jarvis-pair-v1", "server_url":base, "code":pairing["code"],
                   "expires_at":pairing["expires_at"]}
        import qrcode
        img = qrcode.make(json.dumps(payload, separators=(",", ":")))
        out = io.BytesIO(); img.save(out, format="PNG")
        return {"qr_png_base64":base64.b64encode(out.getvalue()).decode("ascii"),
                "expires_at":pairing["expires_at"], "expires_in_seconds":pairing["expires_in_seconds"],
                "server_url":base, "single_use":True}
    except HTTPException: raise
    except Exception: raise HTTPException(400, "Endereço inválido ou não foi possível gerar o QR Code.")

@app.post("/api/v4/devices/pair")
def devices_pair(req: PairRedeemRequest, request: Request):
    if request.url.scheme != "https":
        raise HTTPException(400, "O pareamento exige HTTPS. Configure TLS válido no servidor ou proxy confiável.")
    try: return device_sync.redeem_pairing_code(req.code, req.device_name, request.client.host if request.client else "unknown")
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v4/devices")
def devices_list(_=Depends(verify_token)):
    return {"devices": device_sync.list_devices()}

@app.post("/api/v4/devices/{device_id}/revoke")
def devices_revoke(device_id: str, _=Depends(verify_token)):
    try:
        if not device_sync.revoke_device(device_id): raise HTTPException(404, "Dispositivo não encontrado ou já revogado.")
        return {"revoked": True, "device_id": device_id}
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v4/sync/export/encrypted")
def sync_export_encrypted(req: SyncEncryptionRequest, _=Depends(verify_token)):
    return device_sync.encrypt_bundle(offline_sync.export_bundle(), req.passphrase)

@app.post("/api/v4/sync/import/encrypted")
def sync_import_encrypted(req: dict, _=Depends(verify_token)):
    try:
        envelope = req.get("envelope"); passphrase = req.get("passphrase")
        if not isinstance(passphrase, str) or len(passphrase) < 12: raise ValueError("Frase-senha inválida.")
        return offline_sync.import_bundle(device_sync.decrypt_bundle(envelope, passphrase))
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v4/sync/conflicts")
def sync_create_conflict(req: ConflictRequest, _=Depends(verify_token)):
    try: return device_sync.create_conflict(req.entity_type, req.entity_id, req.local_version, req.remote_version, req.summary)
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v4/sync/conflicts")
def sync_list_conflicts(_=Depends(verify_token)):
    return {"conflicts": device_sync.list_conflicts()}

@app.post("/api/v4/sync/conflicts/{conflict_id}/review")
def sync_review_conflict(conflict_id: str, req: ConflictDecisionRequest, _=Depends(verify_token)):
    try: return device_sync.resolve_conflict(conflict_id, req.decision)
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 5.8: authenticated incremental device sync. Device bearer tokens are
# restricted to these sync endpoints; master-token routes remain unchanged.
from fastapi import Header
class DevicePushRequest(BaseModel):
    operations: list[dict] = Field(min_length=1, max_length=100)

def _device_token(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Sessão de dispositivo necessária.")
    return authorization[7:].strip()

@app.delete("/api/v4/device-session/self")
def device_session_revoke_self(authorization: str | None = Header(default=None)):
    """Revoke only the calling device session; never affects other paired devices."""
    token = _device_token(authorization)
    device = device_sync.authenticate_device(token)
    if not device:
        raise HTTPException(401, "Sessão inválida ou já revogada.")
    try:
        if not device_sync.revoke_device(device["device_id"]):
            raise HTTPException(404, "Dispositivo não encontrado ou já revogado.")
        return {"revoked": True, "device_id": device["device_id"]}
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v4/device-session/status")
def device_session_status(authorization: str | None = Header(default=None)):
    token = _device_token(authorization)
    if not device_sync.authenticate_device(token): raise HTTPException(401, "Sessão inválida ou revogada.")
    return device_transport.status()

@app.post("/api/v4/device-session/sync/push")
def device_session_push(req: DevicePushRequest, authorization: str | None = Header(default=None)):
    try: return device_transport.push(_device_token(authorization), req.operations)
    except PermissionError as e: raise HTTPException(401, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v4/device-session/sync/pull")
def device_session_pull(cursor: int = 0, limit: int = 100, authorization: str | None = Header(default=None)):
    try: return device_transport.pull(_device_token(authorization), cursor, limit)
    except PermissionError as e: raise HTTPException(401, str(e))
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.0–7.4: conversational context, consent-gated AI ecosystem,
# synthetic BCI research, documentary hardware review and supervised multimodal sessions.
from . import conversation_engine_v70, provider_ecosystem_v71, bci_lab_v72, hardware_review_v73, multimodal_orchestrator_v74

class ContextTurnRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    memory_query: str | None = Field(default=None, max_length=500)
    include_memory: bool = True

class SharedHistoryRequest(BaseModel):
    provider_id: str = Field(min_length=2, max_length=40)
    title: str = Field(min_length=1, max_length=180)
    content: str = Field(min_length=1, max_length=2000000)
    user_authorized: bool = False
    include_in_jarvis_memory: bool = False

class ContextExportRequest(BaseModel):
    messages: list[dict] = Field(max_length=500)
    user_authorized: bool = False

class SyntheticSignalRequest(BaseModel):
    samples: int = Field(default=256, ge=32, le=4096)
    frequency_hz: float = Field(default=10.0, ge=1, le=40)
    sample_rate_hz: float = Field(default=128.0, ge=64, le=512)
    noise: float = Field(default=0.0, ge=0, le=0.25)

class HardwareReviewRequest(BaseModel):
    product_name: str = Field(min_length=1, max_length=160)
    manufacturer: str = Field(default="", max_length=160)

class MultimodalSessionRequest(BaseModel):
    inputs: list[dict] = Field(min_length=1, max_length=12)
    explicit_session_consent: bool = False
    bci_command: str | None = None
    confidence: float = Field(default=0.0, ge=0, le=1)
    signal_quality: float = Field(default=0.0, ge=0, le=1)

@app.get("/api/v7/status")
def v7_status(_=Depends(verify_token)):
    return {"version":"7.5.0", "stages":{"7.0":"active", "7.1":"registry_only_official_connectors_not_configured",
            "7.2":"synthetic_only", "7.3":"documentary_only", "7.4":"supervised_session_only", "7.5":"unified_local_workspace"},
            "single_jarvis_core":True, "local_first":True}

@app.post("/api/v7/conversation/prepare")
def v7_conversation_prepare(req: ContextTurnRequest, _=Depends(verify_token)):
    try: return conversation_engine_v70.prepare_turn(req.message, req.memory_query, req.include_memory)
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v7/connectors")
def v7_connectors(_=Depends(verify_token)):
    return {"connectors":provider_ecosystem_v71.list_connectors(),
            "notice":"Registro de conectores oficiais; autenticação/API ao vivo ainda não habilitada."}

@app.post("/api/v7/connectors/shared-history/import")
def v7_import_shared_history(req: SharedHistoryRequest, _=Depends(verify_token)):
    try: return provider_ecosystem_v71.prepare_shared_history(req.provider_id, req.title, req.content,
                user_authorized=req.user_authorized, include_in_jarvis_memory=req.include_in_jarvis_memory)
    except PermissionError as e: raise HTTPException(403, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v7/connectors/shared-history/export")
def v7_export_shared_history(req: ContextExportRequest, _=Depends(verify_token)):
    try: return provider_ecosystem_v71.export_context_bundle(req.messages, user_authorized=req.user_authorized)
    except PermissionError as e: raise HTTPException(403, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v7/bci/status")
def v7_bci_status(_=Depends(verify_token)):
    return {"status":bci_lab_v72.SAFE_STATUS, "dashboard":bci_lab_v72.research_dashboard()}

@app.post("/api/v7/bci/synthetic-signal")
def v7_bci_signal(req: SyntheticSignalRequest, _=Depends(verify_token)):
    try:
        signal=bci_lab_v72.generate_synthetic_signal(req.samples, req.frequency_hz, req.sample_rate_hz, req.noise)
        return {"signal":signal, "features":bci_lab_v72.extract_features(signal)}
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v7/hardware-review/template")
def v7_hardware_template(req: HardwareReviewRequest, _=Depends(verify_token)):
    try: return hardware_review_v73.evaluation_template(req.product_name, req.manufacturer)
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v7/multimodal/session")
def v7_multimodal_session(req: MultimodalSessionRequest, _=Depends(verify_token)):
    try: return multimodal_orchestrator_v74.prepare_multimodal_session(inputs=req.inputs,
        explicit_session_consent=req.explicit_session_consent, bci_command=req.bci_command,
        confidence=req.confidence, signal_quality=req.signal_quality)
    except PermissionError as e: raise HTTPException(403, str(e))
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.5 — unified local research workspace
class WorkspaceNoteRequest(BaseModel):
    area: str = "general"
    title: str = Field(min_length=1, max_length=180)
    body: str = Field(min_length=1, max_length=12000)
    source_url: str = Field(default="", max_length=1000)

class WorkspaceDecisionRequest(BaseModel):
    area: str = "general"
    title: str = Field(min_length=1, max_length=180)
    decision: str = Field(min_length=1, max_length=4000)
    rationale: str = Field(default="", max_length=4000)

@app.get("/api/v75/dashboard")
def v75_dashboard(_=Depends(verify_token)):
    from .research_workspace_v75 import dashboard_snapshot
    return dashboard_snapshot()

@app.get("/api/v75/notes")
def v75_notes(_=Depends(verify_token)):
    from .research_workspace_v75 import list_notes
    return {"notes": list_notes()}

@app.post("/api/v75/notes")
def v75_save_note(req: WorkspaceNoteRequest, _=Depends(verify_token)):
    from .research_workspace_v75 import save_note
    try: return save_note(req.area, req.title, req.body, req.source_url)
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v75/decisions")
def v75_decisions(_=Depends(verify_token)):
    from .research_workspace_v75 import list_decisions
    return {"decisions": list_decisions()}

@app.post("/api/v75/decisions")
def v75_save_decision(req: WorkspaceDecisionRequest, _=Depends(verify_token)):
    from .research_workspace_v75 import save_decision
    try: return save_decision(req.area, req.title, req.decision, req.rationale)
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.6 — Research Intelligence Engine
class LiteratureSearchV76Request(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    provider: str = "both"
    rows: int = Field(default=10, ge=1, le=25)

class EvidenceAssessmentV76Request(BaseModel):
    record_id: str = Field(min_length=1, max_length=64)
    evidence_level: str = "unclassified"
    population: str = Field(default="", max_length=4000)
    sample_size: str = Field(default="", max_length=4000)
    limitations: str = Field(default="", max_length=4000)
    relevance: str = Field(default="", max_length=4000)
    status: str = "to_review"
    reviewer_note: str = Field(default="", max_length=4000)

class ResearchQuestionV76Request(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    question: str = Field(min_length=1, max_length=4000)
    domain: str = "general"

@app.get("/api/v76/dashboard")
def v76_dashboard(_=Depends(verify_token)):
    from .research_intelligence_v76 import dashboard_v76
    return dashboard_v76()

@app.post("/api/v76/literature/search")
def v76_literature_search(req: LiteratureSearchV76Request, _=Depends(verify_token)):
    from .academic_research.catalog import search_literature
    from .academic_research.providers import search_additional
    if req.provider not in {"both", "crossref", "openalex", "pubmed", "europe_pmc", "biomedical"}:
        raise HTTPException(400, "Provedor inválido.")
    if req.provider in {"pubmed", "europe_pmc"}:
        result=search_additional(req.query, req.provider, req.rows)
    elif req.provider == "biomedical":
        result=search_additional(req.query, "both", req.rows)
    else:
        result=search_literature(req.query, req.provider, req.rows)
    return result

@app.get("/api/v76/literature")
def v76_literature_list(_=Depends(verify_token)):
    from .academic_research.catalog import list_records
    return {"records":list_records(limit=250)}

@app.get("/api/v76/literature/export")
def v76_literature_export(format: str = "ris", _=Depends(verify_token)):
    from .academic_research.catalog import export_records
    try:
        content=export_records(format)
    except ValueError as e:
        raise HTTPException(400, str(e))
    filename="jarvis_references.ris" if format.lower()=="ris" else "jarvis_references.bib"
    return PlainTextResponse(content, headers={"Content-Disposition":f'attachment; filename="{filename}"'})

@app.get("/api/v76/evidence")
def v76_evidence_list(status: str | None = None, _=Depends(verify_token)):
    from .research_intelligence_v76 import list_assessments
    try: return {"assessments":list_assessments(status)}
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v76/evidence")
def v76_evidence_save(req: EvidenceAssessmentV76Request, _=Depends(verify_token)):
    from .research_intelligence_v76 import assess_record
    try: return assess_record(**req.model_dump())
    except KeyError as e: raise HTTPException(404, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v76/questions")
def v76_questions_list(_=Depends(verify_token)):
    from .research_intelligence_v76 import list_questions
    return {"questions":list_questions()}

@app.post("/api/v76/questions")
def v76_question_create(req: ResearchQuestionV76Request, _=Depends(verify_token)):
    from .research_intelligence_v76 import create_question
    try: return create_question(**req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.7 — auditable source-bound research synthesis
class SynthesisV77Request(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    research_question: str = Field(min_length=1, max_length=4000)
    record_ids: list[str] = Field(min_length=1, max_length=50)

@app.post("/api/v77/syntheses")
def v77_build_synthesis(req: SynthesisV77Request, _=Depends(verify_token)):
    from .research_synthesis_v77 import build_synthesis
    try: return build_synthesis(req.title, req.research_question, req.record_ids)
    except KeyError as e: raise HTTPException(404, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v77/syntheses")
def v77_list_syntheses(_=Depends(verify_token)):
    from .research_synthesis_v77 import list_syntheses
    return {"syntheses": list_syntheses()}

@app.get("/api/v77/syntheses/{synthesis_id}")
def v77_get_synthesis(synthesis_id: str, _=Depends(verify_token)):
    from .research_synthesis_v77 import get_synthesis
    item=get_synthesis(synthesis_id)
    if not item: raise HTTPException(404, "Síntese não encontrada.")
    return item


# JARVIS 7.8 — explicit, provenance-aware knowledge graph
class GraphNodeV78Request(BaseModel):
    node_type: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=220)
    description: str = Field(default="", max_length=4000)
    metadata: dict = Field(default_factory=dict)

class GraphEdgeV78Request(BaseModel):
    source_id: str = Field(min_length=1, max_length=64)
    target_id: str = Field(min_length=1, max_length=64)
    relation: str = Field(min_length=1, max_length=40)
    rationale: str = Field(default="", max_length=2000)
    provenance: str = Field(default="user_reviewed", min_length=1, max_length=300)

@app.get("/api/v78/graph")
def v78_graph(limit: int = 500, _=Depends(verify_token)):
    from .knowledge_graph_v78 import graph_snapshot
    try: return graph_snapshot(limit)
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v78/graph/search")
def v78_graph_search(q: str, limit: int = 50, _=Depends(verify_token)):
    from .knowledge_graph_v78 import graph_search
    try: return {"nodes": graph_search(q, limit)}
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v78/graph/nodes")
def v78_graph_add_node(req: GraphNodeV78Request, _=Depends(verify_token)):
    from .knowledge_graph_v78 import add_node
    try: return add_node(**req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v78/graph/edges")
def v78_graph_add_edge(req: GraphEdgeV78Request, _=Depends(verify_token)):
    from .knowledge_graph_v78 import add_edge
    try: return add_edge(**req.model_dump())
    except KeyError as e: raise HTTPException(404, str(e))
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.9 — synthetic-only digital signal processing laboratory
class SignalExperimentV79Request(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    kind: str = Field(default="synthetic_eeg", max_length=40)
    sample_rate: int = Field(default=128, ge=16, le=512)
    duration: int = Field(default=4, ge=1, le=8)
    seed: int = Field(default=7, ge=0, le=1000000)
    filter_window: int = Field(default=3, ge=1, le=64)

@app.get("/api/v79/signal-lab/experiments")
def v79_list_experiments(limit: int = 50, _=Depends(verify_token)):
    from .signal_lab_v79 import list_experiments
    return {"experiments": list_experiments(limit)}

@app.post("/api/v79/signal-lab/experiments")
def v79_create_experiment(req: SignalExperimentV79Request, _=Depends(verify_token)):
    from .signal_lab_v79 import create_experiment
    try: return create_experiment(**req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v79/signal-lab/experiments/{experiment_id}")
def v79_get_experiment(experiment_id: str, _=Depends(verify_token)):
    from .signal_lab_v79 import get_experiment
    item=get_experiment(experiment_id)
    if not item: raise HTTPException(404, "Experimento não encontrado.")
    return item


# JARVIS 7.10 — visual analytics for synthetic signal experiments
class SignalCompareV710Request(BaseModel):
    experiment_ids: list[str] = Field(min_length=2, max_length=5)

@app.get("/api/v710/signal-lab/experiments/{experiment_id}/visualization")
def v710_signal_visualization(experiment_id: str, _=Depends(verify_token)):
    from .signal_visualization_v710 import visualization
    try: return visualization(experiment_id)
    except KeyError: raise HTTPException(404, "Experimento não encontrado.")

@app.post("/api/v710/signal-lab/compare")
def v710_signal_compare(req: SignalCompareV710Request, _=Depends(verify_token)):
    from .signal_visualization_v710 import compare_experiments
    try: return compare_experiments(req.experiment_ids)
    except KeyError: raise HTTPException(404, "Um dos experimentos não foi encontrado.")
    except ValueError as e: raise HTTPException(400, str(e))

# JARVIS 7.11 — supervised educational ML experiments on synthetic data only
class MLExperimentV711Request(BaseModel):
    name: str = Field(default="Comparação de classificadores sintéticos", min_length=1, max_length=160)
    samples_per_class: int = Field(default=30, ge=12, le=100)
    seed: int = Field(default=23, ge=0, le=1000000)

@app.post("/api/v711/ml-lab/experiments")
def v711_create_ml_experiment(req: MLExperimentV711Request, _=Depends(verify_token)):
    from .ml_research_v711 import run_experiment
    try: return run_experiment(**req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v711/ml-lab/experiments")
def v711_list_ml_experiments(limit: int = 50, _=Depends(verify_token)):
    from .ml_research_v711 import list_experiments
    return {"experiments": list_experiments(limit)}

@app.get("/api/v711/ml-lab/experiments/{experiment_id}")
def v711_get_ml_experiment(experiment_id: str, _=Depends(verify_token)):
    from .ml_research_v711 import get_experiment
    item=get_experiment(experiment_id)
    if not item: raise HTTPException(404, "Experimento não encontrado.")
    return item


# JARVIS 7.12 — educational bioinformatics with Biopython (user-supplied files only)
class BioinformaticsAnalyzeV712Request(BaseModel):
    sequence_text: str = Field(min_length=1, max_length=1_000_000)
    file_format: str = "fasta"
    save_to_library: bool = True

@app.get("/api/v712/bioinformatics/status")
def v712_bioinformatics_status(_=Depends(verify_token)):
    from .bioinformatics_v712 import status
    return status()

@app.post("/api/v712/bioinformatics/analyze")
def v712_bioinformatics_analyze(req: BioinformaticsAnalyzeV712Request, _=Depends(verify_token)):
    from .bioinformatics_v712 import analyze_text, save_analysis
    try:
        result = analyze_text(req.sequence_text, req.file_format)
        if req.save_to_library:
            result["saved"] = save_analysis(result)
        return result
    except RuntimeError as e: raise HTTPException(503, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v712/bioinformatics/records")
def v712_bioinformatics_records(limit: int = 50, _=Depends(verify_token)):
    from .bioinformatics_v712 import list_records
    return {"records": list_records(limit)}


# JARVIS 7.13 — sequence alignment and curated public database discovery
class PairwiseAlignmentV713Request(BaseModel):
    sequence_a: str = Field(min_length=1, max_length=10000)
    sequence_b: str = Field(min_length=1, max_length=10000)
    mode: str = "global"
    save: bool = True

class BioDatabaseSearchV713Request(BaseModel):
    provider: str = "uniprot"
    query: str = Field(min_length=2, max_length=180)
    limit: int = 10

@app.get("/api/v713/bioinformatics/status")
def v713_bio_status(_=Depends(verify_token)):
    from .bioinformatics_v713 import status
    return status()

@app.get("/api/v713/bioinformatics/resources")
def v713_bio_resources(_=Depends(verify_token)):
    from .bioinformatics_v713 import list_resources
    return list_resources()

@app.post("/api/v713/bioinformatics/search")
def v713_bio_search(req: BioDatabaseSearchV713Request, _=Depends(verify_token)):
    from .bioinformatics_v713 import search_database
    try: return search_database(req.provider, req.query, req.limit)
    except requests.RequestException as e: raise HTTPException(502, f"Falha na fonte externa: {type(e).__name__}")
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v713/bioinformatics/align")
def v713_bio_align(req: PairwiseAlignmentV713Request, _=Depends(verify_token)):
    from .bioinformatics_v713 import pairwise_align, save_alignment
    try:
        result=pairwise_align(req.sequence_a, req.sequence_b, req.mode)
        if req.save: result["saved"]=save_alignment(result)
        return result
    except RuntimeError as e: raise HTTPException(503, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v713/bioinformatics/alignments")
def v713_bio_alignments(limit: int=30, _=Depends(verify_token)):
    from .bioinformatics_v713 import list_alignments
    return {"alignments":list_alignments(limit)}


# JARVIS 7.14 — multiple sequence alignment and conservation analysis
class MultipleAlignmentV714Request(BaseModel):
    fasta: str = Field(min_length=1, max_length=100000)
    save: bool = True

@app.get("/api/v714/bioinformatics/msa/status")
def v714_msa_status(_=Depends(verify_token)):
    from .bioinformatics_v714 import status
    return status()

@app.post("/api/v714/bioinformatics/msa/analyze")
def v714_msa_analyze(req: MultipleAlignmentV714Request, _=Depends(verify_token)):
    from .bioinformatics_v714 import analyze_multiple_alignment, save_msa_metrics
    try:
        result = analyze_multiple_alignment(req.fasta)
        if req.save: result["saved"] = save_msa_metrics(result)
        return result
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v714/bioinformatics/msa/runs")
def v714_msa_runs(limit: int = 30, _=Depends(verify_token)):
    from .bioinformatics_v714 import list_msa_runs
    return {"runs": list_msa_runs(limit)}


# JARVIS 7.15 — descriptive protein sequence analysis (local, user-supplied data)
class ProteinAnalysisV715Request(BaseModel):
    sequence_text: str = Field(min_length=1, max_length=12000)
    save: bool = True

@app.get("/api/v715/bioinformatics/proteins/status")
def v715_protein_status(_=Depends(verify_token)):
    from .bioinformatics_v715 import status
    return status()

@app.post("/api/v715/bioinformatics/proteins/analyze")
def v715_protein_analyze(req: ProteinAnalysisV715Request, _=Depends(verify_token)):
    from .bioinformatics_v715 import analyze_protein, save_protein_metrics
    try:
        result = analyze_protein(req.sequence_text)
        if req.save:
            result["saved"] = save_protein_metrics(result)
        return result
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/v715/bioinformatics/proteins/analyses")
def v715_protein_analyses(limit: int = 30, _=Depends(verify_token)):
    from .bioinformatics_v715 import list_protein_analyses
    return {"analyses": list_protein_analyses(limit)}


# JARVIS 7.16 — literature-led carbon materials and genomics research map.
class CarbonResearchNoteV716Request(BaseModel):
    material_id: str = Field(min_length=1, max_length=80)
    question: str = Field(min_length=1, max_length=500)
    interpretation: str = Field(min_length=1, max_length=3000)
    evidence_level: str = "not_assessed"
    source_urls: list[str] = Field(default_factory=list, max_length=10)

@app.get("/api/v716/carbon-genomics/status")
def v716_carbon_status(_=Depends(verify_token)):
    from .carbon_genomics_v716 import status
    return status()

@app.get("/api/v716/carbon-genomics/catalog")
def v716_carbon_catalog(q: str | None = None, _=Depends(verify_token)):
    from .carbon_genomics_v716 import catalog
    return catalog(q)

@app.get("/api/v716/carbon-genomics/map/{material_id}")
def v716_carbon_map(material_id: str, _=Depends(verify_token)):
    from .carbon_genomics_v716 import research_map
    try:
        return research_map(material_id)
    except ValueError as e:
        raise HTTPException(404, str(e))

@app.post("/api/v716/carbon-genomics/notes")
def v716_carbon_save_note(req: CarbonResearchNoteV716Request, _=Depends(verify_token)):
    from .carbon_genomics_v716 import save_research_note
    try:
        return save_research_note(req.material_id, req.question, req.interpretation, req.evidence_level, req.source_urls)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/v716/carbon-genomics/notes")
def v716_carbon_notes(limit: int = 30, _=Depends(verify_token)):
    from .carbon_genomics_v716 import list_research_notes
    return {"notes": list_research_notes(limit)}


# JARVIS 7.17 — biopolymer genomics and biohybrid-carbon research workspace.
class BiopolymerNoteV717Request(BaseModel):
    topic_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=1, max_length=500)
    interpretation: str = Field(min_length=1, max_length=3000)
    evidence_level: str = "not_assessed"
    source_urls: list[str] = Field(default_factory=list, max_length=10)

@app.get("/api/v717/biopolymer/status")
def v717_biopolymer_status(_=Depends(verify_token)):
    from .biopolymer_genomics_v717 import status
    return status()

@app.get("/api/v717/biopolymer/catalog")
def v717_biopolymer_catalog(q: str | None = None, _=Depends(verify_token)):
    from .biopolymer_genomics_v717 import catalog
    return catalog(q)

@app.get("/api/v717/biopolymer/objective")
def v717_biopolymer_objective(_=Depends(verify_token)):
    from .biopolymer_genomics_v717 import objective
    return objective()

@app.get("/api/v717/biopolymer/map/{topic_id}")
def v717_biopolymer_map(topic_id: str, _=Depends(verify_token)):
    from .biopolymer_genomics_v717 import topic_map
    try:
        return topic_map(topic_id)
    except ValueError as e:
        raise HTTPException(404, str(e))

@app.post("/api/v717/biopolymer/notes")
def v717_biopolymer_save_note(req: BiopolymerNoteV717Request, _=Depends(verify_token)):
    from .biopolymer_genomics_v717 import save_note
    try:
        return save_note(req.topic_id, req.question, req.interpretation, req.evidence_level, req.source_urls)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/v717/biopolymer/notes")
def v717_biopolymer_notes(limit: int = 30, _=Depends(verify_token)):
    from .biopolymer_genomics_v717 import list_notes
    return {"notes": list_notes(limit)}


# JARVIS 7.18 — public multi-omics metadata discovery (link-based, no bulk downloads).
class OmicsQueryV718Request(BaseModel):
    query: str = Field(min_length=2, max_length=180)
    domain: str = "all"

@app.get("/api/v718/omics/status")
def v718_omics_status(_=Depends(verify_token)):
    from .multiomics_v718 import status
    return status()

@app.get("/api/v718/omics/sources")
def v718_omics_sources(_=Depends(verify_token)):
    from .multiomics_v718 import sources
    return sources()

@app.post("/api/v718/omics/query-links")
def v718_omics_query_links(req: OmicsQueryV718Request, _=Depends(verify_token)):
    from .multiomics_v718 import query_links
    try:
        return query_links(req.query, req.domain)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/v718/omics/records")
def v718_omics_save_record(req: dict, _=Depends(verify_token)):
    from .multiomics_v718 import save_record
    try:
        return save_record(req)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/v718/omics/records")
def v718_omics_records(limit: int = 50, _=Depends(verify_token)):
    from .multiomics_v718 import list_records
    return {"records": list_records(limit)}


# JARVIS 7.19 — virtual genetics research-lab planning and governance workspace.
class GeneticsLabProjectV719Request(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    objective: str = Field(min_length=10, max_length=2000)
    research_area: str = Field(min_length=2, max_length=100)
    data_scope: str = "public_or_synthetic"
    oversight_status: str = "not_reviewed"
    notes: str = Field(default="", max_length=3000)

@app.get("/api/v719/genetics-lab/status")
def v719_genetics_lab_status(_=Depends(verify_token)):
    from .genetics_lab_v719 import status
    return status()

@app.get("/api/v719/genetics-lab/framework")
def v719_genetics_lab_framework(_=Depends(verify_token)):
    from .genetics_lab_v719 import framework
    return framework()

@app.get("/api/v719/genetics-lab/training")
def v719_genetics_lab_training(_=Depends(verify_token)):
    from .genetics_lab_v719 import training
    return training()

@app.post("/api/v719/genetics-lab/projects")
def v719_genetics_lab_save(req: GeneticsLabProjectV719Request, _=Depends(verify_token)):
    from .genetics_lab_v719 import save_project
    try:
        return save_project(req.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/api/v719/genetics-lab/projects")
def v719_genetics_lab_projects(limit: int = 50, _=Depends(verify_token)):
    from .genetics_lab_v719 import list_projects
    return {"projects": list_projects(limit)}


# JARVIS 7.20 — evidence registry and research traceability.
class EvidenceProjectV720Request(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    question: str = Field(min_length=10, max_length=1500)
    research_area: str = Field(min_length=2, max_length=100)
    status: str = "planning"

class EvidenceItemV720Request(BaseModel):
    project_id: str = Field(min_length=1, max_length=64)
    item_type: str
    title: str = Field(min_length=3, max_length=250)
    source_url: str = Field(min_length=8, max_length=1000)
    identifier: str = Field(default="", max_length=200)
    evidence_level: str = "not_assessed"
    summary: str = Field(min_length=5, max_length=3000)
    limitations: str = Field(default="", max_length=2000)

class ClaimV720Request(BaseModel):
    project_id: str = Field(min_length=1, max_length=64)
    claim: str = Field(min_length=10, max_length=1200)
    evidence_item_ids: list[str] = Field(default_factory=list, max_length=20)
    confidence: str = "not_assessed"
    rationale: str = Field(min_length=5, max_length=2000)

@app.get("/api/v720/evidence/status")
def v720_evidence_status(_=Depends(verify_token)):
    from .research_evidence_v720 import status
    return status()

@app.post("/api/v720/evidence/projects")
def v720_evidence_create_project(req: EvidenceProjectV720Request, _=Depends(verify_token)):
    from .research_evidence_v720 import create_project
    try: return create_project(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v720/evidence/projects")
def v720_evidence_projects(limit: int = 50, _=Depends(verify_token)):
    from .research_evidence_v720 import list_projects
    return {"projects": list_projects(limit)}

@app.post("/api/v720/evidence/items")
def v720_evidence_create_item(req: EvidenceItemV720Request, _=Depends(verify_token)):
    from .research_evidence_v720 import add_evidence
    try: return add_evidence(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v720/evidence/items")
def v720_evidence_items(project_id: str, limit: int = 100, _=Depends(verify_token)):
    from .research_evidence_v720 import list_evidence
    return {"items": list_evidence(project_id, limit)}

@app.post("/api/v720/evidence/claims")
def v720_evidence_create_claim(req: ClaimV720Request, _=Depends(verify_token)):
    from .research_evidence_v720 import add_claim
    try: return add_claim(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v720/evidence/claims")
def v720_evidence_claims(project_id: str, limit: int = 100, _=Depends(verify_token)):
    from .research_evidence_v720 import list_claims
    return {"claims": list_claims(project_id, limit)}

@app.get("/api/v720/evidence/report/{project_id}")
def v720_evidence_report(project_id: str, _=Depends(verify_token)):
    from .research_evidence_v720 import project_report
    try: return project_report(project_id)
    except ValueError as e: raise HTTPException(404, str(e))


# JARVIS 7.21 — digital-only molecular and bioprocess research studio
class BioprocessRecordV721Request(BaseModel):
    record_type: str
    title: str = Field(min_length=3, max_length=250)
    identifier: str = Field(default="", max_length=200)
    source_url: str = Field(default="", max_length=1000)
    summary: str = Field(min_length=5, max_length=3000)
    limitations: str = Field(default="", max_length=2000)

class SyntheticModelV721Request(BaseModel):
    values: list[float] = Field(min_length=1, max_length=100)

@app.get("/api/v721/bioprocess/status")
def v721_status(_=Depends(verify_token)):
    from .bioprocess_studio_v721 import status
    return status()

@app.get("/api/v721/bioprocess/polymers")
def v721_polymers(_=Depends(verify_token)):
    from .bioprocess_studio_v721 import polymer_catalog
    return {"polymers": polymer_catalog()}

@app.post("/api/v721/bioprocess/records")
def v721_add_record(req: BioprocessRecordV721Request, _=Depends(verify_token)):
    from .bioprocess_studio_v721 import add_record
    try: return add_record(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v721/bioprocess/records")
def v721_list_records(limit: int = 100, _=Depends(verify_token)):
    from .bioprocess_studio_v721 import list_records
    return {"records": list_records(limit)}

@app.post("/api/v721/bioprocess/teaching-model")
def v721_teaching_model(req: SyntheticModelV721Request, _=Depends(verify_token)):
    from .bioprocess_studio_v721 import teaching_model
    try: return teaching_model(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

# JARVIS 7.23 — descriptive biomaterials catalog and evidence-aware comparison
class BiomaterialCompareV723Request(BaseModel):
    material_ids: list[str] = Field(min_length=2, max_length=5)

@app.get("/api/v723/biomaterials/catalog")
def v723_biomaterials_catalog(_=Depends(verify_token)):
    from .biomaterials_v723 import catalog
    return {"materials": catalog()}

@app.post("/api/v723/biomaterials/compare")
def v723_biomaterials_compare(req: BiomaterialCompareV723Request, _=Depends(verify_token)):
    from .biomaterials_v723 import compare
    try:
        return compare(req.material_ids)
    except ValueError as e:
        raise HTTPException(400, str(e))


# JARVIS 7.24 — traceable biomaterials lifecycle from genomics to bioprocessor requirements
class BiomaterialsProjectV724Request(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    objective: str = Field(min_length=10, max_length=1500)
    scope: str = Field(default="", max_length=1200)

class BiomaterialsRecordV724Request(BaseModel):
    project_id: str = Field(min_length=1, max_length=80)
    stage_id: str = Field(min_length=3, max_length=60)
    kind: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=3, max_length=220)
    description: str = Field(min_length=5, max_length=4000)
    evidence_class: str = "not_assessed"
    source_url: str = Field(default="", max_length=1000)
    identifier: str = Field(default="", max_length=200)
    limitations: str = Field(default="", max_length=2000)

# JARVIS 7.25 — software-only virtual embedded systems laboratory
class EmbeddedProjectV725Request(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    platform: str = Field(min_length=3, max_length=40)
    project_type: str = Field(default="other", max_length=60)
    objective: str = Field(min_length=10, max_length=1500)
    description: str = Field(default="", max_length=2000)

class EmbeddedArtifactV725Request(BaseModel):
    project_id: str = Field(min_length=1, max_length=80)
    kind: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=5, max_length=6000)
    evidence: str = Field(default="concept", max_length=40)
    source_url: str = Field(default="", max_length=1000)
    limitations: str = Field(default="", max_length=1500)

class EmbeddedSimulationV725Request(BaseModel):
    states: list[str] = Field(min_length=1, max_length=20)
    initial_state: str = Field(min_length=1, max_length=40)
    transitions: list[dict] = Field(default_factory=list, max_length=50)

# JARVIS 7.26 — synthetic telemetry and conceptual digital twin
class TelemetrySimulationV726Request(BaseModel):
    signal_name: str = Field(default="sinal_demo", min_length=1, max_length=60)
    points: int = Field(default=20, ge=3, le=200)
    baseline: float = Field(default=10, ge=-1000000, le=1000000)
    amplitude: float = Field(default=2, ge=0, le=1000000)
    lower_limit: float = Field(default=5, ge=-1000000, le=1000000)
    upper_limit: float = Field(default=15, ge=-1000000, le=1000000)
    window: int = Field(default=3, ge=1, le=20)

class DigitalTwinV726Request(BaseModel):
    states: list[str] = Field(min_length=1, max_length=15)
    initial_state: str = Field(min_length=1, max_length=40)
    transitions: list[dict] = Field(default_factory=list, max_length=40)

# JARVIS 7.27 — virtual instrumentation contracts
class InstrumentChannelV727Request(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    sensor_type: str = Field(min_length=2, max_length=40)
    platform: str = Field(min_length=2, max_length=40)
    interface: str = Field(min_length=2, max_length=40)
    unit: str = Field(min_length=1, max_length=20)

class InstrumentSeriesV727Request(BaseModel):
    channel_name: str = Field(min_length=2, max_length=80)
    unit: str = Field(default="", max_length=20)
    values: list[float] = Field(min_length=1, max_length=500)

# JARVIS 7.28 — virtual control and supervision
class ControlSimulationV728Request(BaseModel):
    states: list[str] = Field(min_length=1, max_length=20)
    initial_state: str = Field(min_length=1, max_length=40)
    transitions: list[dict] = Field(default_factory=list, max_length=60)
    event_sequence: list[str] = Field(default_factory=list, max_length=100)

class SupervisionEventV728Request(BaseModel):
    event_type: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=3, max_length=100)
    severity: str = Field(default="informational", min_length=3, max_length=30)

@app.get("/api/v725/embedded-lab/status")
def v725_embedded_status(_=Depends(verify_token)):
    from .embedded_lab_v725 import status
    return status()

@app.post("/api/v725/embedded-lab/projects")
def v725_embedded_create(req: EmbeddedProjectV725Request, _=Depends(verify_token)):
    from .embedded_lab_v725 import create_project
    try: return create_project(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v725/embedded-lab/projects")
def v725_embedded_list(limit: int = 100, _=Depends(verify_token)):
    from .embedded_lab_v725 import list_projects
    return {"projects": list_projects(limit)}

@app.post("/api/v725/embedded-lab/artifacts")
def v725_embedded_artifact(req: EmbeddedArtifactV725Request, _=Depends(verify_token)):
    from .embedded_lab_v725 import add_artifact
    try: return add_artifact(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v725/embedded-lab/report/{project_id}")
def v725_embedded_report(project_id: str, _=Depends(verify_token)):
    from .embedded_lab_v725 import report
    try: return report(project_id)
    except ValueError as e: raise HTTPException(404, str(e))

@app.post("/api/v725/embedded-lab/simulate-logic")
def v725_embedded_simulate(req: EmbeddedSimulationV725Request, _=Depends(verify_token)):
    from .embedded_lab_v725 import simulate_logic
    try: return simulate_logic(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v724/biomaterials-pipeline/status")
def v724_pipeline_status(_=Depends(verify_token)):
    from .biomaterials_pipeline_v724 import status
    return status()

@app.post("/api/v724/biomaterials-pipeline/projects")
def v724_pipeline_create(req: BiomaterialsProjectV724Request, _=Depends(verify_token)):
    from .biomaterials_pipeline_v724 import create_project
    try: return create_project(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v724/biomaterials-pipeline/projects")
def v724_pipeline_list(limit: int = 100, _=Depends(verify_token)):
    from .biomaterials_pipeline_v724 import list_projects
    return {"projects": list_projects(limit)}

@app.post("/api/v724/biomaterials-pipeline/records")
def v724_pipeline_add_record(req: BiomaterialsRecordV724Request, _=Depends(verify_token)):
    from .biomaterials_pipeline_v724 import add_record
    try: return add_record(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v724/biomaterials-pipeline/report/{project_id}")
def v724_pipeline_report(project_id: str, _=Depends(verify_token)):
    from .biomaterials_pipeline_v724 import project_report
    try: return project_report(project_id)
    except ValueError as e: raise HTTPException(404, str(e))


# JARVIS 7.26 — virtual telemetry and digital-twin sandbox
@app.get("/api/v726/virtual-twin/status")
def v726_virtual_twin_status(_=Depends(verify_token)):
    from .virtual_twin_v726 import status
    return status()

@app.post("/api/v726/virtual-twin/simulate-telemetry")
def v726_simulate_telemetry(req: TelemetrySimulationV726Request, _=Depends(verify_token)):
    from .virtual_twin_v726 import simulate_telemetry
    try: return simulate_telemetry(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v726/virtual-twin/simulate-state")
def v726_simulate_state(req: DigitalTwinV726Request, _=Depends(verify_token)):
    from .virtual_twin_v726 import simulate_twin
    try: return simulate_twin(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.27 — virtual instrumentation and acquisition metadata
@app.get("/api/v727/instrumentation/status")
def v727_instrumentation_status(_=Depends(verify_token)):
    from .instrumentation_lab_v727 import status
    return status()

@app.post("/api/v727/instrumentation/channel-contract")
def v727_channel_contract(req: InstrumentChannelV727Request, _=Depends(verify_token)):
    from .instrumentation_lab_v727 import channel_contract
    try: return channel_contract(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v727/instrumentation/validate-series")
def v727_validate_series(req: InstrumentSeriesV727Request, _=Depends(verify_token)):
    from .instrumentation_lab_v727 import validate_series
    try: return validate_series(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))


# JARVIS 7.28 — virtual control and supervision design sandbox
@app.get("/api/v728/control-supervision/status")
def v728_control_supervision_status(_=Depends(verify_token)):
    from .control_supervision_v728 import status
    return status()

@app.post("/api/v728/control-supervision/simulate")
def v728_control_supervision_simulate(req: ControlSimulationV728Request, _=Depends(verify_token)):
    from .control_supervision_v728 import simulate_state_machine
    try: return simulate_state_machine(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/v728/control-supervision/events")
def v728_control_supervision_event(req: SupervisionEventV728Request, _=Depends(verify_token)):
    from .control_supervision_v728 import review_event
    try: return review_event(req.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.get("/api/v728/control-supervision/requirements")
def v728_control_supervision_requirements(_=Depends(verify_token)):
    from .control_supervision_v728 import requirements_template
    return requirements_template()


# JARVIS 7.34 — Julia UI Automation, browser navigation, app adapters and voice avatar
@app.get("/api/v734/desktop/uia/elements")
def v734_uia_elements(_=Depends(verify_token)):
    from .desktop_agent_v734 import inspect_elements
    return inspect_elements()

@app.post("/api/v734/desktop/uia/invoke")
def v734_uia_invoke(req: UIAInvokeV734Request, _=Depends(verify_token)):
    from .desktop_agent_v734 import invoke_button
    try: return invoke_button(req.name, req.automation_id, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v734/browser/tabs")
def v734_browser_tabs(_=Depends(verify_token)):
    from .browser_navigation_v734 import list_tabs
    try: return list_tabs()
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v734/browser/activate-tab")
def v734_browser_activate_tab(req: BrowserTabV734Request, _=Depends(verify_token)):
    from .browser_navigation_v734 import activate_tab
    try: return activate_tab(req.index, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v734/browser/navigate-tab")
def v734_browser_navigate_tab(req: BrowserNavigateV734Request, _=Depends(verify_token)):
    from .browser_navigation_v734 import navigate_tab
    try: return navigate_tab(req.index, req.url, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v734/browser/form-preview")
def v734_browser_form_preview(index: int = 0, _=Depends(verify_token)):
    from .browser_navigation_v734 import preview_form
    try: return preview_form(index)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v734/browser/fill-previewed")
def v734_browser_fill_previewed(req: BrowserFormPreviewFillV734Request, _=Depends(verify_token)):
    from .browser_navigation_v734 import fill_previewed_fields
    try: return fill_previewed_fields(req.index, req.fields, req.confirmed)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v734/adapters/status")
def v734_adapters_status(_=Depends(verify_token)):
    from .desktop_agent_v734 import adapter_status
    return adapter_status()

@app.get("/api/v734/games/profiles")
def v734_game_profiles(_=Depends(verify_token)):
    from .game_accessibility_v734 import list_profiles
    return list_profiles()

@app.post("/api/v734/games/profile-key")
def v734_game_profile_key(req: GameKeyProfileV734Request, _=Depends(verify_token)):
    from .game_accessibility_v734 import validate_profile_key
    from .browser_game_agent_v733 import press_game_key
    try:
        validate_profile_key(req.profile_id, req.key)
        return press_game_key(req.game_id, req.key, req.confirmed, req.offline_single_player)
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))


# JARVIS 7.35 — supervised FreeCAD and Arduino workflows.
@app.get("/api/v735/freecad/status")
def v735_freecad_status(_=Depends(verify_token)):
    from .application_studio_v735 import freecad_status
    return freecad_status()

@app.get("/api/v735/freecad/projects")
def v735_freecad_projects(_=Depends(verify_token)):
    from .application_studio_v735 import list_freecad_projects
    return list_freecad_projects()

@app.post("/api/v735/freecad/open")
def v735_freecad_open(req: dict, _=Depends(verify_token)):
    from .application_studio_v735 import open_freecad_project
    try: return open_freecad_project(str(req.get("path","")), bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v735/freecad/prepare-operation")
def v735_freecad_prepare(req: dict, _=Depends(verify_token)):
    from .application_studio_v735 import prepare_freecad_operation
    try: return prepare_freecad_operation(str(req.get("operation","")), req.get("params",{}), bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v735/arduino/projects")
def v735_arduino_projects(_=Depends(verify_token)):
    from .application_studio_v735 import arduino_projects
    return arduino_projects()

@app.post("/api/v735/arduino/organization-plan")
def v735_arduino_plan(req: dict, _=Depends(verify_token)):
    from .application_studio_v735 import arduino_organization_plan
    try: return arduino_organization_plan(str(req.get("project_path","")))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v735/arduino/compile")
def v735_arduino_compile(req: dict, _=Depends(verify_token)):
    from .application_studio_v735 import compile_arduino_project
    try: return compile_arduino_project(str(req.get("project_path","")), str(req.get("fqbn","")), bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))


@app.post("/api/v735/freecad/prepare-inspection")
def v735_freecad_inspection(req: dict, _=Depends(verify_token)):
    from .application_studio_v735 import prepare_freecad_inspection
    try: return prepare_freecad_inspection(bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400, str(exc))


# JARVIS 7.36 — structured CAD, Arduino diagnostics and operational memory.
@app.post("/api/v736/freecad/inspect")
def v736_freecad_inspect(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import freecad_document_inspection
    try: return freecad_document_inspection(bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400,str(exc))

@app.get("/api/v736/freecad/inspection-report")
def v736_freecad_inspection_report(path: str, _=Depends(verify_token)):
    from .application_studio_v736 import read_freecad_inspection
    try: return read_freecad_inspection(path)
    except (ValueError, PermissionError, RuntimeError, OSError, json.JSONDecodeError) as exc: raise HTTPException(400,str(exc))

@app.post("/api/v736/freecad/parametric-change")
def v736_freecad_parametric_change(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import prepare_cad_change
    try: return prepare_cad_change(str(req.get("object_name","")),str(req.get("operation","")),req.get("parameters",{}),bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400,str(exc))

@app.post("/api/v736/freecad/sketch")
def v736_freecad_sketch(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import prepare_sketch
    try: return prepare_sketch(str(req.get("kind","")),req.get("dimensions",{}),bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError) as exc: raise HTTPException(400,str(exc))

@app.get("/api/v736/arduino/source")
def v736_arduino_source(path: str, _=Depends(verify_token)):
    from .application_studio_v736 import arduino_source_preview
    try: return arduino_source_preview(path)
    except (ValueError, PermissionError, RuntimeError, OSError) as exc: raise HTTPException(400,str(exc))

@app.get("/api/v736/arduino/libraries")
def v736_arduino_libraries(path: str, _=Depends(verify_token)):
    from .application_studio_v736 import arduino_library_analysis
    try: return arduino_library_analysis(path)
    except (ValueError, PermissionError, RuntimeError, OSError) as exc: raise HTTPException(400,str(exc))

@app.post("/api/v736/arduino/open")
def v736_arduino_open(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import arduino_open_project
    try: return arduino_open_project(str(req.get("project_path","")),bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError, OSError) as exc: raise HTTPException(400,str(exc))

@app.post("/api/v736/arduino/compile-diagnostics")
def v736_arduino_compile(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import arduino_compile_diagnostics
    try: return arduino_compile_diagnostics(str(req.get("project_path","")),str(req.get("fqbn","")),bool(req.get("confirmed",False)))
    except (ValueError, PermissionError, RuntimeError, OSError) as exc: raise HTTPException(400,str(exc))

@app.post("/api/v736/tasks")
def v736_task_create(req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import create_operational_task
    try: return create_operational_task(str(req.get("title","")),str(req.get("goal","")))
    except ValueError as exc: raise HTTPException(400,str(exc))

@app.get("/api/v736/tasks/{task_id}")
def v736_task_get(task_id: str, _=Depends(verify_token)):
    from .application_studio_v736 import get_operational_task
    try: return get_operational_task(task_id)
    except ValueError as exc: raise HTTPException(404,str(exc))

@app.post("/api/v736/tasks/{task_id}/events")
def v736_task_event(task_id: str, req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import add_operational_event
    try: return add_operational_event(task_id,str(req.get("event_type","note")),str(req.get("app","JARVIS")),str(req.get("summary","")),str(req.get("artifact","")),req.get("metadata",{}))
    except ValueError as exc: raise HTTPException(400,str(exc))

@app.patch("/api/v736/tasks/{task_id}")
def v736_task_update(task_id: str, req: dict, _=Depends(verify_token)):
    from .application_studio_v736 import update_operational_task
    try: return update_operational_task(task_id,req.get("status"),req.get("context"))
    except ValueError as exc: raise HTTPException(400,str(exc))

# JARVIS 7.37 — advanced engineering workflow.
@app.post('/api/v737/freecad/review')
def v737_freecad_review(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import prepare_cad_review
    try: return prepare_cad_review(bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))

@app.post('/api/v737/freecad/constrained-sketch')
def v737_freecad_constrained_sketch(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import prepare_constrained_sketch
    try: return prepare_constrained_sketch(str(req.get('kind','')),req.get('dimensions',{}),bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))

@app.post('/api/v737/julia/prepare-rig')
def v737_julia_prepare_rig(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import prepare_julia_blender_rig
    try: return prepare_julia_blender_rig(bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))

@app.post('/api/v737/engineering/workflow')
def v737_engineering_workflow(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import create_engineering_workflow
    try: return create_engineering_workflow(str(req.get('title','')),str(req.get('goal','')),str(req.get('cad_path','')),str(req.get('arduino_path','')),bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))

@app.post('/api/v737/engineering/report')
def v737_engineering_report(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import consolidate_engineering_report
    try: return consolidate_engineering_report(str(req.get('task_id','')),bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))

@app.post('/api/v737/freecad/3d-preview')
def v737_freecad_3d_preview(req: dict, _=Depends(verify_token)):
    from .application_studio_v737 import prepare_3d_change_preview
    try: return prepare_3d_change_preview(str(req.get('object_name','')),str(req.get('operation','')),req.get('parameters',{}),bool(req.get('confirmed',False)))
    except (ValueError,PermissionError,RuntimeError,OSError) as exc: raise HTTPException(400,str(exc))


# JARVIS 7.38 — OpenJarvis bridge and mobile-facing capability status.
class OpenJarvisAskV738Request(BaseModel):
    message: str = Field(min_length=1, max_length=8000)

@app.get("/api/v738/openjarvis/status")
def openjarvis_status_v738(_=Depends(verify_token)):
    return openjarvis_bridge_v738.status()

@app.post("/api/v738/openjarvis/ask")
def openjarvis_ask_v738(req: OpenJarvisAskV738Request, _=Depends(verify_token)):
    try:
        result = openjarvis_bridge_v738.ask(req.message)
        if not result.get("ok"):
            raise HTTPException(502, result.get("error", "Falha no OpenJarvis."))
        return result
    except ValueError as e:
        raise HTTPException(400, str(e))
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except TimeoutError as e:
        raise HTTPException(504, str(e))

@app.get("/api/v738/mobile/capabilities")
def mobile_capabilities_v738():
    # Public, non-sensitive feature manifest; device sessions remain separately scoped.
    return {"version":"7.38.0", "client":"PWA_or_Capacitor",
            "capabilities":["chat_via_authenticated_session", "engineering_task_status",
                            "manual_file_exchange", "explicit_pairing", "encrypted_sync"],
            "not_available":["background_microphone", "silent_screen_capture",
                              "unrestricted_app_control", "automatic_sms_or_call_access"],
            "transport":"HTTPS_required_for_pairing", "pairing_endpoint":"/api/v4/devices/pair"}


# JARVIS 7.39 — Julia sessions shared across authenticated Windows/Android clients.
class JuliaSessionCreateV739(BaseModel):
    title: str = Field(default="Conversa com Julia", min_length=1, max_length=120)
    device: str = Field(default="unknown", max_length=80)
class JuliaTurnV739(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    device: str = Field(default="unknown", max_length=80)
class JuliaContextV739(BaseModel):
    context: dict
    confirmed: bool = False
class JuliaCloseV739(BaseModel):
    confirmed: bool = False

@app.get("/api/v739/julia/sessions")
def julia_sessions_v739(_=Depends(verify_token)):
    return {"sessions": julia_conversation_v739.list_sessions()}

@app.post("/api/v739/julia/sessions")
def julia_create_session_v739(req: JuliaSessionCreateV739, _=Depends(verify_token)):
    return julia_conversation_v739.create_session(req.title, req.device)

@app.get("/api/v739/julia/sessions/{session_id}")
def julia_get_session_v739(session_id: str, _=Depends(verify_token)):
    try: return julia_conversation_v739.get_session(session_id)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v739/julia/sessions/{session_id}/turn")
def julia_turn_v739(session_id: str, req: JuliaTurnV739, _=Depends(verify_token)):
    try:
        julia_conversation_v739.append_message(session_id, "user", req.message, req.device)
        result = openjarvis_bridge_v738.ask(req.message)
        if not result.get("ok"):
            raise HTTPException(502, result.get("error", "Falha no OpenJarvis."))
        julia_conversation_v739.append_message(session_id, "assistant", result.get("response", ""), req.device)
        return {"ok": True, "session_id": session_id, "response": result.get("response", ""), "engine": result.get("engine", "OpenJarvis"), "device": req.device}
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))
    except RuntimeError as exc: raise HTTPException(503, str(exc))
    except TimeoutError as exc: raise HTTPException(504, str(exc))

@app.put("/api/v739/julia/sessions/{session_id}/context")
def julia_context_v739(session_id: str, req: JuliaContextV739, _=Depends(verify_token)):
    try: return julia_conversation_v739.save_context(session_id, req.context, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v739/julia/sessions/{session_id}/close")
def julia_close_v739(session_id: str, req: JuliaCloseV739, _=Depends(verify_token)):
    try: return julia_conversation_v739.close_session(session_id, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.get("/api/v739/julia/voice-capabilities")
def julia_voice_capabilities_v739(_=Depends(verify_token)):
    return {"speech_output": "browser_speech_synthesis_if_supported", "speech_input": "browser_speech_recognition_after_explicit_user_action_if_supported", "always_listening": False, "audio_upload": False, "server_recording": False, "language": "pt-BR", "note": "O áudio permanece no navegador; disponibilidade depende do navegador e do sistema."}


# JARVIS 7.40 — supervised Julia workspace orchestration.
class JuliaWorkflowCreateV740(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    kind: str = "engineering"
    project_ref: str = Field(default="", max_length=240)
    created_by: str = Field(default="user", max_length=80)
class JuliaWorkflowApprovalV740(BaseModel):
    confirmed: bool = False
class JuliaWorkflowCompleteV740(BaseModel):
    notes: str = Field(default="", max_length=4000)
    confirmed: bool = False
class JuliaWorkflowArtifactV740(BaseModel):
    step_key: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=4000)
    uri: str = Field(default="", max_length=500)

@app.get("/api/v740/julia/workflows")
def julia_workflows_v740(_=Depends(verify_token)):
    return {"workflows": julia_workspace_v740.list_workflows()}

@app.post("/api/v740/julia/workflows")
def julia_create_workflow_v740(req: JuliaWorkflowCreateV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.create_workflow(req.title, req.kind, req.project_ref, req.created_by)
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v740/julia/workflows/{workflow_id}")
def julia_get_workflow_v740(workflow_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v740.get_workflow(workflow_id)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v740/julia/workflows/{workflow_id}/steps/{step_key}/approve")
def julia_approve_step_v740(workflow_id: str, step_key: str, req: JuliaWorkflowApprovalV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.approve_step(workflow_id, step_key, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v740/julia/workflows/{workflow_id}/steps/{step_key}/complete")
def julia_complete_step_v740(workflow_id: str, step_key: str, req: JuliaWorkflowCompleteV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.complete_step(workflow_id, step_key, req.notes, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v740/julia/workflows/{workflow_id}/artifacts")
def julia_add_artifact_v740(workflow_id: str, req: JuliaWorkflowArtifactV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.add_artifact(workflow_id, req.step_key, req.name, req.description, req.uri)
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v740/julia/workflows/{workflow_id}/pause")
def julia_pause_workflow_v740(workflow_id: str, req: JuliaWorkflowApprovalV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.pause_workflow(workflow_id, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.post("/api/v740/julia/workflows/{workflow_id}/resume")
def julia_resume_workflow_v740(workflow_id: str, req: JuliaWorkflowApprovalV740, _=Depends(verify_token)):
    try: return julia_workspace_v740.resume_workflow(workflow_id, req.confirmed)
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v740/julia/workflows/{workflow_id}/report")
def julia_workflow_report_v740(workflow_id: str, _=Depends(verify_token)):
    try: return PlainTextResponse(julia_workspace_v740.report_markdown(workflow_id), media_type="text/markdown")
    except ValueError as exc: raise HTTPException(400, str(exc))
    except KeyError as exc: raise HTTPException(404, str(exc))


# JARVIS 7.41 — Julia multimodal, supervised Windows desktop and Android handoff.
@app.get("/api/v741/julia/capabilities")
def v741_capabilities(_=Depends(verify_token)):
    return julia_multimodal_v741.multimodal_capabilities()

@app.get("/api/v741/desktop/status")
def v741_desktop_status(_=Depends(verify_token)):
    return julia_multimodal_v741.desktop_status()

@app.post("/api/v741/desktop/prepare-launch")
def v741_prepare_launch(req: dict, _=Depends(verify_token)):
    try: return julia_multimodal_v741.prepare_launch(str(req.get("app_key", "")))
    except (ValueError, PermissionError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v741/desktop/confirm-launch")
def v741_confirm_launch(req: dict, _=Depends(verify_token)):
    try: return julia_multimodal_v741.confirm_launch(str(req.get("ticket_id", "")), bool(req.get("confirmed", False)))
    except (ValueError, PermissionError, RuntimeError, OSError, KeyError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v741/android/intents")
def v741_android_intents(_=Depends(verify_token)):
    return julia_multimodal_v741.android_intent_catalog()

@app.post("/api/v741/android/notifications")
def v741_queue_notification(req: dict, _=Depends(verify_token)):
    try: return julia_multimodal_v741.queue_notification(req.get("title", ""), req.get("body", ""), req.get("device_id", ""))
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v741/android/notifications")
def v741_pending_notifications(device_id: str = "", _=Depends(verify_token)):
    return {"notifications": julia_multimodal_v741.pending_notifications(device_id)}

@app.post("/api/v741/android/notifications/{notification_id}/ack")
def v741_ack_notification(notification_id: str, _=Depends(verify_token)):
    return julia_multimodal_v741.acknowledge_notification(notification_id)

@app.post("/api/v741/android/files")
def v741_share_file(req: dict, _=Depends(verify_token)):
    try: return julia_multimodal_v741.save_mobile_file(req.get("name", ""), req.get("mime", ""), req.get("data_base64", ""))
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v741/android/files")
def v741_list_files(_=Depends(verify_token)):
    return {"files": julia_multimodal_v741.list_mobile_files()}


@app.get("/api/v743/julia/capabilities")
def v743_capabilities(_=Depends(verify_token)):
    return julia_workspace_v743.capabilities()

@app.post("/api/v743/desktop/workflow-invoke/prepare")
def v743_prepare_workflow_invoke(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v743.prepare_linked_uia(str(req.get("workflow_id","")),str(req.get("step_id","")),req.get("title",""),int(req.get("process_id",0)),req.get("automation_id",""),req.get("control_type","Button"))
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/desktop/workflow-invoke/{ticket_id}/confirm")
def v743_confirm_workflow_invoke(ticket_id: str, req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v743.confirm_linked_uia(ticket_id,bool(req.get("confirmed",False)))
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/memory/upload")
def v743_upload_and_index(req: dict, _=Depends(verify_token)):
    try:
        saved=julia_multimodal_v741.save_mobile_file(req.get("name",""),req.get("mime",""),req.get("data_base64",""))
        indexed=julia_workspace_v743.index_local_document(str(ROOT/'data'/'mobile_shared'/f"{saved['file_id']}_{saved['name']}"),req.get("task_id",""),req.get("permission","private"))
        return {"file":saved,"index":indexed}
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/memory/index")
def v743_index_document(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v743.index_local_document(req.get("uri",""),req.get("task_id",""),req.get("permission","private"))
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/android/files/import")
def v743_import_android_file(req: dict, _=Depends(verify_token)):
    try:
        saved=julia_multimodal_v741.save_mobile_file(req.get("name",""),req.get("mime",""),req.get("data_base64",""))
        indexed=julia_workspace_v743.index_local_document(str(ROOT/'data'/'mobile_shared'/f"{saved['file_id']}_{saved['name']}"),req.get("workflow_id",""),req.get("permission","private"))
        return {"file":saved,"index":indexed}
    except Exception as e: raise HTTPException(400,str(e))

@app.get("/api/v743/memory/search")
def v743_search_memory(q: str, task_id: str = "", limit: int = 12, _=Depends(verify_token)):
    try: return julia_workspace_v743.search_memory(q,task_id,limit)
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/orchestrator/workflows/{workflow_id}/plan")
def v743_plan_workflow(workflow_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v744.plan_tools_for_goal(workflow_id)
    except Exception as e: raise HTTPException(400,str(e))

@app.get("/api/v743/orchestrator/runs/{run_id}")
def v743_get_run(run_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v743.run_status(run_id)
    except Exception as e: raise HTTPException(404,str(e))

@app.post("/api/v743/orchestrator/recover")
def v743_recover_runs(_=Depends(verify_token)):
    return julia_workspace_v743.recover_interrupted_runs()

@app.post("/api/v743/orchestrator/runs/{run_id}/resume")
def v743_resume_run(run_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v743.resume_run(run_id)
    except Exception as e: raise HTTPException(400,str(e))

@app.patch("/api/v743/orchestrator/runs/{run_id}")
def v743_update_run(run_id: str, req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v743.update_run(run_id,req.get("status","paused"),req.get("error",""))
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/api/v743/android/results")
def v743_android_result(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v743.record_android_result(req.get("device_id",""),req.get("workflow_id",""),req.get("result",{}))
    except Exception as e: raise HTTPException(400,str(e))


# JARVIS 7.42 — Windows UIA, multimodal references and durable orchestration.
@app.get("/api/v742/julia/capabilities")
def v742_capabilities(_=Depends(verify_token)):
    return julia_workspace_v742.capabilities()

@app.get("/api/v742/desktop/windows")
def v742_desktop_windows(_=Depends(verify_token)):
    try: return julia_workspace_v742.inspect_windows()
    except RuntimeError as exc: raise HTTPException(501, str(exc))

@app.post("/api/v742/desktop/controls")
def v742_desktop_controls(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.inspect_controls(req.get("title", ""), int(req.get("process_id", 0)))
    except (RuntimeError, ValueError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v742/desktop/prepare-invoke")
def v742_prepare_invoke(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.prepare_uia_invoke(req.get("title", ""), int(req.get("process_id", 0)), req.get("automation_id", ""), req.get("control_type", "Button"))
    except (RuntimeError, ValueError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v742/desktop/confirm-invoke")
def v742_confirm_invoke(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.confirm_uia_invoke(req.get("ticket_id", ""), bool(req.get("confirmed", False)))
    except (RuntimeError, ValueError, KeyError) as exc: raise HTTPException(400, str(exc))

@app.post("/api/v742/memory/references")
def v742_add_reference(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.add_memory_reference(req.get("kind", "document"), req.get("title", ""), req.get("uri", ""), req.get("sha256", ""), req.get("task_id", ""), req.get("device_scope", "private"))
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v742/memory/references")
def v742_list_references(task_id: str = "", device_scope: str = "owner", _=Depends(verify_token)):
    return {"references": julia_workspace_v742.list_memory_references(task_id, "paired_device")}

@app.post("/api/v742/julia/workflows")
def v742_create_workflow(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.create_workflow(req.get("title", ""), req.get("goal", ""), req.get("steps", []))
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.get("/api/v742/julia/workflows/{workflow_id}")
def v742_get_workflow(workflow_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v742.get_workflow(workflow_id)
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/api/v742/julia/workflows/{workflow_id}/steps/{step_id}/checkpoint")
def v742_checkpoint(workflow_id: str, step_id: str, req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v742.checkpoint(workflow_id, step_id, req.get("status", "in_progress"), req.get("notes", ""), req.get("artifact_ref", ""))
    except (ValueError, KeyError) as exc: raise HTTPException(400, str(exc))

@app.get("/api/v742/julia/workflows/{workflow_id}/report")
def v742_report(workflow_id: str, _=Depends(verify_token)):
    try: return PlainTextResponse(julia_workspace_v742.workflow_report(workflow_id), media_type="text/markdown")
    except KeyError as exc: raise HTTPException(404, str(exc))


# JARVIS 7.44 local vector memory and durable mobile event queue
@app.get("/api/v744/capabilities")
def v744_capabilities(_=Depends(verify_token)):
    return julia_workspace_v744.capabilities()
@app.get("/api/v744/memory/semantic-search")
def v744_semantic_search(q: str, task_id: str = "", limit: int = 10, _=Depends(verify_token)):
    try: return julia_workspace_v744.semantic_search(q,task_id,limit)
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/api/v744/android/events")
def v744_enqueue_event(req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v744.enqueue_mobile_event(req.get("device_id",""),req.get("type",""),req.get("payload",{}),req.get("event_id",""))
    except Exception as e: raise HTTPException(400,str(e))
@app.get("/api/v744/android/events")
def v744_pull_events(device_id: str, limit: int = 50, _=Depends(verify_token)):
    return julia_workspace_v744.pull_mobile_events(device_id,limit)
@app.post("/api/v744/android/events/ack")
def v744_ack_events(req: dict, _=Depends(verify_token)):
    return julia_workspace_v744.ack_mobile_events(req.get("device_id",""),req.get("event_ids",[]))


# JARVIS 7.45 local neural retrieval and supervised step execution
@app.get("/api/v745/capabilities")
def v745_capabilities(_=Depends(verify_token)):
    return julia_workspace_v745.capabilities()
@app.get("/api/v745/memory/semantic-search")
def v745_semantic_search(q: str, task_id: str = "", limit: int = 10, _=Depends(verify_token)):
    try: return julia_workspace_v745.semantic_search(q,task_id,limit)
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/api/v745/orchestrator/runs/{run_id}/steps/{step_id}/prepare")
def v745_prepare_step(run_id: str, step_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v745.prepare_step(run_id,step_id)
    except KeyError as e: raise HTTPException(404,str(e))
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/api/v745/orchestrator/runs/{run_id}/steps/{step_id}/execute")
def v745_execute_step(run_id: str, step_id: str, req: dict, _=Depends(verify_token)):
    try: return julia_workspace_v745.execute_step(run_id,step_id,req.get("approval_id",""),bool(req.get("approved",False)),req.get("params",{}))
    except KeyError as e: raise HTTPException(404,str(e))
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/api/v745/orchestrator/runs/{run_id}/steps/{step_id}/resume")
def v745_resume_step(run_id: str, step_id: str, _=Depends(verify_token)):
    try: return julia_workspace_v745.resume_step(run_id,step_id)
    except Exception as e: raise HTTPException(400,str(e))


# Device-scoped Android sync endpoints: token resolves to the paired device, not global admin token.
def _v745_device(authorization: str = Header(default="")):
    token=authorization.removeprefix("Bearer ").strip()
    device=device_sync.authenticate_device(token)
    if not device: raise HTTPException(401,"Sessão de dispositivo inválida ou revogada.")
    return device
@app.get("/api/v745/android/events")
def v745_android_pull(limit: int = 50, device=Depends(_v745_device)):
    return julia_workspace_v744.pull_mobile_events(device["device_id"],limit)
@app.post("/api/v745/android/events/ack")
def v745_android_ack(req: dict, device=Depends(_v745_device)):
    return julia_workspace_v744.ack_mobile_events(device["device_id"],req.get("event_ids",[]))
@app.post("/api/v745/android/events")
def v745_android_push(req: dict, device=Depends(_v745_device)):
    try: return julia_workspace_v744.enqueue_mobile_event(device["device_id"],req.get("type","workflow_result"),req.get("payload",{}),req.get("event_id",""))
    except Exception as e: raise HTTPException(400,str(e))
