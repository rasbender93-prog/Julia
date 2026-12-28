from jarvis import openjarvis_bridge_v738 as bridge


def test_status_without_cli(monkeypatch):
    monkeypatch.setattr(bridge, '_executable', lambda: None)
    result = bridge.status()
    assert result['available'] is False
    assert result['integration'] == 'fixed_cli_bridge'


def test_prompt_validation():
    try:
        bridge.ask(' ')
    except ValueError:
        pass
    else:
        raise AssertionError('empty prompt must be rejected')


def test_ask_uses_fixed_cli_and_no_shell(monkeypatch, tmp_path):
    calls = {}
    monkeypatch.setattr(bridge, '_executable', lambda: 'jarvis-test')
    def fake_run(args, **kwargs):
        calls['args'] = args
        calls['kwargs'] = kwargs
        class Result:
            returncode = 0
            stdout = 'Resposta de teste'
            stderr = ''
        return Result()
    monkeypatch.setattr(bridge.subprocess, 'run', fake_run)
    result = bridge.ask('Olá Julia')
    assert result['ok'] and result['response'] == 'Resposta de teste'
    assert calls['args'][:3] == ['jarvis-test', 'ask', '--agent']
    assert calls['kwargs']['shell'] is False
    assert calls['kwargs']['timeout'] == bridge.TIMEOUT_SECONDS
