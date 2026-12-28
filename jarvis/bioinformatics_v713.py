"""JARVIS 7.13 — educational sequence alignment and public database discovery.

Pairwise alignment runs locally with Biopython. Remote searches are limited to
metadata queries against fixed EMBL-EBI/UniProt endpoints. User sequences are
never transmitted to external services by this module.
"""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from urllib.parse import quote
import requests
from .database import connect

MAX_SEQUENCE = 2500
MAX_QUERY = 180
TIMEOUT = 12
USER_AGENT = "JARVIS-Bioinformatics/7.13 (educational metadata search)"

try:
    from Bio.Align import PairwiseAligner
    BIOPYTHON_AVAILABLE = True
except Exception:
    PairwiseAligner = None
    BIOPYTHON_AVAILABLE = False

# Curated, human-readable catalogue. Links point to institutional resources.
RESOURCES = [
 {"id":"ena","name":"European Nucleotide Archive (ENA)","provider":"EMBL-EBI","kind":"nucleotide_database","url":"https://www.ebi.ac.uk/ena/browser/home","api":"https://www.ebi.ac.uk/ena/portal/api/","description":"Arquivos e metadados de sequências nucleotídicas e leituras."},
 {"id":"uniprot","name":"UniProt","provider":"UniProt / EMBL-EBI","kind":"protein_database","url":"https://www.uniprot.org/","api":"https://rest.uniprot.org/","description":"Sequências e anotações de proteínas."},
 {"id":"ensembl","name":"Ensembl","provider":"EMBL-EBI","kind":"genome_database","url":"https://www.ensembl.org/","api":"https://rest.ensembl.org/","description":"Genomas, genes, transcritos, variantes e ortólogos."},
 {"id":"interpro","name":"InterPro","provider":"EMBL-EBI","kind":"protein_families","url":"https://www.ebi.ac.uk/interpro/","api":"https://www.ebi.ac.uk/interpro/api/","description":"Famílias, domínios e assinaturas de proteínas."},
 {"id":"pdbe","name":"PDBe","provider":"EMBL-EBI","kind":"structure_database","url":"https://www.ebi.ac.uk/pdbe/","api":"https://www.ebi.ac.uk/pdbe/","description":"Dados estruturais de macromoléculas."},
 {"id":"europe_pmc","name":"Europe PMC","provider":"EMBL-EBI","kind":"literature_database","url":"https://europepmc.org/","api":"https://www.ebi.ac.uk/europepmc/webservices/rest/","description":"Literatura biomédica e metadados de publicações."},
 {"id":"ebi_search","name":"EMBL-EBI Search","provider":"EMBL-EBI","kind":"cross_resource_search","url":"https://www.ebi.ac.uk/ebisearch/","api":"https://www.ebi.ac.uk/ebisearch/ws/rest/","description":"Pesquisa integrada em diferentes recursos do EMBL-EBI."},
 {"id":"ufpr","name":"Programa de Pós-Graduação em Bioinformática","provider":"Universidade Federal do Paraná","kind":"education","url":"https://www.bioinfo.ufpr.br/disciplinas.html","api":None,"description":"Ementas de bioinformática, bancos de dados, alinhamento, filogenia e mineração de dados."},
 {"id":"usp_eaulas","name":"e-Aulas USP — Biologia Molecular Computacional","provider":"Universidade de São Paulo","kind":"education","url":"https://eaulas.usp.br/portal/video.action?idItem=23555","api":None,"description":"Aula sobre processamento e análise de dados RNA-seq, genômica e Galaxy; observar a licença indicada pela USP."},
 {"id":"usp_bioinfo","name":"e-Aulas USP — Introdução à Bioinformática","provider":"Universidade de São Paulo","kind":"education","url":"https://eaulas.usp.br/portal/home/video?idItem=26083","api":None,"description":"Aula introdutória sobre bioinformática e biologia de sistemas."},
 {"id":"ebi_training","name":"EMBL-EBI Training","provider":"EMBL-EBI","kind":"education","url":"https://www.ebi.ac.uk/training/","api":None,"description":"Cursos e materiais de formação em ferramentas e bancos de dados biológicos."},
]


def _now(): return datetime.now(timezone.utc).isoformat()


