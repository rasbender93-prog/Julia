import os
import platform
import subprocess
from pathlib import Path
from .config import env
from .database import audit

def allowed_apps():
    result = {}
    raw = env("JARVIS_ALLOWED_APPS", "")
    for entry in raw.split(";"):
        if "=" not in entry:
            continue
        name, path = entry.split("=", 1)
        if name.strip() and path.strip():
            result[name.strip().lower()] = path.strip().strip('"')
    return result

def launch_app(name):
    if platform.system() != "Windows":
        raise RuntimeError("A abertura de aplicativos está habilitada apenas no Windows nesta versão.")
    apps = allowed_apps()
    key = name.strip().lower()
    if key not in apps:
        raise PermissionError("Aplicativo não autorizado. Adicione-o à lista JARVIS_ALLOWED_APPS.")
    target = Path(os.path.expandvars(apps[key]))
    if not target.exists():
        raise FileNotFoundError(f"Caminho não encontrado: {target}")
    subprocess.Popen([str(target)], shell=False)
    audit("launch_app", key)
    return f"Solicitação executada: aplicativo '{key}' iniciado."

def screen_capture():
    import mss
    from PIL import Image
    from io import BytesIO
    with mss.mss() as sct:
        shot = sct.grab(sct.monitors[1])
        image = Image.frombytes("RGB", shot.size, shot.rgb)
        buf = BytesIO()
        image.save(buf, format="JPEG", quality=80)
        return buf.getvalue()

def get_screen_info():
    import mss
    with mss.mss() as sct:
        m = sct.monitors[1]
        return {"width": m["width"], "height": m["height"]}
