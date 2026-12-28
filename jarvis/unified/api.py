from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from ..security import verify_token
from ..database import connect, audit
from .departments import DEPARTMENTS
from .router import route_request
from .integrations import integration_status
from .avatar import get_profile, save_profile

router = APIRouter(prefix="/api/v4", tags=["JARVIS 4.1"], dependencies=[Depends(verify_token)])

class RouteRequest(BaseModel):
    text: str = Field(min_length=1, max_length=12000)
    department: str | None = None
    action: str = "assist"

class AvatarRequest(BaseModel):
    model_uri: str = Field(default="", max_length=500)
    outfit_id: str = Field(default="academic-casual", max_length=80)
    hair_id: str = Field(default="custom", max_length=80)
    body_preset: str = Field(default="humanoid", max_length=80)
    expression_intensity: float = Field(default=0.7, ge=0, le=1)
    gesture_intensity: float = Field(default=0.6, ge=0, le=1)
    personality: str = "hybrid"
    voice_id: str = "pt-br-neutral-01"

@router.get("/architecture")
def architecture():
    return {
        "version": "5.5.0",
        "principle": "one orchestration core, replaceable specialist services",
        "systems": {
            "jarvis": "identity, memory, permissions, API, avatar and orchestration",
            "nomad": "offline library, courses and optional RAG knowledge appliance",
            "mirofish": "isolated multi-agent scenario simulation",
            "existing_modules": "media generation, TripoSplat, engineering, cloud compute and agents remain in JARVIS 3.7",
            "research_core": "Crossref/OpenAlex discovery, RIS/BibTeX and Zotero import, project library, review protocols and auditable screening",
            "optional_tools": "Browser Use public academic browsing policy and Supervision annotation adapter; inactive until explicit setup",
        },
        "integration_status": integration_status(),
    }

@router.get("/departments")
def departments():
    return [{"id": d.id, "title": d.title, "description": d.description,
             "capabilities": list(d.capabilities), "review_required": d.review_required}
            for d in DEPARTMENTS]

@router.post("/route")
def route(body: RouteRequest):
    try:
        result = route_request(body.text, body.department, body.action)
        audit("v41_route", f"{result['department']['id']}:{body.action}")
        return result
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    except PermissionError as exc:
        raise HTTPException(403, str(exc))

@router.get("/integrations")
def integrations():
    return integration_status()

@router.get("/avatar")
def avatar_profile():
    return get_profile(connect)

@router.put("/avatar")
def update_avatar(body: AvatarRequest):
    if body.personality != "hybrid":
        raise HTTPException(422, "Nesta configuração aprovada, a personalidade padrão é hybrid.")
    if not body.voice_id.startswith("pt-br-"):
        raise HTTPException(422, "Selecione um perfil de voz pt-BR conhecido.")
    current = get_profile(connect)
    profile = {**current, **body.model_dump()}
    saved = save_profile(connect, profile)
    audit("v41_avatar_profile_updated", "Perfil visual e de voz atualizado")
    return saved


# Academic Research Skills integration: native JARVIS control plane.
from ..academic_research.ars_connector import discover_ars
from ..academic_research.pipeline import create_project, list_projects, get_project, record_checkpoint


