"""Cálculos básicos de ângulos articulares a partir de pontos fornecidos."""
from __future__ import annotations
import math
from .database import audit


def joint_angle(a: list[float], b: list[float], c: list[float]) -> dict:
    if any(len(p) != 2 for p in (a, b, c)):
        raise ValueError("Cada ponto deve conter coordenadas [x, y].")
    ax, ay = float(a[0]) - float(b[0]), float(a[1]) - float(b[1])
    cx, cy = float(c[0]) - float(b[0]), float(c[1]) - float(b[1])
    na, nc = math.hypot(ax, ay), math.hypot(cx, cy)
    if na == 0 or nc == 0:
        raise ValueError("Os pontos não podem coincidir.")
    cosine = max(-1.0, min(1.0, (ax * cx + ay * cy) / (na * nc)))
    angle = math.degrees(math.acos(cosine))
    audit("biomechanics_angle", f"Ângulo geométrico calculado: {angle:.1f} graus")
    return {"angle_degrees": round(angle, 1), "method": "2D geometry from supplied landmarks", 
            "limitations": ["Não é avaliação clínica.", "Não corrige perspectiva, escala ou oclusão.",
                            "Use apenas imagens próprias ou com consentimento.",
                            "Nesta versão não há reconhecimento automático de pessoas nem análise de técnicas de combate."]}
