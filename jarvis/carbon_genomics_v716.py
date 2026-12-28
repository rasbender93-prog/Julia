"""JARVIS 7.16 — conceptual research map: genomics and carbon-based materials.

This module catalogs public research concepts and material classes. It does not
provide wet-lab procedures, organism engineering, gene-editing instructions,
construct design, or synthesis parameters. Genomics is treated as an evidence
source for biological pathways and biological templates, not as a direct recipe
for graphene or other allotropes.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from .database import connect

MATERIALS = [
    {
        "id": "graphene",
        "name": "Graphene / reduced graphene oxide composites",
        "class": "carbon_nanostructure",
        "carbon_form": "sp2 carbon sheet; reduced graphene oxide is a chemically modified graphene-related material",
        "genomics_relationship": "Microbial biofilms and extracellular electron-transfer biology have been studied at interfaces with pre-existing graphene-family materials. Genomics can characterize organisms and pathways associated with these interfaces; it does not encode a graphene sheet directly.",
        "evidence_level": "review_and_preclinical_materials_research",
        "caveat": "Distinguish biologically mediated modification or assembly from de-novo biological synthesis of pristine graphene.",
        "references": ["https://pmc.ncbi.nlm.nih.gov/articles/PMC6309613/", "https://doi.org/10.1002/aenm.202204259"],
    },
    {
        "id": "carbon_nanotubes",
        "name": "Carbon nanotubes and biohybrid composites",
        "class": "carbon_nanostructure",
        "carbon_form": "cylindrical sp2 carbon nanostructure",
        "genomics_relationship": "Research often concerns biological compatibility, biointerfaces, or organisms combined with existing carbon nanomaterials. Genomic data may characterize biological responses; it is not a validated direct genetic blueprint for nanotube growth.",
        "evidence_level": "review_and_materials_research",
        "caveat": "Do not infer that a genomic pathway alone determines nanotube chirality, diameter, or purity.",
        "references": ["https://pmc.ncbi.nlm.nih.gov/articles/PMC6309613/", "https://doi.org/10.1002/aenm.202204259"],
    },
    {
        "id": "biochar_biocarbon",
        "name": "Biomass-derived carbon / biochar",
        "class": "bio_derived_carbon",
        "carbon_form": "heterogeneous carbon-rich solid derived from biological biomass",
        "genomics_relationship": "Genomics and metagenomics can help describe biomass source organisms, carbon metabolism, and microbial ecology before material conversion. The final carbon structure is strongly affected by downstream non-biological processing and characterization.",
        "evidence_level": "established_materials_research",
        "caveat": "A biological origin does not mean the final carbon structure is genetically templated.",
        "references": ["https://doi.org/10.1016/j.carbon.2023.118564", "https://doi.org/10.1002/aenm.202204259"],
    },
    {
        "id": "bacterial_cellulose",
        "name": "Bacterial nanocellulose and carbonized derivatives",
        "class": "bio_template_polymer",
        "carbon_form": "cellulose is a carbon-containing biopolymer; carbonized derivatives are a separate material class",
        "genomics_relationship": "Genomics can annotate cellulose biosynthesis and extracellular-matrix biology at a pathway level. The native product is cellulose, not graphene or elemental carbon.",
        "evidence_level": "established_biopolymer_research",
        "caveat": "Keep native bacterial cellulose separate from any later carbon-derived material.",
        "references": ["https://onlinelibrary.wiley.com/doi/full/10.1002/anie.202113286", "https://doi.org/10.1002/aenm.202204259"],
    },
    {
        "id": "carbon_dots",
        "name": "Carbon dots and bio-derived fluorescent carbon materials",
        "class": "carbon_nanostructure",
        "carbon_form": "small carbon-rich fluorescent nanomaterials with variable composition and surface chemistry",
        "genomics_relationship": "Genomic information can describe biological source systems or be used in literature-level comparisons, but does not by itself specify particle size, optical properties, or surface chemistry.",
        "evidence_level": "emerging_materials_research",
        "caveat": "Properties depend on composition and characterization; avoid treating all carbon dots as one uniform substance.",
        "references": ["https://doi.org/10.1002/aenm.202204259"],
    },
    {
        "id": "calcium_carbonate_biomineral",
        "name": "Microbially mediated calcium carbonate biominerals",
        "class": "inorganic_carbonate_mineral",
        "carbon_form": "CaCO3 mineral; not an elemental-carbon allotrope",
        "genomics_relationship": "Genomic and multi-omics studies can investigate metabolism, extracellular polymers, and biologically controlled or induced mineralization. Mechanisms differ among organisms and systems.",
        "evidence_level": "review_and_mechanistic_research",
        "caveat": "A carbonate mineral contains carbon chemically but is not graphene, graphite, diamond, or carbon nanotube.",
        "references": ["https://link.springer.com/article/10.1007/s43939-020-00001-9", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8293141/"],
    },
]

BIOLOGY_DOMAINS = [
    {"id": "carbon_fixation", "label": "Carbon fixation and central carbon metabolism", "genomics_use": "Compare annotated pathways and published transcriptomic/metagenomic datasets to understand how biological systems assimilate inorganic carbon.", "not_a_claim": "Carbon fixation does not itself imply production of graphene or another allotrope."},
    {"id": "extracellular_matrix", "label": "Extracellular matrix, cellulose and biofilms", "genomics_use": "Study published annotations related to extracellular polymers, biological scaffolds, and biofilm architecture.", "not_a_claim": "A polymeric scaffold is not equivalent to a crystalline carbon nanostructure."},
    {"id": "redox_electron_transfer", "label": "Redox biology and extracellular electron transfer", "genomics_use": "Compare literature and public annotations concerning electron-transfer biology at material interfaces.", "not_a_claim": "An observed biointerface does not establish a general-purpose biological graphene synthesis pathway."},
    {"id": "biomineralization", "label": "Biomineralization and carbonate formation", "genomics_use": "Organize evidence on biological control, metabolic induction, and extracellular matrices involved in mineral formation.", "not_a_claim": "Carbonate biominerals are chemically distinct from elemental-carbon materials."},
]


def init_v716() -> None:
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v716_carbon_research_notes (
            id TEXT PRIMARY KEY, material_id TEXT NOT NULL, question TEXT NOT NULL,
            interpretation TEXT NOT NULL, evidence_level TEXT NOT NULL,
            source_urls_json TEXT NOT NULL, created_at TEXT NOT NULL
        )""")


