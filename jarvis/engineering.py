"""Educational engineering workbench and benign CAD prototype generator."""
from __future__ import annotations
import math
from .database import audit

DISCIPLINES = [
    {"id": "mechanical", "name": "Engenharia mecânica", "areas": ["cinemática", "materiais", "termodinâmica conceitual", "tolerâncias", "simulação"]},
    {"id": "electrical", "name": "Engenharia elétrica", "areas": ["circuitos de baixa tensão em simulação", "eletrônica conceitual", "sensores", "instrumentação", "energia"]},
    {"id": "software", "name": "Engenharia de software", "areas": ["requisitos", "arquitetura", "testes", "confiabilidade", "segurança"]},
    {"id": "cad_3d", "name": "CAD e fabricação aditiva", "areas": ["modelagem paramétrica", "malhas 3D", "orientação de impressão", "tolerâncias", "preparação de protótipos"]},
]

def capabilities() -> dict:
    return {"disciplines": DISCIPLINES, "mode": "projeto_conceitual_e_simulacao",
            "physical_actuation": False, "certification": False,
            "note": "Cálculos e modelos são preliminares. Peças estruturais, elétricas ou de segurança exigem revisão de profissional habilitado e validação adequada."}

def voltage_divider(vin: float, r1_ohms: float, r2_ohms: float) -> dict:
    if not all(math.isfinite(x) for x in (vin, r1_ohms, r2_ohms)):
        raise ValueError("Use valores numéricos finitos.")
    if vin < 0 or vin > 24:
        raise ValueError("A simulação aceita somente fonte ideal entre 0 e 24 V.")
    if r1_ohms <= 0 or r2_ohms <= 0 or r1_ohms > 1e9 or r2_ohms > 1e9:
        raise ValueError("Resistências devem ser positivas e limitadas a 1 GΩ.")
    current = vin / (r1_ohms + r2_ohms)
    vout = vin * r2_ohms / (r1_ohms + r2_ohms)
    audit("engineering_voltage_divider", "Cálculo ideal de divisor resistivo")
    return {"mode": "ideal_simulation_only", "input_voltage_v": round(vin, 6),
            "output_voltage_v": round(vout, 6), "current_a": round(current, 9),
            "power_r1_w": round(current * current * r1_ohms, 9),
            "power_r2_w": round(current * current * r2_ohms, 9),
            "warning": "Não é instrução de montagem. Não conectar à rede elétrica nem usar como projeto físico sem revisão."}

def enclosure_scad(width_mm: float, depth_mm: float, height_mm: float,
                   wall_mm: float = 2.0, corner_mm: float = 3.0) -> dict:
    vals = (width_mm, depth_mm, height_mm, wall_mm, corner_mm)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("Dimensões devem ser números finitos.")
    if not (20 <= width_mm <= 200 and 20 <= depth_mm <= 200 and 10 <= height_mm <= 100):
        raise ValueError("Dimensões fora da faixa permitida para este protótipo.")
    if not (1.2 <= wall_mm <= 5 and 0 <= corner_mm <= 10):
        raise ValueError("Espessura ou raio de canto fora da faixa permitida.")
    if wall_mm * 2 >= min(width_mm, depth_mm):
        raise ValueError("Paredes muito espessas para as dimensões informadas.")
    if corner_mm > min(width_mm, depth_mm, height_mm) / 2:
        raise ValueError("O raio de canto não pode exceder metade da menor dimensão.")
    code = f"""// JARVIS CAD draft — generic open-top prototype enclosure
// Educational model only; verify printer/material tolerances before use.
$fn = 48;
W = {width_mm:.2f};
D = {depth_mm:.2f};
H = {height_mm:.2f};
wall = {wall_mm:.2f};
corner = {corner_mm:.2f};

module rounded_box(x, y, z, r) {{
    minkowski() {{
        cube([x-2*r, y-2*r, z-2*r], center=false);
        sphere(r=r);
    }}
}}

difference() {{
    if (corner > 0)
        rounded_box(W, D, H, corner);
    else
        cube([W, D, H]);
    translate([wall, wall, wall])
        cube([W-2*wall, D-2*wall, H], center=false);
}}
"""
    audit("engineering_cad_draft", "Código OpenSCAD de caixa genérica criado")
    return {"format": "openscad", "filename": "jarvis_generic_enclosure.scad",
            "source": code,
            "dimensions_mm": {"width": width_mm, "depth": depth_mm, "height": height_mm, "wall": wall_mm},
            "physical_validation_required": True,
            "limitations": ["não é peça estrutural", "não contém suportes elétricos", "não é certificada", "revisar folgas e material antes de imprimir"]}

def design_brief(title: str, discipline: str, objective: str) -> dict:
    if discipline not in {d["id"] for d in DISCIPLINES}:
        raise ValueError("Disciplina não reconhecida.")
    if len(title.strip()) < 3 or len(objective.strip()) < 10:
        raise ValueError("Informe título e objetivo com mais detalhes.")
    audit("engineering_design_brief", f"Brief preliminar: {discipline}")
    return {"title": title.strip()[:120], "discipline": discipline,
            "objective": objective.strip()[:2000],
            "workflow": ["requisitos e restrições", "conceito e alternativas", "cálculos preliminares", "modelo/simulação", "revisão independente", "protótipo supervisionado"],
            "approval_required_before_fabrication": True, "certified_design": False}
