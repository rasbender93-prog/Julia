"""JARVIS 7.23: descriptive biomaterials reference catalog; no synthesis or process design."""
from __future__ import annotations

MATERIALS = {
    "chitin": {
        "name": "Quitina", "class": "Polissacarídeo estrutural",
        "monomer_reference": "N-acetil-D-glicosamina",
        "research_dimensions": ["organização/cristalinidade", "origem e sustentabilidade", "propriedades mecânicas publicadas", "biocompatibilidade reportada", "limitações de processamento"],
        "caveat": "Os valores e o desempenho variam conforme origem, forma cristalina, pureza e método de caracterização; consultar a fonte primária.",
        "structure_status": "Unidade repetitiva conceitual; não representa uma cadeia real medida."
    },
    "chitosan": {
        "name": "Quitosana", "class": "Polissacarídeo derivado da quitina",
        "monomer_reference": "Glucosamina e N-acetil-D-glicosamina",
        "research_dimensions": ["grau de desacetilação reportado", "massa molar reportada", "solubilidade documentada", "hidrogéis e filmes descritos", "biocompatibilidade e limitações"],
        "caveat": "Não existe um único conjunto universal de propriedades: composição, massa molar e condições de caracterização influenciam os resultados.",
        "structure_status": "Unidade repetitiva conceitual; composição depende do grau de desacetilação."
    },
    "cellulose": {
        "name": "Celulose", "class": "Polissacarídeo estrutural",
        "monomer_reference": "Unidades de glicose",
        "research_dimensions": ["organização/cristalinidade", "morfologia de fibras", "propriedades mecânicas publicadas", "fontes e sustentabilidade", "biocompósitos descritos"],
        "caveat": "Distinguir celulose vegetal, microfibrilada, nanocelulose e celulose bacteriana; não são materiais intercambiáveis.",
        "structure_status": "Unidade repetitiva conceitual, sem geometria experimental atribuída."
    },
    "alginate": {
        "name": "Alginato", "class": "Polissacarídeo",
        "monomer_reference": "Ácidos β-D-manurônico e α-L-gulurônico",
        "research_dimensions": ["composição M/G reportada", "reologia publicada", "hidrogéis documentados", "estabilidade e limitações", "aplicações biomédicas estudadas"],
        "caveat": "A composição e a distribuição dos blocos influenciam as propriedades; comparar apenas dados com métodos compatíveis.",
        "structure_status": "Unidades constituintes conceituais; sem modelo conformacional predito."
    },
    "pha": {
        "name": "PHA", "class": "Família de poliésteres",
        "monomer_reference": "Unidades de hidroxialcanoatos",
        "research_dimensions": ["composição monomérica reportada", "propriedades térmicas publicadas", "propriedades mecânicas publicadas", "biodegradação documentada", "aplicações biomédicas estudadas"],
        "caveat": "PHA designa uma família de materiais; propriedades dependem da composição e da arquitetura do polímero.",
        "structure_status": "Unidade repetitiva conceitual; não descreve uma amostra específica."
    }
}


def catalog():
    return {key: {**value, "id": key} for key, value in MATERIALS.items()}


def compare(ids):
    if not isinstance(ids, list) or not 2 <= len(ids) <= 5:
        raise ValueError("Selecione de 2 a 5 materiais para comparação.")
    if len(set(ids)) != len(ids) or any(item not in MATERIALS for item in ids):
        raise ValueError("A seleção contém materiais repetidos ou desconhecidos.")
    return {
        "materials": [{"id": item, **MATERIALS[item]} for item in ids],
        "comparison_policy": "Qualitativa e documental; não atribui notas nem presume superioridade.",
        "numeric_properties": "Não fornecidas sem uma fonte e condições de caracterização identificadas.",
        "recommended_next_step": "Adicionar referências primárias e registrar método, unidade, condições, amostra e limitações antes de comparar valores numéricos.",
        "not_for": ["síntese ou fabricação", "otimização de processos", "previsão de desempenho clínico", "seleção de formulações farmacêuticas"]
    }
