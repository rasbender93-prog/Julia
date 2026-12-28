"""JARVIS 7.18: public multi-omics metadata catalogue.

This module creates reproducible search links and stores user-reviewed metadata
records. It does not download sequence data, run remote jobs, or infer biological
engineering instructions.
"""
from __future__ import annotations
import json, re, uuid
from datetime import datetime, timezone
from urllib.parse import quote_plus
from .database import connect

DOMAINS = {"all", "genome", "transcriptome", "proteome", "literature", "biopolymer"}
SOURCES = [
 {"id":"ncbi_geo","name":"NCBI GEO","kind":"transcriptome","access":"public_search","url":"https://www.ncbi.nlm.nih.gov/geo/","query_url":"https://www.ncbi.nlm.nih.gov/gds/?term={query}","coverage":"Functional genomics studies and descriptive dataset metadata; Entrez access exposes GEO metadata, not automatically all raw data.","evidence_note":"Dataset metadata is not equivalent to reanalysed expression evidence.","citation":"NCBI GEO Programmatic Access"},
 {"id":"ena","name":"European Nucleotide Archive (ENA)","kind":"genome","access":"public_portal","url":"https://www.ebi.ac.uk/ena/browser/home","query_url":"https://www.ebi.ac.uk/ena/browser/search? query={query}","coverage":"Public nucleotide sequence archive and associated study/sample/run metadata.","evidence_note":"Accession and sample context must be checked before comparing studies.","citation":"EMBL-EBI ENA"},
 {"id":"uniprot","name":"UniProtKB","kind":"proteome","access":"public_search","url":"https://www.uniprot.org/","query_url":"https://www.uniprot.org/uniprotkb?query={query}","coverage":"Protein knowledgebase with annotations, cross-references and evidence attribution.","evidence_note":"Distinguish reviewed/curated annotations from computational predictions.","citation":"UniProt API documentation"},
 {"id":"ebi_proteins","name":"EMBL-EBI Proteins API","kind":"proteome","access":"public_api_documentation","url":"https://www.ebi.ac.uk/proteins/api/doc/","query_url":"https://www.ebi.ac.uk/proteins/api/","coverage":"Protein features, proteomes, taxonomy and mapped large-scale studies.","evidence_note":"API documentation and rate limits should be checked before automated use.","citation":"EMBL-EBI Proteins API"},
 {"id":"biostudies","name":"EMBL-EBI BioStudies","kind":"literature","access":"public_search","url":"https://www.ebi.ac.uk/biostudies/","query_url":"https://www.ebi.ac.uk/biostudies/studies?query={query}","coverage":"Study-level metadata and links to associated datasets.","evidence_note":"Private or embargoed records are outside this public-only workflow.","citation":"EMBL-EBI BioStudies help"},
 {"id":"europe_pmc","name":"Europe PMC","kind":"literature","access":"public_search","url":"https://europepmc.org/","query_url":"https://europepmc.org/search?query={query}","coverage":"Biomedical and life-sciences literature, abstracts and linked full text where available.","evidence_note":"Abstract-level statements should not be treated as full-text methods or results.","citation":"Europe PMC"},
 {"id":"pubmed","name":"PubMed","kind":"literature","access":"public_search","url":"https://pubmed.ncbi.nlm.nih.gov/","query_url":"https://pubmed.ncbi.nlm.nih.gov/?term={query}","coverage":"Biomedical literature records and bibliographic metadata.","evidence_note":"Publication record is not itself proof of a material property or causal mechanism.","citation":"NCBI PubMed"},
]
TOPIC_TERMS = {
 "biopolymer":"(bacterial cellulose OR polyhydroxyalkanoate OR PHA OR alginate OR chitin OR chitosan OR lignocellulose)",
 "genome":"(microbial genome OR comparative genomics OR genome annotation)",
 "transcriptome":"(transcriptomics OR RNA-seq OR gene expression)",
 "proteome":"(proteomics OR protein annotation OR proteome)",
 "literature":"(biopolymer OR biohybrid composite OR carbon nanomaterial)",
}
def status():
 return {"module":"JARVIS 7.18 Multi-Omics Metadata Discovery","available":True,
 "source_count":len(SOURCES),"domains":sorted(DOMAINS),"live_api_fetch":False,
 "sequence_download":False,"automated_biological_inference":False,
 "mode":"public metadata discovery and user-reviewed records",
 "scope":"genomics/transcriptomics/proteomics literature relevant to biopolymer and biohybrid-carbon research"}
def sources():
 return {"sources":SOURCES,"disclaimer":"Availability, licensing, accession details and evidence level must be verified at the source before reuse."}
def query_links(query: str, domain: str="all"):
 q=" ".join(str(query).split())
 if len(q)<2 or len(q)>180: raise ValueError("A consulta deve ter entre 2 e 180 caracteres.")
 if domain not in DOMAINS: raise ValueError("Domínio de pesquisa desconhecido.")
 safe=quote_plus(q)
 selected=[s for s in SOURCES if domain=="all" or s["kind"]==domain or (domain=="biopolymer" and s["kind"] in {"genome","transcriptome","proteome","literature"})]
 links=[]
 for s in selected:
  template=s["query_url"]
  url=template.replace("{query}",safe)
  url=url.replace("? query=","?query=")
  links.append({"source_id":s["id"],"name":s["name"],"url":url,"kind":s["kind"],"coverage":s["coverage"],"evidence_note":s["evidence_note"]})
 return {"query":q,"domain":domain,"links":links,"mode":"link_generation_only","results_fetched":False}
def init_v718():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS omics_records_v718 (
   id TEXT PRIMARY KEY, source_id TEXT NOT NULL, accession TEXT NOT NULL,
   organism TEXT NOT NULL, omics_type TEXT NOT NULL, biopolymer_topic TEXT NOT NULL,
   assay_or_record_type TEXT NOT NULL, publication_doi TEXT NOT NULL,
   evidence_level TEXT NOT NULL, source_url TEXT NOT NULL, notes TEXT NOT NULL,
   created_at TEXT NOT NULL)""")
def save_record(data):
 if not isinstance(data,dict): raise ValueError("Registro inválido.")
 fields=["source_id","accession","organism","omics_type","biopolymer_topic","assay_or_record_type","publication_doi","evidence_level","source_url","notes"]
 vals={k:str(data.get(k,"")).strip() for k in fields}
 if vals["source_id"] not in {s["id"] for s in SOURCES}: raise ValueError("Fonte não catalogada.")
 for k in fields:
  if not vals[k] or len(vals[k])>(2000 if k=="notes" else 500): raise ValueError(f"Campo obrigatório ou extenso demais: {k}")
 if vals["omics_type"] not in {"genome","transcriptome","proteome","multiomics","literature"}: raise ValueError("Tipo ômico inválido.")
 if not vals["source_url"].startswith(("https://","http://")): raise ValueError("URL da fonte inválida.")
 rid=str(uuid.uuid4())
 with connect() as c:
  c.execute("""INSERT INTO omics_records_v718 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
   (rid,*[vals[k] for k in fields],datetime.now(timezone.utc).isoformat()))
 return {"id":rid,**vals,"created":True}
def list_records(limit=50):
 limit=max(1,min(int(limit),200))
 with connect() as c:
  rows=c.execute("SELECT * FROM omics_records_v718 ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
 return [dict(r) for r in rows]
