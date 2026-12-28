"""Laboratório educacional de robótica: simulação isolada, sem controle físico."""
from __future__ import annotations
from .database import audit


def capabilities() -> dict:
    return {
        "mode": "simulation_only",
        "ros2": "Integração futura; não conectada",
        "drones": "Somente simulação 2D nesta versão; nenhum comando é enviado a aeronaves",
        "cameras": "Nenhuma câmera é descoberta ou ativada automaticamente",
        "nearby_devices": "Não há busca por dispositivos próximos ou desprotegidos",
        "authorization": "Integrações futuras exigirão identificação do dispositivo, prova de propriedade/autorização e confirmação explícita"
    }


def simulate_step(x: float, y: float, dx: float, dy: float) -> dict:
    vals = (x, y, dx, dy)
    if any(abs(float(v)) > 100 for v in vals):
        raise ValueError("Valores fora dos limites do simulador.")
    nx, ny = max(-100.0, min(100.0, x + dx)), max(-100.0, min(100.0, y + dy))
    audit("robotics_simulation", f"Posição simulada: {nx:.1f},{ny:.1f}")
    return {"mode": "simulation_only", "position": {"x": nx, "y": ny}, "physical_device_controlled": False}
