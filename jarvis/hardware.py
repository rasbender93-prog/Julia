import platform
import psutil

def profile():
    vm = psutil.virtual_memory()
    try:
        import subprocess
        if platform.system() == "Windows":
            raw = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command",
                 "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
                text=True, timeout=8, stderr=subprocess.DEVNULL
            )
            gpu = [x.strip() for x in raw.splitlines() if x.strip()]
        else:
            gpu = []
    except Exception:
        gpu = []
    return {
        "system": platform.platform(),
        "processor": platform.processor() or "Não identificado",
        "logical_cpu_count": psutil.cpu_count(logical=True),
        "ram_total_gb": round(vm.total / (1024**3), 2),
        "ram_available_gb": round(vm.available / (1024**3), 2),
        "disk_free_gb": round(psutil.disk_usage("/").free / (1024**3), 2),
        "gpu_names": gpu,
        "note": "VRAM dedicada e aceleração devem ser verificadas com ferramentas específicas do fabricante."
    }
