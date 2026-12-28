from jarvis.skills_ecosystem import list_skills, skill_plan


def test_catalog_contains_all_requested_repositories():
    rows = list_skills()
    assert len(rows) == 12
    assert {x["repository"] for x in rows} == {
        "h4ckf0r0day/obscura", "Gamer92000/echo-dot-assist",
        "darkzOGx/youtube-automation-agent", "volcengine/OpenViking",
        "rohitg00/agentmemory", "cathrynlavery/diagram-design",
        "ai-boost/awesome-harness-engineering", "mukul975/Anthropic-Cybersecurity-Skills",
        "browser-use/browser-use", "ACE-Music/ACE-Step-1.5",
        "hugohe3/ppt-master", "nextcloud/server",
    }


def test_catalog_is_non_executable_and_copy_isolated():
    rows = list_skills()
    rows[0]["status"] = "enabled"
    assert list_skills()[0]["status"] != "enabled"
    assert all("blocked" in x and "allowed" in x for x in list_skills())


def test_plan_suggests_presentation_and_diagram_skills_without_execution():
    result = skill_plan("Criar uma apresentação PowerPoint com diagramas de arquitetura")
    ids = {x["id"] for x in result["suggested_skills"]}
    assert "ppt_master" in ids
    assert "diagram_design" in ids
    assert result["external_execution"] is False
    assert result["automatic_installation"] is False
    assert result["user_approval_required"] is True


def test_defensive_security_only_curated():
    result = skill_plan("Revisar configuração segura e hardening do meu computador")
    skill = next(x for x in result["suggested_skills"] if x["id"] == "defensive_cyber_skills")
    assert "unauthorized access" in skill["blocked"]
    assert skill["status"] == "curated_safe_subset"


def test_invalid_task_rejected():
    import pytest
    with pytest.raises(ValueError):
        skill_plan(" ")
