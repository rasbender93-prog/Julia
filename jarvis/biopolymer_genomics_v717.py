"""JARVIS 7.17: literature-led biopolymer genomics and biohybrid-carbon research.

This is a conceptual/public-data workspace. It does not design organisms,
constructs, gene edits, expression systems, wet-lab workflows, or nanomaterial
synthesis procedures. It stores research questions and evidence metadata only.
"""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from .database import connect

BIOPOLYMERS = [
 {"id":"bacterial_cellulose","name":"Celulose bacteriana","origin":"microbial extracellular biopolymer","genomics_scope":"Public genome annotations and published transcriptomic studies can be compared at the pathway level for cellulose formation, extracellular matrix organization and biofilm context.","material_roles":["biopolymer scaffold","hydrogel or composite matrix","precursor for separately processed carbon-rich materials"],"carbon_relationship":"Native cellulose is a polysaccharide, not graphene or elemental carbon. Any carbonized derivative is a different material requiring independent structural characterization.","evidence":"established_biopolymer_research","sources":["https://www.ebi.ac.uk/","https://www.ncbi.nlm.nih.gov/geo/"]},
 {"id":"pha","name":"Polihidroxialcanoatos (PHA)","origin":"microbial intracellular storage polyesters","genomics_scope":"Comparative genomics and public omics can describe broad polymer metabolism, carbon assimilation and published variation in PHA-related pathways without inferring an engineering recipe.","material_roles":["biodegradable polymer matrix","blend or coating component","bio-derived carbon feedstock category in materials literature"],"carbon_relationship":"PHA is a polyester biopolymer. It is not a carbon allotrope; downstream carbon materials are a separate research topic.","evidence":"established_biopolymer_research","sources":["https://www.ebi.ac.uk/","https://europepmc.org/"]},
 {"id":"alginate","name":"Alginato","origin":"algal and bacterial extracellular polysaccharide","genomics_scope":"Literature and public sequence annotations can describe alginate-associated biological functions, extracellular polysaccharides and ecological context.","material_roles":["hydrogel matrix","encapsulation material","composite binder"],"carbon_relationship":"Alginate can form a polymeric matrix around pre-existing materials; it does not biologically convert them into graphene or nanotubes.","evidence":"established_biopolymer_research","sources":["https://www.ebi.ac.uk/","https://www.ncbi.nlm.nih.gov/geo/"]},
 {"id":"chitin_chitosan","name":"Quitina e quitosana","origin":"fungal and animal structural polysaccharide; chitosan is derived from chitin","genomics_scope":"Comparative studies can examine structural polysaccharides and organism-level cell-wall or extracellular-matrix biology.","material_roles":["film and scaffold matrix","surface-compatible composite component","bio-derived carbon precursor category"],"carbon_relationship":"These are nitrogen-containing biopolymers, not graphene or CNTs. Carbon-rich products require separate materials characterization.","evidence":"established_biopolymer_research","sources":["https://europepmc.org/","https://www.ebi.ac.uk/"]},
 {"id":"lignocellulose","name":"Celulose, hemicelulose e lignina","origin":"plant biomass polymers","genomics_scope":"Plant genomics and transcriptomics can contextualize biomass composition and cell-wall biology at an observational level.","material_roles":["renewable polymer feedstock","bio-derived carbon precursor","composite reinforcement"],"carbon_relationship":"Biomass-derived carbon materials are often disordered or graphene-like; biological origin does not establish pristine graphene or controlled nanotube geometry.","evidence":"materials_review_and_plant_omics","sources":["https://www.ncbi.nlm.nih.gov/geo/","https://pmc.ncbi.nlm.nih.gov/articles/PMC10238227/"]},
]

BIOHYBRID_RELATIONSHIPS = [
 {"id":"polymer_matrix_existing_graphene","label":"Biopolymer matrix + pre-existing graphene-family material","concept":"Study the interface, dispersion stability, mechanical/electrical properties and biological compatibility reported in published composites.","genomics_role":"Genomics can characterize the biological source of the polymer or published cellular responses; it does not specify graphene lattice formation.","evidence":"review_and_materials_research","guardrail":"Keep graphene as a pre-existing material in this research model; no synthesis recipe."},
 {"id":"polymer_matrix_existing_cnt","label":"Matriz biopolimérica + nanotubos de carbono preexistentes","concept":"Study reported polymer-nanotube interfaces, composite properties and environmental/biological safety evidence.","genomics_role":"Omics can help describe biological responses or source-organism context, not nanotube chirality, diameter or growth control.","evidence":"review_and_materials_research","guardrail":"No nanotube production, functionalization procedure or exposure experiment."},
 {"id":"biomass_derived_carbon","label":"Biomass-derived carbon materials","concept":"Compare feedstock composition and reported material descriptors across peer-reviewed studies.","genomics_role":"Plant/microbial omics can contextualize source biomass composition; material conversion and final structure are separate non-genomic processes.","evidence":"materials_review","guardrail":"Do not equate biochar, graphene-like carbon and pristine graphene."},
 {"id":"cellular_response_nanocarbon","label":"Cellular response to carbon nanomaterials","concept":"Organize published transcriptomic/proteomic observations on cell-material interactions, emphasizing uncertainty and safety context.","genomics_role":"Omics datasets are observational evidence about biological response; association does not establish mechanism or safety.","evidence":"preclinical_and_review","guardrail":"No human or home exposure experiments; no personalized biological interpretation."},
]

