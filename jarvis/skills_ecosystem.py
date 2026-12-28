"""Curated capability catalog for the JARVIS 6.7 ecosystem.

This module is a policy and discovery layer, not an installer or code runner.
External repositories are never cloned, imported, or executed automatically.
"""
from __future__ import annotations

from copy import deepcopy

SKILLS = [
    {
        "id": "obscura_research_review", "name": "Obscura", "repository": "h4ckf0r0day/obscura",
        "url": "https://github.com/h4ckf0r0day/obscura", "license": "Apache-2.0",
        "domain": "browser_research", "status": "discovery_only",
        "allowed": ["review public documentation manually", "extract user-selected public page metadata"],
        "blocked": ["stealth browsing", "anti-bot evasion", "credential or cookie handling", "bulk scraping", "automated account actions"],
        "reason": "Headless browser project; no runtime adapter enabled."
    },
    {
        "id": "echo_voice_interface", "name": "Echo Dot Assist", "repository": "Gamer92000/echo-dot-assist",
        "url": "https://github.com/Gamer92000/echo-dot-assist", "license": "MIT",
        "domain": "voice_interface", "status": "design_reference",
        "allowed": ["voice-interface architecture", "push-to-talk and explicit voice-session design"],
        "blocked": ["always-on microphone capture", "ambient recording", "bypassing vendor voice controls"],
        "reason": "Hardware-specific voice satellite; JARVIS does not control microphones without a separate explicit permission flow."
    },
    {
        "id": "youtube_video_studio", "name": "YouTube Automation Agent", "repository": "darkzOGx/youtube-automation-agent",
        "url": "https://github.com/darkzOGx/youtube-automation-agent", "license": "MIT",
        "domain": "video_production", "status": "workflow_blueprint",
        "allowed": ["script outlines", "storyboards", "caption drafts", "thumbnail briefs", "local render planning"],
        "blocked": ["automatic publishing", "automatic scheduling", "uploading without review", "reusing copyrighted media without permission"],
        "reason": "JARVIS can prepare drafts and production plans; publishing remains a separate user-reviewed action."
    },
    {
        "id": "openviking_context", "name": "OpenViking", "repository": "volcengine/OpenViking",
        "url": "https://github.com/volcengine/OpenViking", "license": "AGPL-3.0",
        "domain": "context_memory", "status": "architecture_reference",
        "allowed": ["study context filesystem concepts", "evaluate isolated local deployment", "use documented APIs after explicit setup"],
        "blocked": ["bundling AGPL server code into JARVIS without license review", "automatic memory upload", "cross-user context sharing"],
        "reason": "AGPL-3.0 core has separate licensing implications; SDK and subdirectories have different licenses. Keep as an independently deployed optional service."
    },
    {
        "id": "agentmemory_patterns", "name": "AgentMemory", "repository": "rohitg00/agentmemory",
        "url": "https://github.com/rohitg00/agentmemory", "license": "Apache-2.0",
        "domain": "memory_quality", "status": "design_reference",
        "allowed": ["memory retrieval evaluation", "deduplication and relevance benchmarks", "user-reviewed memory proposals"],
        "blocked": ["silent persistent profiling", "automatic retention of sensitive content", "unreviewed memory mutation"],
        "reason": "Use evaluation ideas while retaining JARVIS-owned storage and explicit memory controls."
    },
    {
        "id": "diagram_design", "name": "Diagram Design", "repository": "cathrynlavery/diagram-design",
        "url": "https://github.com/cathrynlavery/diagram-design", "license": "MIT",
        "domain": "visual_communication", "status": "native_skill_blueprint",
        "allowed": ["architecture diagrams", "process maps", "technical infographics", "SVG and HTML diagram planning"],
        "blocked": ["copying third-party templates without attribution where required"],
        "reason": "Native JARVIS diagram recipes can be implemented without importing the upstream runtime."
    },
    {
        "id": "harness_engineering", "name": "Awesome Harness Engineering", "repository": "ai-boost/awesome-harness-engineering",
        "url": "https://github.com/ai-boost/awesome-harness-engineering", "license": "NOASSERTION",
        "domain": "agent_quality", "status": "curated_reference",
        "allowed": ["test strategy", "observability patterns", "permission design", "agent evaluation"],
        "blocked": ["redistributing unlicensed entries or assets"],
        "reason": "Curated index, not a software dependency; verify each linked project's license separately."
    },
    {
        "id": "defensive_cyber_skills", "name": "Anthropic Cybersecurity Skills", "repository": "mukul975/Anthropic-Cybersecurity-Skills",
        "url": "https://github.com/mukul975/Anthropic-Cybersecurity-Skills", "license": "Apache-2.0",
        "domain": "defensive_security", "status": "curated_safe_subset",
        "allowed": ["secure configuration review", "dependency hygiene", "threat modeling", "incident readiness", "defensive security education"],
        "blocked": ["credential theft", "malware deployment", "unauthorized access", "stealth, persistence or evasion", "exploitation of third-party systems"],
        "reason": "Only defensive, educational and authorized-review topics are eligible; the upstream collection is not bulk-imported."
    },
    {
        "id": "browser_use_research", "name": "Browser Use", "repository": "browser-use/browser-use",
        "url": "https://github.com/browser-use/browser-use", "license": "MIT",
        "domain": "browser_research", "status": "policy_limited_reference",
        "allowed": ["read public pages", "summarize user-selected sources", "collect public documentation references"],
        "blocked": ["stealth or fingerprint spoofing", "CAPTCHA bypass", "cookie import", "credential automation", "payments, purchases or account changes"],
        "reason": "Any future adapter must use an allowlist, visible user session and read-only actions by default."
    },
    {
        "id": "ace_music_studio", "name": "ACE-Step 1.5", "repository": "ACE-Music/ACE-Step-1.5",
        "url": "https://github.com/ACE-Music/ACE-Step-1.5", "license": "MIT",
        "domain": "music_creation", "status": "hardware_assessment_required",
        "allowed": ["original music generation planning", "prompt and arrangement design", "local model hardware assessment"],
        "blocked": ["voice imitation without consent", "requests to reproduce copyrighted recordings", "automatic publication"],
        "reason": "Model execution is not enabled until local hardware, dependencies and model storage are checked."
    },
    {
        "id": "ppt_master", "name": "PPT Master", "repository": "hugohe3/ppt-master",
        "url": "https://github.com/hugohe3/ppt-master", "license": "MIT",
        "domain": "presentations", "status": "native_workflow_blueprint",
        "allowed": ["slide outlines", "editable PowerPoint structure", "charts from supplied data", "speaker-note drafts"],
        "blocked": ["fabricated citations or data", "automatic distribution without review"],
        "reason": "Prioritize native editable slides and source traceability; no external service is called."
    },
    {
        "id": "nextcloud_storage", "name": "Nextcloud", "repository": "nextcloud/server",
        "url": "https://github.com/nextcloud/server", "license": "AGPL-3.0",
        "domain": "private_storage", "status": "connector_not_enabled",
        "allowed": ["evaluate self-hosted file storage", "document WebDAV/API integration design", "manual user-selected export"],
        "blocked": ["automatic whole-library sync", "silent upload", "public sharing by default", "bundling AGPL server code without license review"],
        "reason": "Self-hosted storage is a separate service; any connector needs explicit account setup, scope selection and per-transfer consent."
    },
]


