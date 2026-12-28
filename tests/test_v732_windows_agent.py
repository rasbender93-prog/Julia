from pathlib import Path
from unittest.mock import patch
import pytest
from jarvis import desktop_agent_v732 as agent

ROOT = Path(__file__).resolve().parents[1]

def test_non_windows_reports_unavailable_without_touching_desktop():
    with patch.object(agent.platform, 'system', return_value='Linux'):
        result = agent.list_windows()
        assert result['available'] is False
        assert result['windows'] == []
        with pytest.raises(RuntimeError):
            agent.focus_window('123', True)

def test_focus_requires_explicit_confirmation_before_platform_action():
    with patch.object(agent.platform, 'system', return_value='Linux'):
        result = agent.focus_window('123', False)
        assert result['approval_required'] is True

def test_invalid_window_id_is_rejected():
    with patch.object(agent.platform, 'system', return_value='Windows'):
        with pytest.raises(ValueError):
            agent.focus_window('not-hex', True)

def test_api_routes_and_julia_controls_are_present():
    main = (ROOT / 'jarvis/main.py').read_text(encoding='utf-8')
    js = (ROOT / 'jarvis/static/desktop_companion_v729.js').read_text(encoding='utf-8')
    assert '@app.get("/api/v732/desktop/windows")' in main
    assert '@app.post("/api/v732/desktop/focus")' in main
    assert '/api/v732/desktop/windows' in js
    assert '/api/v732/desktop/focus' in js
    assert 'Trazer para frente' in js