def init_v713():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v713_alignments (
          id TEXT PRIMARY KEY, mode TEXT NOT NULL, score REAL NOT NULL,
          identity_percent REAL NOT NULL, aligned_length INTEGER NOT NULL,
          sequence_a_sha256 TEXT NOT NULL, sequence_b_sha256 TEXT NOT NULL,
          result_json TEXT NOT NULL, created_at TEXT NOT NULL)""")


def status():
    return {"available": BIOPYTHON_AVAILABLE,
            "biopython_alignment": "Bio.Align.PairwiseAligner" if BIOPYTHON_AVAILABLE else None,
            "max_sequence_length": MAX_SEQUENCE,
            "remote_search": "metadata_only_fixed_EMBL_EBI_and_UniProt_endpoints",
            "user_sequences_sent_remotely": False}


def list_resources():
    return {"resources": RESOURCES, "count": len(RESOURCES),
            "notice": "Catálogo institucional. Disponibilidade e políticas são definidas por cada provedor."}


def _parse_sequence(raw: str, label: str) -> str:
    if not isinstance(raw, str) or not raw.strip(): raise ValueError(f"Sequência {label} vazia.")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if lines and lines[0].startswith('>'): lines = lines[1:]
    seq = ''.join(lines).replace(' ', '').upper()
    if not seq: raise ValueError(f"Sequência {label} vazia.")
    if len(seq) > MAX_SEQUENCE: raise ValueError(f"Sequência {label} excede {MAX_SEQUENCE} caracteres.")
    allowed = set('ACGTRYSWKMBDHVN')
    protein = set('ABCDEFGHIKLMNPQRSTVWXYZJUO*')
    if not set(seq) <= allowed and not set(seq) <= protein:
        raise ValueError(f"Sequência {label} contém símbolos não reconhecidos para DNA/RNA ou proteína.")
    return seq


def pairwise_align(sequence_a: str, sequence_b: str, mode: str = 'global'):
    if not BIOPYTHON_AVAILABLE: raise RuntimeError('Biopython não está instalado.')
    a, b = _parse_sequence(sequence_a, 'A'), _parse_sequence(sequence_b, 'B')
    mode = (mode or 'global').lower()
    if mode not in {'global','local'}: raise ValueError('Modo deve ser global ou local.')
    aligner = PairwiseAligner()
    aligner.mode = mode
    aligner.match_score = 2.0
    aligner.mismatch_score = -1.0
    aligner.open_gap_score = -2.0
    aligner.extend_gap_score = -0.5
    alignment = aligner.align(a, b)[0]
    # Identity counts only aligned residue pairs, excluding gap columns.
    coords = alignment.indices
    paired = 0; identical = 0
    for ia, ib in zip(coords[0], coords[1]):
        if ia >= 0 and ib >= 0:
            paired += 1
            if a[int(ia)] == b[int(ib)]: identical += 1
    identity = (100.0 * identical / paired) if paired else 0.0
    rendered = str(alignment)
    if len(rendered) > 12000: rendered = rendered[:12000] + '\n… [saída truncada]'
    import hashlib
    result = {"mode":mode,"score":float(alignment.score),"identity_percent":round(identity,4),
              "aligned_length":int(paired),"identical_positions":int(identical),
              "sequence_a_length":len(a),"sequence_b_length":len(b),
              "sequence_a_sha256":hashlib.sha256(a.encode()).hexdigest(),
              "sequence_b_sha256":hashlib.sha256(b.encode()).hexdigest(),
              "alignment":rendered,
              "notice":"Alinhamento computacional descritivo; similaridade não comprova homologia, função, causalidade ou relevância clínica."}
    return result


def save_alignment(result: dict):
    init_v713(); rid=str(uuid.uuid4()); created=_now()
    payload={k:v for k,v in result.items() if k!='alignment'}
    with connect() as db:
        db.execute('INSERT INTO v713_alignments VALUES(?,?,?,?,?,?,?,?,?)',
          (rid,result['mode'],result['score'],result['identity_percent'],result['aligned_length'],
           result['sequence_a_sha256'],result['sequence_b_sha256'],json.dumps(payload,ensure_ascii=False),created))
    return {"id":rid,"created_at":created,**payload,"alignment_stored":False}


def list_alignments(limit=30):
    init_v713(); limit=max(1,min(int(limit),100))
    with connect() as db: rows=db.execute('SELECT * FROM v713_alignments ORDER BY created_at DESC LIMIT ?', (limit,)).fetchall()
    out=[]
    for row in rows:
        item=dict(row); item['result']=json.loads(item.pop('result_json')); out.append(item)
    return out


def _get_json(url, params=None):
    response=requests.get(url,params=params,headers={'Accept':'application/json','User-Agent':USER_AGENT},timeout=TIMEOUT)
    response.raise_for_status()
    if len(response.content)>2_000_000: raise ValueError('Resposta remota excedeu o limite de 2 MB.')
    return response.json()


def search_database(provider: str, query: str, limit: int=10):
    provider=(provider or '').lower().strip(); query=(query or '').strip()
    if len(query)<2 or len(query)>MAX_QUERY: raise ValueError('A busca deve ter entre 2 e 180 caracteres.')
    limit=max(1,min(int(limit),10))
    # Explicit provider allowlist: no user-controlled URL or arbitrary fetch.
    if provider=='uniprot':
        data=_get_json('https://rest.uniprot.org/uniprotkb/search', {'query':query,'format':'json','size':limit})
        results=[]
        for item in data.get('results',[]):
            pd=item.get('proteinDescription',{})
            desc=pd.get('recommendedName',{}).get('fullName',{}).get('value')
            if not desc:
                submissions=pd.get('submissionNames') or []
                desc=(submissions[0].get('fullName',{}).get('value','') if submissions else '')
            results.append({'accession':item.get('primaryAccession'),'name':desc,'organism':item.get('organism',{}).get('scientificName'), 'length':item.get('sequence',{}).get('length'), 'url':'https://www.uniprot.org/uniprotkb/'+str(item.get('primaryAccession',''))})
        return {'provider':'UniProt','query':query,'results':results,'count':len(results),'metadata_only':True}
    if provider=='ena':
        data=_get_json('https://www.ebi.ac.uk/ena/portal/api/search', {'result':'sequence','query':query,'fields':'accession,description,scientific_name,length','format':'json','limit':limit})
        results=[]
        for item in (data if isinstance(data,list) else []):
            accession=item.get('accession')
            results.append({'accession':accession,'description':item.get('description'),'organism':item.get('scientific_name'),'length':item.get('length'),'url':'https://www.ebi.ac.uk/ena/browser/view/'+str(accession or '')})
        return {'provider':'ENA','query':query,'results':results,'count':len(results),'metadata_only':True}
    raise ValueError('Fonte permitida: uniprot ou ena.')
