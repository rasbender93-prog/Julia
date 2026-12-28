"""JARVIS 7.32: supervised, read-only Windows window discovery and focus.

No screenshots, keystroke/mouse injection, shell execution, process command lines,
or document modifications. Focus is the only external action and requires confirmation.
"""
from __future__ import annotations
import ctypes
import platform
from ctypes import wintypes


def _windows_available() -> bool:
    return platform.system() == "Windows"


def list_windows() -> dict:
    if not _windows_available():
        return {"available": False, "platform": platform.system(), "windows": [],
                "notice": "A descoberta de janelas está disponível somente no agente local Windows."}
    user32 = ctypes.windll.user32
    items = []
    EnumWindows = user32.EnumWindows
    EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    def callback(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = min(user32.GetWindowTextLengthW(hwnd), 512)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if title:
            items.append({"id": f"{int(hwnd):x}", "title": title[:512]})
        return True
    EnumWindows(EnumWindowsProc(callback), 0)
    return {"available": True, "platform": "Windows", "windows": items[:100],
            "notice": "Somente títulos de janelas visíveis. Nenhuma captura de tela ou leitura de conteúdo."}


def focus_window(window_id: str, confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a janela antes de trazê-la para frente."}
    if not _windows_available():
        raise RuntimeError("A ação está disponível somente no agente local Windows.")
    if not isinstance(window_id, str) or len(window_id) > 16:
        raise ValueError("Identificador de janela inválido.")
    try:
        hwnd_value = int(window_id, 16)
    except ValueError as exc:
        raise ValueError("Identificador de janela inválido.") from exc
    user32 = ctypes.windll.user32
    hwnd = wintypes.HWND(hwnd_value)
    if not user32.IsWindow(hwnd) or not user32.IsWindowVisible(hwnd):
        raise ValueError("A janela não está mais disponível ou visível.")
    # Recheck that this HWND is still in the visible, titled window list.
    current = {item["id"] for item in list_windows()["windows"]}
    if window_id.lower() not in current:
        raise ValueError("A janela não consta na lista atual de janelas visíveis.")
    ok = bool(user32.SetForegroundWindow(hwnd))
    if not ok:
        raise RuntimeError("O Windows não permitiu trazer essa janela para frente.")
    return {"approval_required": False, "focused": True, "window_id": window_id,
            "message": "Janela selecionada. Nenhum conteúdo foi alterado."}
