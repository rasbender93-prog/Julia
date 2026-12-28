"""Repository capability catalog: adapters are opt-in and fail closed."""
from __future__ import annotations
import os, importlib.util
from pathlib import Path

REPOSITORIES = {
 "orca":{"url":"https://github.com/stablyai/orca","domain":"agent_orchestration","mode":"reviewable_task_orchestration","approval":"each task and file/command change","status":"planned_adapter"},
 "openjarvis":{"url":"https://github.com/open-jarvis/OpenJarvis","domain":"local_inference","mode":"loopback_simple_chat_only","approval":"per message; no history, tools, skills or autonomous agents","status":"integrated_optional_adapter"},
 "strata":{"url":"https://github.com/Niko1221/Strata","domain":"local_inference","mode":"local_model_runtime","approval":"model download and runtime configuration","status":"planned_adapter"},
 "magnitude":{"url":"https://github.com/magnitudedev/magnitude","domain":"local_inference","mode":"hardware_aware_local_inference","approval":"model download and runtime configuration","status":"planned_adapter"},
 "wifi_optimizer":{"url":"https://github.com/zemul/wifi-optimizer","domain":"connectivity","mode":"read_only_diagnostics_first","approval":"each network setting change","status":"planned_adapter"},
 "wifi_radar":{"url":"https://github.com/KevinB2212/wifi-radar","domain":"connectivity_privacy","mode":"disabled_until_privacy_review","approval":"not enabled; no person/device tracking","status":"restricted"},
 "runpod_plugins":{"url":"https://github.com/runpod/runpod-plugins-official","domain":"cloud_compute","mode":"remote_gpu_jobs","approval":"per job, budget, region and data transfer","status":"planned_adapter"},
 "moneyprinterturbo":{"url":"https://github.com/harry0703/MoneyPrinterTurbo","domain":"media","mode":"draft_video_pipeline","approval":"review script/assets; explicit publish approval","status":"planned_adapter"},
 "opentoonz":{"url":"https://github.com/opentoonz/opentoonz","domain":"animation","mode":"2d_animation_project_handoff","approval":"project file write/export","status":"planned_adapter"},
 "freemocap":{"url":"https://github.com/freemocap/freemocap","domain":"motion_capture","mode":"consented_local_motion_capture","approval":"consent of every identifiable participant","status":"planned_adapter"},
 "natron":{"url":"https://github.com/NatronGitHub/Natron","domain":"compositing","mode":"node_compositing_project_handoff","approval":"project file write/render","status":"planned_adapter"},
 "juridico_open":{"url":"https://github.com/criptogus/juridico-open","domain":"legal_research","mode":"read_only_legislation_search","approval":"professional verification; no autonomous legal action","status":"planned_adapter"},
 "openvpn":{"url":"https://github.com/OpenVPN/openvpn","domain":"private_network_connectivity","mode":"consented_private_tunnel","approval":"each install, profile enrollment, tunnel start and network change","status":"planned_adapter"},
 "rea":{"url":"https://github.com/morluto/rea","domain":"software_analysis","mode":"authorized_read_only_analysis","approval":"prove ownership or written authorization per target","status":"restricted_until_scope_configured"},
}
def repository_status():
    rows=[]
    for key, spec in REPOSITORIES.items():
        row={"id":key,**spec,"connected":False,"execution_enabled":False}
        if key=="magnitude":
            row["local_binary_detected"]=bool(__import__("shutil").which("magnitude"))
        if key=="openjarvis":
            from .openjarvis_connector import status as openjarvis_status
            live = openjarvis_status()
            row.update({"connected": live.get("reachable", False),
                        "execution_enabled": live.get("execution_enabled", False),
                        "runtime_status": live.get("mode", "unknown")})
        rows.append(row)
    return {"repositories":rows,"principle":"catalogue entries are not live integrations by default; OpenJarvis is the sole optional local API adapter and remains fail-closed until local configuration is verified and each message is confirmed"}
