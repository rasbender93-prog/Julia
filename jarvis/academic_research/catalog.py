"""Catálogo bibliográfico com proveniência, cache e deduplicação.

Usa APIs públicas Crossref e OpenAlex por HTTP. Não faz scraping, não inventa
referências e conserva a origem e a data de recuperação de cada registro.
"""
from __future__ import annotations
import hashlib
import json
from html import unescape

import os
import re
import sqlite3
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote
import requests
from ..database import connect

CROSSREF = "https://api.crossref.org/works"
OPENALEX = "https://api.openalex.org/works"
USER_AGENT = os.getenv("JARVIS_RESEARCH_USER_AGENT", "JARVIS/4.4 (academic metadata client)")
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_tables() -> None:
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS research_records(
            id TEXT PRIMARY KEY, dedupe_key TEXT NOT NULL UNIQUE, doi TEXT,
            title TEXT NOT NULL, authors TEXT NOT NULL, year INTEGER,
            venue TEXT, abstract TEXT, url TEXT, source TEXT NOT NULL,
            source_id TEXT, retrieved_at TEXT NOT NULL, raw_metadata TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_research_records_doi ON research_records(doi)")
        db.execute("""CREATE TABLE IF NOT EXISTS research_project_records(
            project_id TEXT NOT NULL, record_id TEXT NOT NULL, added_at TEXT NOT NULL,
            PRIMARY KEY(project_id,record_id))""")
        db.execute("""CREATE TABLE IF NOT EXISTS research_searches(
            id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT NOT NULL, provider TEXT NOT NULL,
            result_count INTEGER NOT NULL, retrieved_at TEXT NOT NULL, status TEXT NOT NULL,
            error TEXT NOT NULL DEFAULT '')""")


def normalize_doi(value: str | None) -> str | None:
    if not value:
        return None
    text = value.strip()
    text = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", text, flags=re.I)
    match = DOI_RE.search(text)
    return match.group(0).rstrip(".,;:)").lower() if match else None


def _clean_text(value: Any) -> str:
    if isinstance(value, list):
        value = " ".join(str(x) for x in value if x)
    text = unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()


def _openalex_abstract(inverted: dict | None) -> str:
    if not isinstance(inverted, dict):
        return ""
    words = {}
    for token, positions in inverted.items():
        if isinstance(positions, list):
            for position in positions:
                if isinstance(position, int) and 0 <= position < 100000:
                    words[position] = token
    return " ".join(words[i] for i in sorted(words))


def _crossref(item: dict) -> dict:
    authors = [
        {"given": a.get("given", ""), "family": a.get("family", ""), "orcid": a.get("ORCID")}
        for a in item.get("author", []) if isinstance(a, dict)
    ]
    date_parts = (item.get("published", {}) or item.get("published-print", {}) or {}).get("date-parts", [[]])
    year = date_parts[0][0] if date_parts and date_parts[0] else None
    return {"doi": normalize_doi(item.get("DOI")), "title": _clean_text(item.get("title")),
            "authors": authors, "year": year, "venue": _clean_text(item.get("container-title")),
            "abstract": _clean_text(item.get("abstract")), "url": item.get("URL"),
            "source": "crossref", "source_id": item.get("DOI"), "raw": item}


def _openalex(item: dict) -> dict:
    authors = []
    for a in item.get("authorships", []):
        author = (a.get("author") or {})
        authors.append({"given": "", "family": author.get("display_name", ""), "orcid": author.get("orcid")})
    doi = normalize_doi(item.get("doi"))
    year = item.get("publication_year")
    venue = ((item.get("primary_location") or {}).get("source") or {}).get("display_name", "")
    return {"doi": doi, "title": _clean_text(item.get("title")), "authors": authors,
            "year": year, "venue": venue, "abstract": _openalex_abstract(item.get("abstract_inverted_index")), "url": item.get("id"),
            "source": "openalex", "source_id": item.get("id"), "raw": item}


def _dedupe_key(record: dict) -> str:
    if record.get("doi"):
        return "doi:" + record["doi"]
    basis = "|".join([_clean_text(record.get("title")).casefold(), str(record.get("year") or ""),
                      _clean_text(record.get("authors")).casefold()])
    return "meta:" + hashlib.sha256(basis.encode("utf-8")).hexdigest()


def save_record(record: dict, project_id: str | None = None) -> dict:
    ensure_tables()
    title = _clean_text(record.get("title"))
    if not title:
        raise ValueError("Registro sem título; não pode ser catalogado.")
    doi = normalize_doi(record.get("doi"))
    record_id = hashlib.sha256((doi or _dedupe_key({**record, "title": title})).encode()).hexdigest()[:32]
    dedupe = "doi:" + doi if doi else _dedupe_key({**record, "title": title})
    now = _now()
    authors = record.get("authors") or []
    with connect() as db:
        db.execute("""INSERT INTO research_records
            (id,dedupe_key,doi,title,authors,year,venue,abstract,url,source,source_id,retrieved_at,raw_metadata,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(dedupe_key) DO UPDATE SET
            doi=COALESCE(excluded.doi,research_records.doi),
            abstract=CASE WHEN excluded.abstract!='' THEN excluded.abstract ELSE research_records.abstract END,
            url=COALESCE(excluded.url,research_records.url), retrieved_at=excluded.retrieved_at,
            raw_metadata=excluded.raw_metadata""",
            (record_id,dedupe,doi,title,json.dumps(authors,ensure_ascii=False),record.get("year"),
             _clean_text(record.get("venue")),_clean_text(record.get("abstract")),record.get("url"),
             record.get("source","manual"),record.get("source_id"),now,
             json.dumps(record.get("raw",{}),ensure_ascii=False,default=str),now))
        row = db.execute("SELECT * FROM research_records WHERE dedupe_key=?", (dedupe,)).fetchone()
        if project_id:
            exists = db.execute("SELECT 1 FROM academic_projects WHERE id=?", (project_id,)).fetchone()
            if not exists:
                raise KeyError("Projeto acadêmico não encontrado.")
            db.execute("INSERT OR IGNORE INTO research_project_records VALUES(?,?,?)", (project_id,row["id"],now))
    return _row_dict(row)


def _row_dict(row: sqlite3.Row) -> dict:
    return {"id":row["id"],"doi":row["doi"],"title":row["title"],"authors":json.loads(row["authors"]),
            "year":row["year"],"venue":row["venue"],"abstract":row["abstract"],"url":row["url"],
            "provenance":{"provider":row["source"],"provider_id":row["source_id"],"retrieved_at":row["retrieved_at"]}}


def get_record(record_id: str) -> dict | None:
    ensure_tables()
    with connect() as db:
        row=db.execute("SELECT * FROM research_records WHERE id=?",(record_id,)).fetchone()
    return _row_dict(row) if row else None


def list_records(project_id: str | None = None, limit: int = 100) -> list[dict]:
    ensure_tables()
    with connect() as db:
        if project_id:
            rows=db.execute("""SELECT r.* FROM research_records r JOIN research_project_records p ON p.record_id=r.id
                WHERE p.project_id=? ORDER BY r.year DESC,r.title LIMIT ?""",(project_id,limit)).fetchall()
        else:
            rows=db.execute("SELECT * FROM research_records ORDER BY year DESC,title LIMIT ?",(limit,)).fetchall()
    return [_row_dict(r) for r in rows]


def search_literature(query: str, provider: str = "both", rows: int = 10,
                      project_id: str | None = None, timeout: float = 12.0) -> dict:
    query = _clean_text(query)
    if len(query) < 3: raise ValueError("A busca deve conter ao menos 3 caracteres.")
    if provider not in {"both","crossref","openalex"}: raise ValueError("Provedor inválido.")
    rows = max(1,min(int(rows),25)); ensure_tables()
    providers = ["crossref","openalex"] if provider == "both" else [provider]
    results=[]; errors=[]
    headers={"User-Agent":USER_AGENT,"Accept":"application/json"}
    for name in providers:
        try:
            if name == "crossref":
                response=requests.get(CROSSREF,params={"query.bibliographic":query,"rows":rows},headers=headers,timeout=timeout)
                response.raise_for_status(); payload=response.json(); items=[_crossref(x) for x in payload.get("message",{}).get("items",[])]
            else:
                response=requests.get(OPENALEX,params={"search":query,"per-page":rows},headers=headers,timeout=timeout)
                response.raise_for_status(); payload=response.json(); items=[_openalex(x) for x in payload.get("results",[])]
            results.extend(items)
            with connect() as db: db.execute("INSERT INTO research_searches(query,provider,result_count,retrieved_at,status) VALUES(?,?,?,?,?)",(query,name,len(items),_now(),"success"))
        except (requests.RequestException,ValueError,KeyError) as exc:
            errors.append({"provider":name,"error":type(exc).__name__})
            with connect() as db: db.execute("INSERT INTO research_searches(query,provider,result_count,retrieved_at,status,error) VALUES(?,?,?,?,?,?)",(query,name,0,_now(),"error",type(exc).__name__))
    saved=[]; seen=set()
    for item in results:
        key=_dedupe_key(item)
        if key in seen or not item.get("title"): continue
        seen.add(key)
        try: saved.append(save_record(item,project_id))
        except (ValueError,KeyError): continue
    return {"query":query,"providers":providers,"count":len(saved),"records":saved,
            "errors":errors,"provenance_note":"Metadados recuperados de APIs públicas; confira DOI, autoria, versão e texto integral antes de citar."}


def export_records(format: str = "ris", project_id: str | None = None) -> str:
    records = list_records(project_id, limit=250)
    fmt = format.lower()
    if fmt == "ris":
        blocks=[]
        for r in records:
            lines=["TY  - JOUR", "TI  - " + r["title"]]
            for a in r["authors"]:
                name=" ".join(x for x in [a.get("family"),a.get("given")] if x).strip() or a.get("name","")
                if name: lines.append("AU  - " + name)
            if r["year"]: lines.append("PY  - " + str(r["year"]))
            if r["venue"]: lines.append("JO  - " + r["venue"])
            if r["doi"]: lines.append("DO  - " + r["doi"])
            if r["url"]: lines.append("UR  - " + r["url"])
            if r["abstract"]: lines.append("AB  - " + r["abstract"])
            lines.append("ER  - "); blocks.append("\n".join(lines))
        return "\n\n".join(blocks)
    if fmt == "bibtex":
        entries=[]
        for r in records:
            key = re.sub(r"[^A-Za-z0-9]+", "", (r["authors"][0].get("family", "ref") if r["authors"] else "ref")) + str(r["year"] or "nd") + r["id"][:6]
            fields={"title":r["title"],"author":" and ".join(" ".join(x for x in [a.get("family"),a.get("given")] if x) for a in r["authors"]),
                    "year":r["year"],"journal":r["venue"],"doi":r["doi"],"url":r["url"],"abstract":r["abstract"]}
            pairs=[]
            for name,value in fields.items():
                if value is None or value == "": continue
                escaped=str(value).replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
                pairs.append(f"  {name} = {{{escaped}}}")
            entries.append("@article{"+key+",\n"+",\n".join(pairs)+"\n}")
        return "\n\n".join(entries)
    raise ValueError("Formato deve ser ris ou bibtex.")