def list_skills(domain: str | None = None, status: str | None = None) -> list[dict]:
    """Return safe, non-executable catalog metadata."""
    rows = SKILLS
    if domain:
        rows = [x for x in rows if x["domain"] == domain]
    if status:
        rows = [x for x in rows if x["status"] == status]
    return deepcopy(rows)


def skill_plan(task: str) -> dict:
    """Suggest relevant skill references without executing any external code."""
    if not isinstance(task, str) or not task.strip() or len(task) > 3000:
        raise ValueError("Descreva a tarefa em até 3.000 caracteres.")
    text = task.casefold()
    groups = {
        "video_production": ("youtube", "vídeo", "video", "shorts", "roteiro", "clipe"),
        "presentations": ("powerpoint", "ppt", "slides", "apresentação", "apresentacao"),
        "visual_communication": ("diagrama", "fluxograma", "arquitetura", "infográfico", "infografico"),
        "music_creation": ("música", "musica", "trilha", "composição", "composicao", "arranjo"),
        "browser_research": ("pesquisar na web", "navegador", "fontes públicas", "fontes publicas", "documentação online"),
        "context_memory": ("memória", "memoria", "base de conhecimento", "contexto"),
        "memory_quality": ("recuperar contexto", "relevância da memória", "relevancia da memoria", "deduplicação"),
        "defensive_security": ("segurança defensiva", "seguranca defensiva", "hardening", "configuração segura", "configuracao segura", "ameaças", "ameacas"),
        "private_storage": ("armazenar arquivos", "nuvem privada", "nextcloud", "sincronizar documentos"),
        "voice_interface": ("interface de voz", "comando de voz", "push-to-talk"),
        "agent_quality": ("testes de agentes", "qualidade do agente", "observabilidade", "avaliação de agentes", "avaliacao de agentes"),
    }
    matched = [domain for domain, terms in groups.items() if any(term in text for term in terms)]
    candidates = [x for x in SKILLS if x["domain"] in matched]
    return {
        "task": task.strip(),
        "suggested_skills": [{"id": x["id"], "name": x["name"], "domain": x["domain"],
                              "status": x["status"], "allowed": x["allowed"], "blocked": x["blocked"],
                              "reason": x["reason"], "repository": x["repository"], "url": x["url"]}
                             for x in candidates],
        "external_execution": False,
        "automatic_installation": False,
        "user_approval_required": True,
        "matched_domains": matched,
    }