class AcademicProjectRequest(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    research_question: str = Field(min_length=10, max_length=3000)
    metadata: dict = Field(default_factory=dict)

class AcademicCheckpointRequest(BaseModel):
    decision: str
    note: str = Field(default="", max_length=4000)
    artifacts: list = Field(default_factory=list, max_length=100)
    integrity_verdict: str | None = None

@router.get("/academic/ars")
def academic_ars_status():
    return discover_ars()

@router.get("/academic/projects")
def academic_projects():
    return list_projects()

@router.post("/academic/projects")
def academic_project_create(body: AcademicProjectRequest):
    project = create_project(body.title, body.research_question, body.metadata)
    audit("academic_project_created", project["id"])
    return project

@router.get("/academic/projects/{project_id}")
def academic_project_detail(project_id: str):
    project = get_project(project_id)
    if project is None:
        raise HTTPException(404, "Projeto acadêmico não encontrado.")
    return project

@router.post("/academic/projects/{project_id}/checkpoint")
def academic_project_checkpoint(project_id: str, body: AcademicCheckpointRequest):
    try:
        result = record_checkpoint(project_id, body.decision, body.note,
                                  body.artifacts, body.integrity_verdict)
        audit("academic_checkpoint", f"{project_id}:{result['current_stage']}:{body.decision}")
        return result
    except KeyError as exc:
        raise HTTPException(404, str(exc))
    except PermissionError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


# JARVIS 4.3: educational finance and optional companion adapters.
from ..finance_education import compound_scenario, finance_status
from .external_capabilities import external_capability_status

class CompoundScenarioRequest(BaseModel):
    initial_amount: float = Field(ge=0, le=1000000000)
    monthly_contribution: float = Field(ge=0, le=10000000)
    annual_rate_pct: float = Field(ge=-50, le=100)
    years: int = Field(ge=1, le=80)
    annual_fee_pct: float = Field(default=0, ge=0, le=10)
    inflation_pct: float = Field(default=0, ge=-10, le=30)

@router.get("/finance")
def finance_capabilities():
    return finance_status()

@router.post("/finance/compound-scenario")
def finance_compound_scenario(body: CompoundScenarioRequest):
    try:
        result = compound_scenario(**body.model_dump())
        audit("finance_educational_scenario", "Cálculo hipotético; sem ativo real ou ordem financeira")
        return result
    except ValueError as exc:
        raise HTTPException(422, str(exc))

@router.get("/external-capabilities")
def external_capabilities():
    return external_capability_status()


class OpenJarvisChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    model: str | None = Field(default=None, max_length=160)
    confirmed: bool = False

@router.post("/openjarvis/chat")
def openjarvis_chat(body: OpenJarvisChatRequest):
    """Send only this explicitly confirmed message to the local simple-chat service."""
    if not body.confirmed:
        raise HTTPException(400, "Confirme o envio desta mensagem ao OpenJarvis local.")
    from .. import openjarvis_connector
    try:
        result = openjarvis_connector.chat(body.message, body.model)
        audit("openjarvis_local_chat", f"model={result['model']};history_forwarded=false;tools=false")
        return result
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    except openjarvis_connector.OpenJarvisUnavailable as exc:
        raise HTTPException(503, str(exc))


# JARVIS 4.4: núcleo bibliográfico e políticas de ferramentas especializadas.
from ..academic_research.catalog import (
    search_literature, list_records as list_bibliographic_records,
    get_record as get_bibliographic_record, save_record as save_bibliographic_record,
    export_records as export_bibliographic_records,
)
from .browser_research import browser_research_status
from ..vision_supervision import supervision_status

class LiteratureSearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    provider: str = Field(default="both")
    rows: int = Field(default=10, ge=1, le=25)
    project_id: str | None = Field(default=None, max_length=80)

class BibliographicRecordRequest(BaseModel):
    title: str = Field(min_length=1, max_length=1000)
    doi: str | None = Field(default=None, max_length=300)
    authors: list = Field(default_factory=list, max_length=100)
    year: int | None = Field(default=None, ge=1400, le=2200)
    venue: str = Field(default="", max_length=500)
    abstract: str = Field(default="", max_length=12000)
    url: str | None = Field(default=None, max_length=2000)
    project_id: str | None = Field(default=None, max_length=80)

@router.post("/academic/literature/search")
def academic_literature_search(body: LiteratureSearchRequest):
    try:
        result = search_literature(body.query, body.provider, body.rows, body.project_id)
        audit("academic_literature_search", f"providers={','.join(result['providers'])};count={result['count']}")
        return result
    except KeyError as exc:
        raise HTTPException(404, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))

@router.get("/academic/literature")
def academic_literature_list(project_id: str | None = None, limit: int = 100):
    return {"records": list_bibliographic_records(project_id, max(1, min(limit, 250)))}

@router.get("/academic/literature/export")
def academic_literature_export(format: str = "ris", project_id: str | None = None):
    from fastapi.responses import PlainTextResponse
    try:
        content = export_bibliographic_records(format, project_id)
        audit("academic_literature_export", f"format={format};project={project_id or 'all'}")
        return PlainTextResponse(content, media_type="text/plain; charset=utf-8",
                                 headers={"Content-Disposition": f"attachment; filename=jarvis-literature.{format.lower()}"})
    except ValueError as exc:
        raise HTTPException(422, str(exc))

@router.get("/academic/literature/{record_id}")
def academic_literature_detail(record_id: str):
    record = get_bibliographic_record(record_id)
    if record is None:
        raise HTTPException(404, "Referência bibliográfica não encontrada.")
    return record

