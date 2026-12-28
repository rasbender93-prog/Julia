from pathlib import Path
from unittest.mock import patch
import pytest
from jarvis import browser_game_agent_v733 as agent

ROOT = Path(__file__).resolve().parents[1]

def test_browser_requires_confirmation_and_https():
    assert agent.open_site('https://example.org', False)['approval_required']
    with pytest.raises(ValueError):
        agent.open_site('http://example.org', True)

def test_browser_rejects_private_and_restricted_hosts():
    with pytest.raises(PermissionError):
        agent.open_site('https://127.0.0.1', True)
    with pytest.raises(PermissionError):
        agent.open_site('https://casino.example', True)

def test_browser_allowlist_is_enforced():
    with patch.object(agent, 'env', side_effect=lambda key, default='': 'example.org' if key == 'JARVIS_BROWSER_ALLOWED_DOMAINS' else default):
        assert agent._host_allowed('sub.example.org')
        assert not agent._host_allowed('other.org')

def test_form_fill_requires_confirmation_and_blocks_sensitive_fields():
    assert agent.fill_form_draft([{'label':'Mensagem','value':'Olá'}], False)['approval_required']
    with pytest.raises(PermissionError):
        agent.fill_form_draft([{'label':'Senha','value':'secret'}], True)
    with pytest.raises(PermissionError):
        agent.fill_form_draft([{'label':'E-mail','value':'a@b.com'}], True)

def test_form_fill_limits_field_count():
    with pytest.raises(ValueError):
        agent.fill_form_draft([], True)

def test_games_are_empty_without_explicit_allowlist():
    with patch.object(agent, 'env', return_value=''):
        assert agent.list_games()['games'] == []

def test_game_key_requires_confirmation_and_offline_scope():
    assert agent.press_game_key('puzzle', 'left', False, False)['approval_required']
    with pytest.raises(PermissionError):
        agent.press_game_key('puzzle', 'left', True, False)

def test_game_key_rejects_unapproved_keys():
    with patch.object(agent.platform, 'system', return_value='Windows'), patch.object(agent, 'allowed_games', return_value={'puzzle':'C:/puzzle.exe'}), patch.object(agent.os.path, 'isfile', return_value=True):
        with pytest.raises(ValueError):
            agent.press_game_key('puzzle', 'ctrl+alt+delete', True, True)

def test_api_routes_and_julia_controls_exist():
    main = (ROOT / 'jarvis/main.py').read_text(encoding='utf-8')
    js = (ROOT / 'jarvis/static/desktop_companion_v729.js').read_text(encoding='utf-8')
    assert '/api/v733/browser/open' in main
    assert '/api/v733/browser/fill-draft' in main
    assert '/api/v733/games/press-key' in main
    assert 'Preencher rascunho' in js
    assert 'Pressionar' in js
