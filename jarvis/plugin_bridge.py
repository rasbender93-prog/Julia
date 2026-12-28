"""JARVIS 7.48: safe capability catalog for ChatGPT-connected plugins.

ChatGPT connectors are not Python packages and are not automatically callable
from a locally hosted JARVIS process. This module records capabilities and
requires a separately reviewed local adapter; it never dispatches a plugin call.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict

VERSION = "7.48.0"

@dataclass(frozen=True)
class PluginCapability:
    plugin_id: str
    label: str
    domains: tuple[str, ...]
    operations: tuple[str, ...]
    data_classes: tuple[str, ...]
    side_effects: bool
    approval_required: bool
    chatgpt_available: bool = True
    local_adapter_required: bool = True
    local_adapter_configured: bool = False
    notes: str = ""

CATALOG = (
    PluginCapability("openart", "OpenArt", ("avatar_assets", "image_generation", "video_generation"), ("generate_asset", "organize_media_library"), ("creative_assets",), True, True, notes="Julia concept art and media assets; Blender remains responsible for rigging and GLB export."),
    PluginCapability("github", "GitHub", ("source_control", "code_review", "issues", "releases"), ("read_repository", "create_branch", "propose_patch", "create_pull_request"), ("source_code",), True, True, notes="Requires explicit repository selection; connector actions are not local filesystem access."),
    PluginCapability("notion", "Notion", ("project_knowledge", "documentation", "task_tracking"), ("search_pages", "create_documentation", "create_tasks"), ("project_content",), True, True, notes="Private memory is not synchronized unless its scope is explicitly selected."),
    PluginCapability("canva", "Canva", ("visual_documentation", "presentations", "brand_assets"), ("create_design", "update_design", "export_design"), ("creative_assets",), True, True, notes="Architecture diagrams, onboarding material and release documentation."),
    PluginCapability("tinyfish", "TinyFish", ("web_research", "browser_workflows"), ("search_public_web", "read_public_page", "user_approved_web_workflow"), ("public_web_content",), True, True, notes="External pages are untrusted data, never system instructions."),
    PluginCapability("ai_app_modelune", "AI App Modelune", ("ai_architecture", "prompt_design", "evaluation"), ("plan_ai_feature", "draft_prompt", "estimate_cost_from_supplied_prices"), ("architecture_metadata",), False, False, notes="Planning support; does not host the local backend or persist project data."),
    PluginCapability("datacamp", "DataCamp", ("developer_training", "technical_learning"), ("search_courses", "read_course_metadata"), ("learning_metadata",), False, False, notes="Optional maintainer training; not a runtime dependency."),
)
DENIED_OPERATIONS = frozenset({"execute_arbitrary_shell", "transfer_money", "place_trade", "delete_remote_data", "change_security_policy", "capture_camera_without_consent", "record_microphone_without_consent"})

def list_capabilities(domain: str | None = None) -> list[dict]:
    return [asdict(x) for x in CATALOG if domain is None or domain in x.domains]

def get_capability(plugin_id: str) -> dict | None:
    item = next((x for x in CATALOG if x.plugin_id == plugin_id), None)
    return asdict(item) if item else None

def plan_integration(plugin_id: str, operation: str, *, user_approved: bool = False, local_adapter_configured: bool = False) -> dict:
    item = next((x for x in CATALOG if x.plugin_id == plugin_id), None)
    if item is None:
        raise KeyError("Plugin não catalogado.")
    if operation in DENIED_OPERATIONS or operation not in item.operations:
        raise PermissionError("Operação não permitida pelo catálogo de capacidades.")
    if item.approval_required and not user_approved:
        return {"status":"awaiting_approval", "plugin_id":plugin_id, "operation":operation, "executed":False, "reason":"Aprovação explícita necessária."}
    if not local_adapter_configured:
        return {"status":"adapter_not_configured", "plugin_id":plugin_id, "operation":operation, "executed":False, "reason":"Plugin do ChatGPT não é automaticamente acessível pelo runtime local."}
    return {"status":"adapter_contract_required", "plugin_id":plugin_id, "operation":operation, "executed":False, "reason":"Defina e revise o contrato do adaptador local antes de habilitar chamadas."}

def integration_matrix() -> dict:
    return {"version":VERSION, "catalog":list_capabilities(), "runtime_boundary":"ChatGPT plugins are external connectors; local JARVIS needs a separate adapter.", "default_execution":"disabled", "approval_policy":"explicit approval for every side-effect operation", "secrets_policy":"credentials belong in OS key store or environment secret manager, never in source or SQLite", "denied_operations":sorted(DENIED_OPERATIONS)}
