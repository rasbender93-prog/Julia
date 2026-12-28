import shutil
from pathlib import Path


def openclaude_status():
    executable = shutil.which("openclaude")
    return {
        "available": bool(executable),
        "executable": str(Path(executable)) if executable else None,
        "role": "Agente externo opcional de programação",
        "integration": "detecção somente; execução não habilitada",
        "requirements": "Node.js >=24.22.1 e instalação separada"
    }
