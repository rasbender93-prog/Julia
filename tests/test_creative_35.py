from pathlib import Path
import pytest
from jarvis import triposplat_adapter as ts, cinematic_studio


def test_triposplat_disabled_without_checkpoints(monkeypatch):
    monkeypatch.setattr(ts, 'env', lambda key, default='': default)
    result = ts.configuration()
    assert result['enabled'] is False
    assert len(result['missing']) >= 5
    assert 'ply' in result['output_formats']


def test_triposplat_requires_confirmation():
    with pytest.raises(PermissionError):
        ts.run('/tmp/image.png', '/tmp/out', confirmed=False)


def test_cinematic_plan_has_approval_gates():
    plan = cinematic_studio.make_plan('Energia solar', 'Explicar como painéis solares convertem luz em eletricidade.', 90, 'engineering')
    assert len(plan['beats']) == 5
    assert len(plan['approval_gates']) == 4
    assert 'licença' in plan['rights_policy']


def test_cinematic_plan_rejects_invalid_duration():
    with pytest.raises(ValueError):
        cinematic_studio.make_plan('Título', 'Um tema suficientemente detalhado.', 77)