@router.post("/academic/literature")
def academic_literature_add(body: BibliographicRecordRequest):
    try:
        record = save_bibliographic_record(body.model_dump(exclude={"project_id"}), body.project_id)
        audit("academic_bibliographic_record_added", record["id"])
        return record
    except KeyError as exc:
        raise HTTPException(404, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))

@router.get("/research-tools")
def research_tool_status():
    return {"browser": browser_research_status(), "computer_vision": supervision_status(),
            "methodology": {"framework": "obra/superpowers-inspired",
                "practices": ["design_before_implementation", "small_verifiable_tasks",
                              "test_driven_development", "systematic_debugging",
                              "verification_before_completion"],
                "upstream_skills_executed": False}, "zotero": zotero_status()}


# JARVIS 4.5: importação, protocolo e triagem de revisão sistemática.
from ..academic_research.importers import parse_ris, parse_bibtex, zotero_status, sync_zotero
from ..academic_research.systematic_review import (create_protocol, get_protocol, list_protocols,
    record_screening, list_screenings)

class LiteratureImportRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000000)
    format: str = Field(default="ris")
    project_id: str | None = Field(default=None, max_length=80)

class ReviewProtocolRequest(BaseModel):
    project_id: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=3, max_length=240)
    question: str = Field(min_length=10, max_length=3000)
    inclusion_criteria: list[str] = Field(default_factory=list, max_length=50)
    exclusion_criteria: list[str] = Field(default_factory=list, max_length=50)
    databases: list[str] = Field(default_factory=list, max_length=30)

class ScreeningRequest(BaseModel):
    record_id: str = Field(min_length=1, max_length=80)
    decision: str
    reason: str = Field(default="", max_length=3000)
    reviewer: str = Field(default="human-reviewer", max_length=120)
    stage: str = Field(default="title_abstract")

@router.post("/academic/literature/import")
def academic_literature_import(body: LiteratureImportRequest):
    fmt=body.format.lower()
    try:
        records=parse_ris(body.content) if fmt=="ris" else parse_bibtex(body.content) if fmt=="bibtex" else None
        if records is None: raise ValueError("Formato deve ser ris ou bibtex.")
        imported=[]
        for record in records:
            try: imported.append(save_bibliographic_record(record, body.project_id))
            except ValueError: continue
        audit("academic_literature_import", f"format={fmt};imported={len(imported)}")
        return {"format":fmt,"parsed":len(records),"imported":len(imported),"records":imported}
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get("/academic/zotero/status")
def academic_zotero_status(): return zotero_status()

@router.post("/academic/zotero/sync")
def academic_zotero_sync(project_id: str | None = None, limit: int = 100):
    try:
        result=sync_zotero(project_id,limit); audit("academic_zotero_sync",f"imported={result['imported']}"); return result
    except RuntimeError as exc: raise HTTPException(409,str(exc))
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))
    except Exception as exc:
        import requests
        if isinstance(exc,requests.RequestException): raise HTTPException(502,"Falha na API Zotero; verifique conexão e configuração.")
        raise

@router.post("/academic/reviews/protocols")
def academic_review_create(body: ReviewProtocolRequest):
    try:
        result=create_protocol(**body.model_dump()); audit("academic_review_protocol_created",result['id']); return result
    except KeyError as exc: raise HTTPException(404,str(exc))

@router.get("/academic/reviews/protocols")
def academic_review_list(project_id: str): return {"protocols":list_protocols(project_id)}

@router.get("/academic/reviews/protocols/{protocol_id}")
def academic_review_detail(protocol_id: str):
    result=get_protocol(protocol_id)
    if not result: raise HTTPException(404,"Protocolo não encontrado.")
    return result

@router.post("/academic/reviews/protocols/{protocol_id}/screen")
def academic_review_screen(protocol_id: str, body: ScreeningRequest):
    try:
        result=record_screening(protocol_id,**body.model_dump()); audit("academic_review_screening",f"protocol={protocol_id};record={body.record_id};decision={body.decision}"); return result
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get("/academic/reviews/protocols/{protocol_id}/screenings")
def academic_review_screenings(protocol_id: str):
    if not get_protocol(protocol_id): raise HTTPException(404,"Protocolo não encontrado.")
    return {"screenings":list_screenings(protocol_id)}

