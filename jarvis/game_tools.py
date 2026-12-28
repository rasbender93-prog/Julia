"""Ferramentas limitadas para testes locais supervisionados de jogos próprios/offline."""
import platform
import time
from .computer import launch_app
from .database import audit

ALLOWED_TEST_KEYS = {"w", "a", "s", "d", "up", "down", "left", "right", "space", "enter", "esc"}


def launch_game(name: str):
    result = launch_app(name)
    audit("game_launch", name.strip().lower())
    return result


def run_input_test(keys: list[str], duration_seconds: int, confirmed: bool, offline_or_owned: bool, nonviolent_game: bool):
    if not confirmed:
        return {"approval_required": True, "message": "Confirme o teste de teclado no jogo autorizado."}
    if not offline_or_owned:
        raise PermissionError("Testes limitados a jogos próprios, ambientes de teste ou partidas offline.")
    if not nonviolent_game:
        raise PermissionError("Nesta versão, testes são permitidos somente em jogos não violentos, de lógica ou ambientes de simulação educacional.")
    if not 1 <= duration_seconds <= 10:
        raise ValueError("Duração permitida: de 1 a 10 segundos.")
    if not keys or len(keys) > 5 or any(k.lower() not in ALLOWED_TEST_KEYS for k in keys):
        raise ValueError("Use de 1 a 5 teclas da lista permitida: WASD, setas, espaço, Enter ou Esc.")
    if platform.system() != "Windows":
        raise RuntimeError("Teste de teclado disponível apenas no Windows nesta versão.")
    import pyautogui
    pyautogui.FAILSAFE = True
    started = time.time()
    for key in keys:
        pyautogui.keyDown(key.lower())
    try:
        time.sleep(duration_seconds)
    finally:
        for key in keys:
            try: pyautogui.keyUp(key.lower())
            except Exception: pass
    elapsed = round(time.time() - started, 2)
    audit("game_input_test", f"Teclas={','.join(keys)}; duração={elapsed}s")
    return {"approval_required": False, "executed": True, "duration_seconds": elapsed,
            "message": "Sequência de teste concluída. Nenhum resultado de jogo foi presumido."}
