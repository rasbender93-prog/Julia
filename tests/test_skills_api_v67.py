from jarvis.unified.api import skills_catalog, skills_plan, SkillPlanRequest


def test_catalog_api_returns_curated_entries():
    result = skills_catalog()
    assert result["count"] == 12
    assert result["execution_enabled"] is False
    assert result["automatic_installation"] is False


def test_skill_plan_api_is_advisory_only():
    result = skills_plan(SkillPlanRequest(task="Montar slides e diagramas"))
    assert result["user_approval_required"] is True
    assert result["external_execution"] is False
    assert result["suggested_skills"]