@router.get("/academic/reviews/protocols/{protocol_id}/flow-report")
def academic_review_flow_report(protocol_id: str):
    result=get_protocol(protocol_id)
    if not result: raise HTTPException(404,"Protocolo não encontrado.")
    return {"protocol": {"id":result["id"],"title":result["title"],"question":result["question"]},
      "flow":result["flow"], "methodological_caveat":result["flow_note"],
      "report_status":"draft_from_recorded_data",
      "required_manual_fields":["records_identified_per_database","duplicates_removed","records_not_retrieved","full_text_exclusion_reasons","additional_sources"]}


# JARVIS 4.6: additional public databases, independent screening and evidence extraction.
from ..academic_research.providers import search_additional
from ..academic_research.systematic_review import cast_independent_vote, vote_status, adjudicate, list_vote_statuses
from ..academic_research.evidence import save_extraction, list_extractions

class AdditionalSearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    provider: str = "both"
    rows: int = Field(default=10, ge=1, le=25)

class IndependentVoteRequest(BaseModel):
    record_id: str
    stage: str = "title_abstract"
    reviewer: str = Field(min_length=2, max_length=120)
    decision: str
    reason: str = Field(default="", max_length=3000)

class AdjudicationRequest(BaseModel):
    record_id: str
    stage: str = "title_abstract"
    decision: str
    reason: str = Field(min_length=3, max_length=3000)
    adjudicator: str = Field(min_length=2, max_length=120)

class EvidenceExtractionRequest(BaseModel):
    record_id: str
    extractor: str = Field(min_length=2, max_length=120)
    fields: dict
    source_locator: str = Field(min_length=2, max_length=300)
    confidence: str = "not_assessed"
    notes: str = Field(default="", max_length=3000)

@router.post("/academic/literature/search-additional")
def academic_literature_search_additional(body: AdditionalSearchRequest):
    try:
        result=search_additional(body.query,body.provider,body.rows)
        audit("academic_additional_literature_search",f"providers={body.provider};count={result['count']}")
        return result
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.post("/academic/reviews/protocols/{protocol_id}/votes")
def academic_review_vote(protocol_id: str, body: IndependentVoteRequest):
    try:
        result=cast_independent_vote(protocol_id,**body.model_dump())
        audit("academic_review_independent_vote",f"protocol={protocol_id};record={body.record_id};reviewer={body.reviewer}")
        return result
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get("/academic/reviews/protocols/{protocol_id}/votes")
def academic_review_votes(protocol_id: str):
    if not get_protocol(protocol_id): raise HTTPException(404,"Protocolo não encontrado.")
    return {"reviews":list_vote_statuses(protocol_id)}

@router.post("/academic/reviews/protocols/{protocol_id}/adjudicate")
def academic_review_adjudicate(protocol_id: str, body: AdjudicationRequest):
    try:
        result=adjudicate(protocol_id,**body.model_dump())
        audit("academic_review_adjudicated",f"protocol={protocol_id};record={body.record_id}")
        return result
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.post("/academic/reviews/protocols/{protocol_id}/evidence")
def academic_review_evidence(protocol_id: str, body: EvidenceExtractionRequest):
    try:
        result=save_extraction(protocol_id,**body.model_dump())
        audit("academic_evidence_extracted",f"protocol={protocol_id};record={body.record_id}")
        return result
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get("/academic/reviews/protocols/{protocol_id}/evidence")
def academic_review_evidence_list(protocol_id: str, record_id: str | None = None):
    if not get_protocol(protocol_id): raise HTTPException(404,"Protocolo não encontrado.")
    return {"extractions":list_extractions(protocol_id,record_id)}


# JARVIS 4.7: ecosystem capability discovery (no automatic external execution).
from .ecosystem import ecosystem_status

@router.get("/ecosystem")
def ecosystem_capabilities():
    return ecosystem_status()


# JARVIS 4.7: study studio, reusable knowledge outlines and passive security review.
from ..learning_studio import create_study_plan, build_skill_outline
from ..security_audit import passive_security_audit

class StudyPlanRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=300)
    learner_goal: str = Field(min_length=8, max_length=1500)
    prior_knowledge: str = Field(default="", max_length=1500)