RESEARCH_OBJECTIVE = {
 "title":"Genômica de biopolímeros e pesquisa de materiais carbono-biohíbridos",
 "objective":"Build an evidence-traceable computational map linking public genomic/omics annotations of naturally occurring biopolymer systems to published material properties of biopolymers and biohybrid composites containing pre-existing graphene-family materials or carbon nanotubes.",
 "central_question":"Which biological polymer classes and documented cellular-interface mechanisms have credible evidence for supporting useful, safer and more sustainable carbon-material composites, and what can genomics actually explain?",
 "subquestions":[
  "What do public genome annotations and published omics studies say about naturally occurring biopolymer classes?",
  "Which material roles are supported: scaffold, matrix, coating, binder, biomass precursor, or biological interface?",
  "Which reported composite properties are measured directly, and which are inferred?",
  "How do studies characterize environmental persistence, cytotoxicity, biocompatibility and end-of-life impacts?",
  "Where are the evidence gaps between genomic association, cellular mechanism and measured material performance?"
 ],
 "success_criteria":["Every claim linked to a source and evidence class","Clear separation of biopolymer, biochar, graphene-like carbon, graphene and CNTs","No causal claim based solely on genomic correlation","Reproducible analyses of public datasets and metadata","Safety and environmental limitations recorded alongside material properties"],
 "scope":"Public datasets, published literature, descriptive bioinformatics and computational comparisons only; no wet-lab protocols, organism engineering, gene-editing designs or nanomaterial synthesis instructions."
}

def init_v717():
 with connect() as db:
  db.execute("""CREATE TABLE IF NOT EXISTS v717_biopolymer_notes (
   id TEXT PRIMARY KEY, topic_id TEXT NOT NULL, question TEXT NOT NULL,
   interpretation TEXT NOT NULL, evidence_level TEXT NOT NULL,
   source_urls_json TEXT NOT NULL, created_at TEXT NOT NULL)""")

def status():
 return {"available":True,"module":"Biopolymer Genomics & Biohybrid Carbon Research","biopolymer_classes":len(BIOPOLYMERS),"biohybrid_relationships":len(BIOHYBRID_RELATIONSHIPS),"objective":RESEARCH_OBJECTIVE["title"],"mode":"literature_and_public_omics_only","wet_lab_protocols":False,"organism_engineering":False,"gene_editing_design":False,"nanomaterial_synthesis_instructions":False}

def catalog(query=None):
 q=(query or "").strip().casefold()
 polymers=BIOPOLYMERS if not q else [x for x in BIOPOLYMERS if q in json.dumps(x,ensure_ascii=False).casefold()]
 hybrids=BIOHYBRID_RELATIONSHIPS if not q else [x for x in BIOHYBRID_RELATIONSHIPS if q in json.dumps(x,ensure_ascii=False).casefold()]
 return {"biopolymers":polymers,"biohybrid_relationships":hybrids,"count":len(polymers)+len(hybrids),"query":query}

def objective(): return RESEARCH_OBJECTIVE

def topic_map(topic_id):
 item=next((x for x in BIOPOLYMERS+BIOHYBRID_RELATIONSHIPS if x["id"]==topic_id),None)
 if item is None: raise ValueError("Tema não encontrado no catálogo 7.17.")
 return {"topic":item,"research_objective":RESEARCH_OBJECTIVE,"analysis_dimensions":["biological origin and evidence","public genome/omics metadata","polymer/material role","measured material properties","biological and environmental safety","limitations and alternative explanations"],"interpretation_rules":["Genomic association is not proof of causation.","A biopolymer is not an elemental-carbon allotrope.","Graphene-like biomass carbon is not automatically pristine graphene.","CNT geometry and graphene lattice properties are material properties, not direct genomic outputs."]}

def save_note(topic_id,question,interpretation,evidence_level,source_urls=None):
 valid={x["id"] for x in BIOPOLYMERS+BIOHYBRID_RELATIONSHIPS}
 if topic_id not in valid: raise ValueError("Tema não encontrado.")
 question=(question or "").strip(); interpretation=(interpretation or "").strip()
 if not question or len(question)>500: raise ValueError("A pergunta deve conter de 1 a 500 caracteres.")
 if not interpretation or len(interpretation)>3000: raise ValueError("A nota deve conter de 1 a 3000 caracteres.")
 allowed={"review","computational","preclinical","hypothesis","not_assessed"}
 if evidence_level not in allowed: raise ValueError("Nível de evidência inválido.")
 urls=[u for u in (source_urls or []) if isinstance(u,str) and u.startswith("https://")][:10]
 ident=str(uuid.uuid4()); created=datetime.now(timezone.utc).isoformat(); init_v717()
 with connect() as db: db.execute("INSERT INTO v717_biopolymer_notes VALUES(?,?,?,?,?,?,?)",(ident,topic_id,question,interpretation,evidence_level,json.dumps(urls),created))
 return {"id":ident,"topic_id":topic_id,"created_at":created}

def list_notes(limit=30):
 init_v717(); limit=max(1,min(int(limit),100))
 with connect() as db: rows=db.execute("SELECT * FROM v717_biopolymer_notes ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
 out=[]
 for row in rows:
  x=dict(row); x["source_urls"]=json.loads(x.pop("source_urls_json")); out.append(x)
 return out
