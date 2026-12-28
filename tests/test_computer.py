import pytest
from jarvis.computer import allowed_apps

def test_allowlist_parser(monkeypatch):
    monkeypatch.setenv("JARVIS_ALLOWED_APPS", "notepad=C:\\Windows\\notepad.exe;calc=C:\\Windows\\calc.exe")
    apps = allowed_apps()
    assert "notepad" in apps
    assert "calc" in apps

def test_empty_allowlist(monkeypatch):
    monkeypatch.setenv("JARVIS_ALLOWED_APPS", "")
    assert allowed_apps() == {}
