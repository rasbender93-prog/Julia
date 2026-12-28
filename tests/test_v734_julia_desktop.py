import platform
import pytest
from jarvis import game_accessibility_v734 as games
from jarvis import desktop_agent_v734 as desktop
from jarvis import browser_navigation_v734 as browser


def test_game_profiles_are_discrete_and_known():
    data = games.list_profiles()
    assert {x['id'] for x in data['profiles']} == {'puzzle', 'platform', 'menu'}
    assert games.validate_profile_key('puzzle', 'left') is True


def test_game_profile_rejects_unknown_profile():
    with pytest.raises(ValueError):
        games.validate_profile_key('unknown', 'left')


def test_game_profile_rejects_key_outside_profile():
    with pytest.raises(ValueError):
        games.validate_profile_key('menu', 'space')


def test_uia_is_graceful_off_windows(monkeypatch):
    monkeypatch.setattr(desktop.platform, 'system', lambda: 'Linux')
    result = desktop.inspect_elements()
    assert result['available'] is False
    assert result['elements'] == []


def test_uia_invoke_requires_confirmation(monkeypatch):
    monkeypatch.setattr(desktop.platform, 'system', lambda: 'Linux')
    result = desktop.invoke_button('OK', '', False)
    assert result['approval_required'] is True


def test_adapter_status_is_read_only(monkeypatch):
    monkeypatch.setattr(desktop, 'env', lambda k, d='': '')
    result = desktop.adapter_status()
    assert {x['id'] for x in result['adapters']} == {'freecad', 'arduino_ide'}
    assert all(x['executable_exists'] is False for x in result['adapters'])


def test_browser_navigation_requires_confirmation():
    result = browser.activate_tab(0, False)
    assert result['approval_required'] is True


def test_browser_form_fill_requires_confirmation():
    result = browser.fill_previewed_fields(0, [{'index': 0, 'value': 'draft'}], False)
    assert result['approval_required'] is True


def test_browser_navigation_rejects_non_https(monkeypatch):
    monkeypatch.setattr(browser, '_pages', lambda: pytest.fail('Should reject before CDP connection'))
    with pytest.raises(PermissionError):
        browser.navigate_tab(0, 'http://example.org', True)
