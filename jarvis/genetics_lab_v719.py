"""JARVIS 7.19: virtual genetics research planning and governance.

Digital-only planning workspace. No wet-lab protocols, organism handling,
genetic engineering, gene-editing design, procurement, or operational lab setup.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from .database import connect

AREAS={"genomics","transcriptomics","proteomics","comparative_genomics","biopolymer_genomics","bioinformatics","literature_review"}
DATA_SCOPES={"public_or_synthetic","public_only","synthetic_only"}
OVERSIGHT={"not_reviewed","pending_institutional_review","approved_by_institution","not_applicable_digital_only"}
FRAMEWORK={
 "title":"Laboratório Virtual de Pesquisa em Genética",
 "mode":"digital_only",
 "purpose":"Planejar projetos de genética e bioinformática com dados públicos ou sintéticos, documentação, rastreabilidade e revisão institucional.",
 "workstreams":[
  {"id":"research_design","name":"Desenho científico","items":["pergunta de pesquisa","hipótese testável","objetivos e critérios de sucesso","limitações e possíveis vieses"]},
  {"id":"data_stewardship","name":"Governança de dados","items":["origem e accession","licença e condições de uso","metadados e versão","privacidade e dados humanos","reprodutibilidade e proveniência"]},
  {"id":"computational_analysis","name":"Análise computacional","items":["inspeção de qualidade de metadados","análise exploratória descritiva","comparação de anotações públicas","visualização e relatório reproduzível"]},
  {"id":"ethics_oversight","name":"Ética e supervisão","items":["avaliação ética quando aplicável","revisão institucional de biossegurança quando aplicável","responsável científico qualificado","aprovação antes de qualquer atividade física"]},
  {"id":"quality_management","name":"Qualidade e documentação","items":["controle de versões","registro de decisões","revisão por pares","gestão de incidentes de dados","auditoria de resultados"]}
 ],
 "physical_lab_boundary":"Este módulo não especifica instalação física, equipamentos, aquisição de materiais, contenção, manipulação de amostras ou procedimentos experimentais. Qualquer laboratório físico exige instituição responsável, profissionais qualificados, avaliação de risco e aprovações aplicáveis.",
 "prohibited_scope":["protocolos wet-lab","cultivo ou manipulação de organismos","extração/amplificação de ácidos nucleicos","edição genética ou desenho de construções","otimização de expressão biológica","síntese/funcionalização de nanomateriais","instruções de instalação física ou aquisição de equipamentos"]
}
TRAINING=[
 {"level":"fundamentals","name":"Fundamentos de genética","topics":["DNA, genes, cromossomos e genomas","herança e variação genética","dogma central como modelo conceitual","limites da inferência a partir de sequências"]},
 {"level":"data","name":"Dados genômicos públicos","topics":["accessions e metadados","FASTA e GenBank em contexto documental","anotações e evidências","qualidade, proveniência e licenças"]},
 {"level":"omics","name":"Integração multiômica","topics":["diferenças entre genômica, transcriptômica e proteômica","comparação de estudos publicados","viés de amostragem e confundimento","reprodutibilidade e interpretação cautelosa"]},
 {"level":"governance","name":"Ética, biossegurança e governança","topics":["avaliação de risco institucional","supervisão por responsáveis qualificados","privacidade e dados humanos","gestão documental e comunicação responsável"]}
]
def status():
 return {"module":"JARVIS 7.19 Genetics Research Lab Studio","available":True,
 "mode":"virtual_and_computational_only","physical_lab_design":False,
 "wet_lab_protocols":False,"organism_handling":False,"gene_editing_design":False,
 "procurement_guidance":False,"data_scope":sorted(DATA_SCOPES),
 "message":"Espaço educacional de planejamento e análise documental; não é autorização para executar atividades laboratoriais."}
def framework(): return FRAMEWORK
def training(): return {"curriculum":TRAINING,"recommended_sequence":[x["level"] for x in TRAINING]}
def init_v719():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS genetics_lab_projects_v719(
   id TEXT PRIMARY KEY,title TEXT NOT NULL,objective TEXT NOT NULL,
   research_area TEXT NOT NULL,data_scope TEXT NOT NULL,
   oversight_status TEXT NOT NULL,notes TEXT NOT NULL,created_at TEXT NOT NULL)""")
def save_project(data):
 if not isinstance(data,dict): raise ValueError("Projeto inválido.")
 title=str(data.get("title","")).strip()
 objective=str(data.get("objective","")).strip()
 area=str(data.get("research_area","")).strip()
 scope=str(data.get("data_scope","public_or_synthetic")).strip()
 oversight=str(data.get("oversight_status","not_reviewed")).strip()
 notes=str(data.get("notes","")).strip()
 if len(title)<3 or len(title)>180: raise ValueError("Título inválido.")
 if len(objective)<10 or len(objective)>2000: raise ValueError("Objetivo inválido.")
 if area not in AREAS: raise ValueError("Área de pesquisa não permitida neste módulo.")
 if scope not in DATA_SCOPES: raise ValueError("Escopo de dados não permitido.")
 if oversight not in OVERSIGHT: raise ValueError("Estado de supervisão inválido.")
 if len(notes)>3000: raise ValueError("Notas muito extensas.")
 rid=str(uuid.uuid4()); created=datetime.now(timezone.utc).isoformat()
 with connect() as c:
  c.execute("INSERT INTO genetics_lab_projects_v719 VALUES (?,?,?,?,?,?,?,?)",
    (rid,title,objective,area,scope,oversight,notes,created))
 return {"id":rid,"title":title,"objective":objective,"research_area":area,
         "data_scope":scope,"oversight_status":oversight,"notes":notes,"created_at":created}
def list_projects(limit=50):
 limit=max(1,min(int(limit),200))
 with connect() as c:
  rows=c.execute("SELECT * FROM genetics_lab_projects_v719 ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
 return [dict(r) for r in rows]
