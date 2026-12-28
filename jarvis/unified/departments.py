from dataclasses import dataclass

@dataclass(frozen=True)
class Department:
    id: str
    title: str
    description: str
    capabilities: tuple[str, ...]
    review_required: bool = False

DEPARTMENTS = (
    Department("academic", "Professor multidisciplinar", "Ensino, orientação e avaliação pedagógica.", ("teach", "explain", "curriculum", "exercises")),
    Department("research", "Pesquisa científica", "Busca, síntese e avaliação crítica de evidências.", ("literature_review", "source_check", "evidence_synthesis")),
    Department("genetics", "Genética e bioinformática", "Análise computacional, genômica e literatura especializada.", ("bioinformatics", "sequence_analysis", "variant_annotation"), True),
    Department("chemistry", "Química e materiais", "Literatura, modelagem molecular e ciência de materiais.", ("chemical_literature", "molecular_modeling", "materials_research"), True),
    Department("engineering", "Engenharia", "Cálculos, modelagem, simulação e prototipagem digital.", ("modeling", "simulation", "technical_design")),
    Department("medicine", "Ciências da saúde", "Educação em saúde e análise de evidências clínicas.", ("health_education", "clinical_literature", "evidence_review"), True),
    Department("legal", "Pesquisa jurídica", "Legislação, jurisprudência, análise e minutas.", ("legislation_search", "case_law_search", "document_drafting", "argument_analysis"), True),
    Department("reviewer", "Revisão e auditoria", "Checagem de fontes, citações, consistência e riscos.", ("fact_check", "citation_audit", "risk_review"), True),
    Department("finance_education", "Educação financeira", "Conceitos financeiros, cálculos hipotéticos e avaliação de riscos sem recomendar ativos ou executar operações.", ("financial_literacy", "compound_interest", "inflation", "risk_education", "scenario_calculation"), True),
)
BY_ID = {d.id: d for d in DEPARTMENTS}

KEYWORDS = {
    "academic": ("ensinar", "aula", "explicar", "professor", "curso", "exercício"),
    "research": ("pesquisar", "artigo", "evidência", "bibliografia", "revisão sistemática"),
    "genetics": ("genética", "genoma", "dna", "rna", "bioinformática", "sequência genética"),
    "chemistry": ("química", "molécula", "reação química", "material", "composto"),
    "engineering": ("engenharia", "projeto", "circuito", "protótipo", "simulação"),
    "medicine": ("medicina", "saúde", "clínica", "epidemiologia", "diagnóstico"),
    "legal": ("lei", "direito", "jurisprudência", "jurisprudencia", "legislação", "legislacao", "contrato", "parecer", "processo jurídico", "processo juridico"),
    "finance_education": ("educação financeira", "juros compostos", "inflação", "diversificação", "risco financeiro", "demonstrações financeiras", "planejamento financeiro"),
}

def classify(text: str) -> str:
    value = text.casefold()
    scores = {dept: sum(1 for term in terms if term in value) for dept, terms in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "research"
