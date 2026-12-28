"""JARVIS 7.21: descriptive molecular/materials and bioprocess research studio.
Digital-only catalog and transparent synthetic teaching model; not a production controller.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse
from .database import connect

POLYMERS = {
 "chitin": {"name":"Quitina","family":"polissacarídeo estrutural","building_block":"N-acetil-D-glicosamina","notes":"Polímero natural encontrado em estruturas de artrópodes e paredes celulares de fungos.","research_topics":["estrutura e cristalinidade","biocompatibilidade descrita","compósitos e filmes","fontes e sustentabilidade"]},
 "chitosan": {"name":"Quitosana","family":"derivado da quitina","building_block":"unidades de glucosamina e N-acetil-D-glicosamina","notes":"Material obtido por desacetilação da quitina; propriedades dependem de características como massa molar e grau de desacetilação.","research_topics":["solubilidade e caracterização","hidrogéis e filmes","sistemas de liberação descritos na literatura","biocompatibilidade e limitações"]},
 "cellulose": {"name":"Celulose","family":"polissacarídeo estrutural","building_block":"glicose","notes":"Biopolímero estrutural com aplicações em materiais e biomateriais.","research_topics":["celulose bacteriana","compósitos","propriedades mecânicas","biodegradação"]},
 "alginate": {"name":"Alginato","family":"polissacarídeo","building_block":"ácidos manurônico e gulurônico","notes":"Polissacarídeo estudado em hidrogéis e matrizes biomédicas.","research_topics":["hidrogéis descritos","propriedades reológicas publicadas","biomateriais","liberação controlada descrita"]},
 "pha": {"name":"PHA","family":"poliésteres microbianos","building_block":"monômeros hidroxialcanoatos","notes":"Família de poliésteres de origem microbiana estudada como bioplástico e biomaterial.","research_topics":["propriedades de materiais","biodegradação","revisões de bioprocessos","aplicações biomédicas documentadas"]}
}
AREAS={"molecular_structure","biopolymer","bioprocess_concepts","pharmaceutical_literature","biomaterials"}

def init_v721():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS bioprocess_records_v721(id TEXT PRIMARY KEY,record_type TEXT NOT NULL,title TEXT NOT NULL,identifier TEXT NOT NULL,source_url TEXT NOT NULL,summary TEXT NOT NULL,limitations TEXT NOT NULL,created_at TEXT NOT NULL)""")

def status():
 return {"module":"JARVIS 7.21 Molecular & Bioprocess Research Studio","available":True,"catalogs":["quitina","quitosana","celulose","alginato","PHA"],"molecular_structure_registry":True,"literature_property_comparison":True,"synthetic_teaching_model":True,"physical_process_control":False,"drug_or_hormone_synthesis_instructions":False,"scope":"digital descriptive research, public references and synthetic educational data"}

def polymer_catalog(): return {k:dict(v) for k,v in POLYMERS.items()}

def add_record(d):
 typ=str(d.get("record_type","" )).strip(); title=str(d.get("title","")).strip(); url=str(d.get("source_url","")).strip(); ident=str(d.get("identifier","")).strip(); summary=str(d.get("summary","")).strip(); limits=str(d.get("limitations","")).strip()
 if typ not in AREAS: raise ValueError("Tipo de registro inválido.")
 if not 3<=len(title)<=250 or not 5<=len(summary)<=3000: raise ValueError("Título ou síntese inválidos.")
 if url and (urlparse(url).scheme!="https" or not urlparse(url).netloc): raise ValueError("A URL deve ser HTTPS pública.")
 if len(ident)>200 or len(limits)>2000: raise ValueError("Campo extenso demais.")
 rid=str(uuid.uuid4()); now=datetime.now(timezone.utc).isoformat()
 with connect() as c: c.execute("INSERT INTO bioprocess_records_v721 VALUES (?,?,?,?,?,?,?,?)",(rid,typ,title,ident,url,summary,limits,now))
 return {"id":rid,"record_type":typ,"title":title,"identifier":ident,"source_url":url,"summary":summary,"limitations":limits,"created_at":now}

def list_records(limit=100):
 limit=max(1,min(int(limit),300))
 with connect() as c: rows=c.execute("SELECT * FROM bioprocess_records_v721 ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
 return [dict(r) for r in rows]

def teaching_model(d):
 """Simple illustrative arithmetic on user-supplied synthetic values, not process prediction."""
 vals=d.get("values") or []
 if not isinstance(vals,list) or not 1<=len(vals)<=100: raise ValueError("Forneça de 1 a 100 valores sintéticos.")
 nums=[]
 for x in vals:
  if isinstance(x,bool) or not isinstance(x,(int,float)) or abs(float(x))>1e9: raise ValueError("Valores numéricos finitos são necessários.")
  nums.append(float(x))
 mean=sum(nums)/len(nums)
 return {"model":"descriptive_synthetic_series_v1","n":len(nums),"mean":mean,"minimum":min(nums),"maximum":max(nums),"range":max(nums)-min(nums),"input_classification":"user-supplied synthetic teaching data","interpretation":"Estatística descritiva apenas. Não estima rendimento, produtividade, parâmetros operacionais, segurança ou condições de síntese de substâncias.","not_for_process_control":True}