class SkillOutlineRequest(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    learning_objectives: list[str] = Field(min_length=1, max_length=30)
    concepts: list[str] = Field(default_factory=list, max_length=80)
    decision_rules: list[str] = Field(default_factory=list, max_length=50)
    anti_patterns: list[str] = Field(default_factory=list, max_length=50)

@router.post("/learning/study-plan")
def learning_study_plan(body: StudyPlanRequest):
    try: return create_study_plan(**body.model_dump())
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.post("/learning/skill-outline")
def learning_skill_outline(body: SkillOutlineRequest):
    try: return build_skill_outline(**body.model_dump())
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get("/security/passive-audit")
def security_passive_audit():
    return passive_security_audit()

# JARVIS 4.9: parametric scene manifests and native glTF binary export.
from ..engineering_lab import build_scene, capabilities as engineering_lab_capabilities, export_glb

class SceneObjectRequest(BaseModel):
    id: str | None = Field(default=None, max_length=64)
    name: str = Field(default="", max_length=120)
    geometry: str = "box"
    dimensions: list[float] = Field(default_factory=lambda: [1, 1, 1], min_length=3, max_length=3)
    position: list[float] = Field(default_factory=lambda: [0, 0, 0], min_length=3, max_length=3)
    rotation: list[float] = Field(default_factory=lambda: [0, 0, 0], min_length=3, max_length=3)
    color: str = "#8aa4bd"

class SceneBuildRequest(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=1000)
    units: str = "m"
    objects: list[SceneObjectRequest] = Field(min_length=1, max_length=100)

@router.get("/engineering/3d/capabilities")
def engineering_3d_capabilities():
    return engineering_lab_capabilities()

@router.post("/engineering/3d/scenes")
def engineering_3d_scene(body: SceneBuildRequest):
    try:
        scene = build_scene(body.title, [obj.model_dump(exclude_none=True) for obj in body.objects], body.units, body.description)
        audit("engineering_3d_scene_created", f"objects={scene['object_count']};units={scene['units']}")
        return scene
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@router.post("/engineering/3d/scenes/{scene_id}/glb")
def engineering_3d_export_glb(scene_id: str, body: SceneBuildRequest):
    """Build and return a GLB for the supplied scene; no external process is run."""
    if not scene_id or len(scene_id) > 64 or not all(c.isalnum() or c in "-_" for c in scene_id):
        raise HTTPException(422, "Identificador de cena inválido.")
    try:
        scene = build_scene(body.title, [obj.model_dump(exclude_none=True) for obj in body.objects], body.units, body.description)
        payload = export_glb(scene)
        audit("engineering_3d_glb_exported", f"{scene_id};objects={scene['object_count']};bytes={len(payload)}")
        return Response(content=payload, media_type="model/gltf-binary", headers={"Content-Disposition": f'attachment; filename="{scene_id}.glb"'})
    except ValueError as exc:
        raise HTTPException(422, str(exc))


# JARVIS 5.0: durable consent gate and repository integration registry.
from ..consent import create_request, list_requests, decide, authorize_execution
from ..repository_adapters import repository_status
from datetime import datetime, timezone

class ConsentRequest(BaseModel):
    category: str
    action: str = Field(min_length=2, max_length=80)
    summary: str = Field(min_length=5, max_length=1000)
    target: str = Field(default="", max_length=300)
    requested_by: str = Field(default="user", max_length=80)
    payload: dict = Field(default_factory=dict)
    ttl_minutes: int = Field(default=30, ge=1, le=1440)

class ConsentDecisionRequest(BaseModel):
    approve: bool
    note: str = Field(default="", max_length=1000)

@router.get("/repositories")
def repositories_registry():
    return repository_status()

@router.post("/consents")
def consent_create(body: ConsentRequest):
    try:
        result=create_request(**body.model_dump())
        audit("consent_requested",f"{result['id']}:{result['category']}:{result['action']}")
        return result
    except ValueError as exc:
        raise HTTPException(422,str(exc))

@router.get("/consents")
def consent_list(status: str | None = None):
    try: return {"requests":list_requests(status)}
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.post("/consents/{request_id}/decision")
def consent_decide(request_id: str, body: ConsentDecisionRequest):
    try:
        result=decide(request_id,body.approve,body.note)
        audit("consent_decided",f"{request_id}:{result['status']}")
        return result
    except KeyError as exc: raise HTTPException(404,str(exc))
    except ValueError as exc: raise HTTPException(409,str(exc))

@router.post("/consents/{request_id}/authorize-check")
def consent_authorize_check(request_id: str, category: str):
    """Validates an approval only; intentionally does not execute any external action."""
    try: return authorize_execution(request_id,category)
    except KeyError as exc: raise HTTPException(404,str(exc))
    except PermissionError as exc: raise HTTPException(403,str(exc))
    except ValueError as exc: raise HTTPException(422,str(exc))


# JARVIS 5.2: OpenVPN discovery and safe profile inspection. No network mutation.
from .. import vpn_manager

@router.get("/vpn/status")
def vpn_status():
    return vpn_manager.status()

class VPNProfileInspectRequest(BaseModel):
    config: str = Field(min_length=1, max_length=65536)

@router.post("/vpn/profiles/inspect")
def vpn_profile_inspect(body: VPNProfileInspectRequest):
    try:
        return vpn_manager.inspect_profile(body.config)
    except ValueError as exc:
        raise HTTPException(422, str(exc))

# JARVIS 5.4: self-hosted always-on node readiness.
from .. import cloud_runtime

@router.get("/cloud/runtime")
def cloud_runtime_status():
    return cloud_runtime.status()

# JARVIS 5.5: no-cost host inventory and deployment planning; no system mutations.
from .. import host_planner

class HostPlanRequest(BaseModel):
    device: str = Field(default="none", max_length=32)
    operating_system: str = Field(default="unknown", max_length=32)
    connection: str = Field(default="unknown", max_length=32)

@router.post("/deployment/host-plan")
def deployment_host_plan(body: HostPlanRequest):
    try:
        return host_planner.build_plan(body.device, body.operating_system, body.connection)
    except ValueError as exc:
        raise HTTPException(422, str(exc))

# JARVIS 6.7: curated skill ecosystem, discovery and supervised task planning.
from ..skills_ecosystem import list_skills as list_ecosystem_skills, skill_plan as build_ecosystem_skill_plan

@router.get("/skills/catalog")
def skills_catalog(domain: str | None = None, status: str | None = None):
    """List curated capability references; never installs or executes upstream code."""
    return {
        "skills": list_ecosystem_skills(domain=domain, status=status),
        "count": len(list_ecosystem_skills(domain=domain, status=status)),
        "execution_enabled": False,
        "automatic_installation": False,
    }

class SkillPlanRequest(BaseModel):
    task: str = Field(min_length=1, max_length=3000)

@router.post("/skills/plan")
def skills_plan(body: SkillPlanRequest):
    """Suggest relevant capability references without invoking external tools."""
    try:
        result = build_ecosystem_skill_plan(body.task)
        audit("ecosystem_skill_plan", f"suggestions={len(result['suggested_skills'])};execution=false")
        return result
    except ValueError as exc:
        raise HTTPException(422, str(exc))

# JARVIS 6.8: local contextual memory; persistence always requires explicit approval.
from .. import memory_context

class MemoryProposalRequest(BaseModel):
    scope: str = Field(pattern='^(project|preference|knowledge)$')
    title: str = Field(min_length=1, max_length=180)
    content: str = Field(min_length=1, max_length=12000)
    source: str = Field(default='', max_length=500)

class MemorySearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    scope: str | None = Field(default=None, pattern='^(project|preference|knowledge)$')
    limit: int = Field(default=10, ge=1, le=30)

@router.post('/memory/proposals')
def memory_propose(body: MemoryProposalRequest):
    try:
        result = memory_context.propose_memory(**body.model_dump())
        audit('memory_proposed', f"scope={body.scope};id={result['id']}")
        return result
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.get('/memory')
def memory_list(include_pending: bool = False, limit: int = 50):
    return memory_context.list_memory(include_pending, limit)

@router.post('/memory/search')
def memory_search(body: MemorySearchRequest):
    try: return {'items':memory_context.search_memory(body.query,body.scope,body.limit)}
    except ValueError as exc: raise HTTPException(422,str(exc))

@router.post('/memory/{memory_id}/approve')
def memory_approve(memory_id: str):
    result = memory_context.approve_memory(memory_id)
    if result is None: raise HTTPException(404,'Memória não encontrada.')
    audit('memory_approved', memory_id)
    return result

@router.delete('/memory/{memory_id}')
def memory_delete(memory_id: str):
    if not memory_context.delete_memory(memory_id): raise HTTPException(404,'Memória não encontrada.')
    audit('memory_deleted', memory_id)
    return {'deleted':True,'id':memory_id}
