"""Additional public literature sources for JARVIS 4.6."""
from __future__ import annotations
import os, requests
from .catalog import _clean_text, normalize_doi

PUBMED_ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
EUROPEPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

def _authors(article):
    out=[]
    for node in article.findall(".//Author"):
        collective=node.findtext("CollectiveName")
        if collective:
            out.append({"given":"","family":_clean_text(collective)})
            continue
        given=node.findtext("ForeName") or ""
        family=node.findtext("LastName") or ""
        if given or family: out.append({"given":given,"family":family,"orcid":None})
    return out

def search_pubmed(query: str, rows: int=10, timeout: float=15) -> list[dict]:
    from xml.etree import ElementTree as ET
    q=_clean_text(query)
    if len(q)<3: raise ValueError("A busca deve conter ao menos 3 caracteres.")
    r=requests.get(PUBMED_ESEARCH,params={"db":"pubmed","term":q,"retmax":max(1,min(rows,25)),"retmode":"json"},timeout=timeout,
                   headers={"User-Agent":os.getenv("JARVIS_RESEARCH_USER_AGENT","JARVIS/4.6 research client")})
    r.raise_for_status()
    ids=r.json().get("esearchresult",{}).get("idlist",[])
    if not ids: return []
    f=requests.get(PUBMED_EFETCH,params={"db":"pubmed","id":",".join(ids),"retmode":"xml"},timeout=timeout)
    f.raise_for_status(); root=ET.fromstring(f.text); out=[]
    for art in root.findall(".//PubmedArticle"):
        node=art.find(".//Article")
        if node is None: continue
        title=_clean_text("".join(node.find("ArticleTitle").itertext())) if node.find("ArticleTitle") is not None else ""
        abstract=" ".join(_clean_text("".join(x.itertext())) for x in node.findall(".//AbstractText"))
        doi=next((normalize_doi(x.text) for x in art.findall(".//ArticleId") if x.attrib.get("IdType")=="doi"),None)
        pmid=art.findtext(".//PMID")
        year_text=art.findtext(".//JournalIssue/PubDate/Year") or ""
        try: year=int(year_text)
        except ValueError: year=None
        out.append({"title":title,"doi":doi,"authors":_authors(node),"year":year,
          "venue":node.findtext(".//Journal/Title") or "","abstract":abstract,
          "url":f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
          "source":"pubmed","source_id":pmid,"raw":{"pmid":pmid}})
    return out

def search_europe_pmc(query: str, rows: int=10, timeout: float=15) -> list[dict]:
    r=requests.get(EUROPEPMC,params={"query":query,"format":"json","pageSize":max(1,min(rows,25))},timeout=timeout)
    r.raise_for_status(); out=[]
    for x in r.json().get("resultList",{}).get("result",[]):
        out.append({"title":_clean_text(x.get("title")),"doi":normalize_doi(x.get("doi")),
          "authors":[{"given":"","family":_clean_text(x.get("authorString")),"orcid":None}] if x.get("authorString") else [],
          "year":int(x["pubYear"]) if str(x.get("pubYear","")).isdigit() else None,
          "venue":_clean_text(x.get("journalTitle")),"abstract":_clean_text(x.get("abstractText")),
          "url":("https://europepmc.org/article/MED/"+str(x["pmid"])) if x.get("pmid") else x.get("url",""),
          "source":"europe_pmc","source_id":x.get("id"),"raw":{"id":x.get("id"),"source":x.get("source")}})
    return out

def search_additional(query: str, provider: str="both", rows: int=10) -> dict:
    choices={"pubmed":search_pubmed,"europe_pmc":search_europe_pmc}
    selected=list(choices) if provider=="both" else [provider]
    if any(x not in choices for x in selected): raise ValueError("Provedor deve ser pubmed, europe_pmc ou both.")
    records=[]; errors=[]
    from .catalog import save_record
    seen=set()
    for name in selected:
        try:
            for item in choices[name](query,rows):
                key=item.get("doi") or (item.get("title","").casefold(),item.get("year"))
                if key in seen: continue
                seen.add(key)
                if item.get("title"): records.append(save_record(item))
        except (requests.RequestException, ValueError, KeyError) as exc:
            errors.append({"provider":name,"error":type(exc).__name__})
    return {"query":query,"providers":selected,"count":len(records),"records":records,"errors":errors,
      "scielo":{"status":"manual_source_only","search_url":"https://search.scielo.org/","note":"SciELO está listado como fonte consultável; não há integração automatizada de API validada nesta versão."}}