def status() -> dict:
    return {"available": True, "module": "Carbon materials × genomics research map",
            "catalog_materials": len(MATERIALS), "biology_domains": len(BIOLOGY_DOMAINS),
            "mode": "literature_and_public_data_conceptual", "wet_lab_protocols": False,
            "genetic_engineering_design": False, "organism_or_sequence_design": False,
            "important_distinction": "Genomics can characterize biological pathways and interfaces; it does not directly encode graphene, nanotube geometry, or carbon-allotrope structure."}


def catalog(query: str | None = None) -> dict:
    q = (query or "").strip().casefold()
    mats = MATERIALS if not q else [m for m in MATERIALS if q in json.dumps(m, ensure_ascii=False).casefold()]
    domains = BIOLOGY_DOMAINS if not q else [d for d in BIOLOGY_DOMAINS if q in json.dumps(d, ensure_ascii=False).casefold()]
    return {"materials": mats, "biology_domains": domains, "count": len(mats), "query": query}


def research_map(material_id: str) -> dict:
    material = next((m for m in MATERIALS if m["id"] == material_id), None)
    if material is None:
        raise ValueError("Material não encontrado no catálogo 7.16.")
    return {"material": material, "related_biology_domains": BIOLOGY_DOMAINS,
            "research_questions": [
                "Que evidência publicada relaciona vias metabólicas ou estruturas extracelulares ao material?",
                "O organismo atua como fonte de carbono, molde biológico, agente de transformação ou apenas interface?",
                "Quais propriedades foram medidas diretamente e quais são apenas inferidas a partir de dados genômicos?",
                "Que dados públicos de genoma, transcriptoma ou proteoma sustentam a associação?",
            ],
            "interpretation_guardrails": [
                "Separar carbono elementar, materiais carbonáceos, polímeros biológicos e minerais carbonatos.",
                "Não inferir causalidade a partir de correlação ômica.",
                "Não interpretar associação de genes como receita de síntese de materiais.",
            ]}


def save_research_note(material_id: str, question: str, interpretation: str, evidence_level: str, source_urls: list[str] | None = None) -> dict:
    init_v716()
    if material_id not in {m["id"] for m in MATERIALS}:
        raise ValueError("Material não encontrado.")
    question = (question or "").strip()
    interpretation = (interpretation or "").strip()
    if not question or len(question) > 500:
        raise ValueError("A pergunta deve conter de 1 a 500 caracteres.")
    if not interpretation or len(interpretation) > 3000:
        raise ValueError("A interpretação deve conter de 1 a 3000 caracteres.")
    allowed = {"review", "human_study", "preclinical", "computational", "hypothesis", "not_assessed"}
    if evidence_level not in allowed:
        raise ValueError("Nível de evidência inválido.")
    urls = [u for u in (source_urls or []) if isinstance(u, str) and u.startswith("https://")][:10]
    note_id = str(uuid.uuid4())
    created = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        db.execute("INSERT INTO v716_carbon_research_notes VALUES(?,?,?,?,?,?,?)",
                   (note_id, material_id, question, interpretation, evidence_level, json.dumps(urls), created))
    return {"id": note_id, "material_id": material_id, "created_at": created}


def list_research_notes(limit: int = 30) -> list[dict]:
    init_v716()
    limit = max(1, min(int(limit), 100))
    with connect() as db:
        rows = db.execute("SELECT * FROM v716_carbon_research_notes ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["source_urls"] = json.loads(item.pop("source_urls_json"))
        result.append(item)
    return result
