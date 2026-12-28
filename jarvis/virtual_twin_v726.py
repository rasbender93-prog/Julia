"""JARVIS 7.26: synthetic telemetry and descriptive digital-twin sandbox.
No hardware I/O, firmware execution, actuation, or physical-process control.
"""
from __future__ import annotations
import math

PLATFORMS = ("arduino", "esp32", "raspberry_pi")


def status():
    return {
        "module": "JARVIS 7.26 Virtual Sensor & Digital Twin Lab",
        "available": True,
        "capabilities": [
            "geração determinística de séries sintéticas",
            "filtro de média móvel",
            "limites de referência configuráveis e sinalização de eventos",
            "resumo estatístico descritivo",
            "contrato de telemetria independente de plataforma",
            "cenário de gêmeo digital em máquina de estados abstrata",
        ],
        "platforms": list(PLATFORMS),
        "disabled": ["GPIO/USB/serial", "rádio Wi-Fi/Bluetooth", "flash de firmware", "atuadores", "controle de processos físicos"],
        "evidence": "Todos os valores gerados são sintéticos e não representam medições, calibração ou desempenho de equipamento real.",
    }


def simulate_telemetry(d):
    name = str(d.get("signal_name", "sinal")).strip()
    if not 1 <= len(name) <= 60:
        raise ValueError("Nome do sinal deve ter de 1 a 60 caracteres.")
    n = d.get("points", 20)
    if isinstance(n, bool) or not isinstance(n, int) or not 3 <= n <= 200:
        raise ValueError("Informe de 3 a 200 pontos.")
    baseline = d.get("baseline", 10)
    amplitude = d.get("amplitude", 2)
    lower = d.get("lower_limit", 5)
    upper = d.get("upper_limit", 15)
    for key, val in (("baseline", baseline), ("amplitude", amplitude), ("lower_limit", lower), ("upper_limit", upper)):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or abs(val) > 1_000_000:
            raise ValueError(f"{key} deve ser um número finito dentro dos limites.")
    if amplitude < 0 or lower >= upper:
        raise ValueError("Amplitude deve ser não negativa e limite inferior menor que o superior.")
    window = d.get("window", 3)
    if isinstance(window, bool) or not isinstance(window, int) or not 1 <= window <= 20:
        raise ValueError("Janela deve ser um inteiro entre 1 e 20.")
    raw = [round(float(baseline) + float(amplitude) * math.sin(2 * math.pi * i / max(3, n - 1)), 5) for i in range(n)]
    filtered = [round(sum(raw[max(0, i-window+1):i+1]) / len(raw[max(0, i-window+1):i+1]), 5) for i in range(n)]
    events = [{"index": i, "value": v, "kind": "above_upper" if v > upper else "below_lower"}
              for i, v in enumerate(filtered) if v > upper or v < lower]
    return {
        "mode": "synthetic_telemetry", "signal_name": name,
        "samples": [{"index": i, "raw": raw[i], "filtered": filtered[i]} for i in range(n)],
        "summary": {"count": n, "minimum": min(raw), "maximum": max(raw), "mean": round(sum(raw)/n, 5), "events": len(events)},
        "events": events, "limits": {"lower": lower, "upper": upper}, "moving_average_window": window,
        "physical_equivalence": False,
        "note": "Série matemática sintética. Limites são parâmetros demonstrativos, não limites clínicos, laboratoriais ou de segurança.",
    }


def simulate_twin(d):
    states = d.get("states")
    transitions = d.get("transitions", [])
    initial = d.get("initial_state")
    if not isinstance(states, list) or not 1 <= len(states) <= 15 or any(not isinstance(s, str) or not s.strip() or len(s) > 40 for s in states) or len(set(states)) != len(states):
        raise ValueError("Informe de 1 a 15 estados abstratos únicos.")
    if initial not in states:
        raise ValueError("Estado inicial deve pertencer à lista.")
    if not isinstance(transitions, list) or len(transitions) > 40:
        raise ValueError("Informe até 40 transições.")
    current, trace = initial, [initial]
    for item in transitions:
        if not isinstance(item, dict) or item.get("from") != current or item.get("to") not in states:
            raise ValueError("Transição inválida ou incompatível com o estado atual.")
        current = item["to"]
        trace.append(current)
    return {"mode": "abstract_digital_twin", "trace": trace, "transition_count": len(transitions), "final_state": current,
            "physical_equivalence": False,
            "note": "Gêmeo digital conceitual: não está conectado a sensores, equipamentos ou processos reais."}
