"""Importação simples de RIS e BibTeX; não interpreta formatos arbitrários."""
import re

def parse_ris(text):
    records=[]; current={"authors":[]}
    for line in text.splitlines():
        if len(line)>=6 and line[2:6]=="  - ":
            tag,value=line[:2],line[6:].strip()
            if tag=="TY" and current.get("title"):
                records.append(current); current={"authors":[]}
            mapping={"TI":"title","T1":"title","DO":"doi","PY":"year","Y1":"year","JO":"venue","JF":"venue","UR":"url","AB":"abstract"}
            if tag=="AU": current["authors"].append({"family":value,"given":""})
            elif tag in mapping:
                key=mapping[tag]
                if key=="year":
                    m=re.search(r"(\d{4})",value); current[key]=int(m.group(1)) if m else None
                else: current[key]=value
            elif tag=="ER":
                if current.get("title"): records.append(current)
                current={"authors":[]}
    if current.get("title"): records.append(current)
    return records

def parse_bibtex(text):
    records=[]
    for match in re.finditer(r"@\w+\s*\{",text,re.I):
        pos=match.end(); depth=1; quote=False; escaped=False; end=pos
        while end < len(text) and depth:
            ch=text[end]
            if ch=='"' and not escaped: quote=not quote
            if not quote:
                if ch=='{' and not escaped: depth+=1
                elif ch=='}' and not escaped: depth-=1
            escaped=(ch=='\\' and not escaped); end+=1
        body=text[pos:end-1]
        fields={}
        i=body.find(',')
        if i<0: continue
        body=body[i+1:]
        j=0
        while j<len(body):
            m=re.search(r"([A-Za-z]+)\s*=\s*",body[j:])
            if not m: break
            key=m.group(1).lower(); k=j+m.end()
            if k>=len(body): break
            if body[k]=='{':
                d=1; q=k+1
                while q<len(body) and d:
                    if body[q]=='{' and (q==0 or body[q-1]!='\\'): d+=1
                    elif body[q]=='}' and (q==0 or body[q-1]!='\\'): d-=1
                    q+=1
                value=body[k+1:q-1]; j=q
            elif body[k]=='"':
                q=body.find('"',k+1); q=len(body) if q<0 else q
                value=body[k+1:q]; j=q+1
            else:
                mval=re.match(r"[^,]+",body[k:]); value=mval.group(0).strip() if mval else ''; j=k+(len(mval.group(0)) if mval else 0)
            fields[key]=re.sub(r"\s+"," ",value).strip().replace('\\&','&')
            while j<len(body) and body[j] in ' ,\n\r\t': j+=1
        if not fields.get('title'): continue
        authors=[]
        for a in fields.get('author','').split(' and '):
            bits=a.strip().split()
            if bits: authors.append({"given":" ".join(bits[:-1]),"family":bits[-1]})
        year=re.search(r"\d{4}",fields.get('year',''))
        records.append({"title":fields['title'],"authors":authors,"year":int(year.group()) if year else None,
          "venue":fields.get('journal',''),"doi":fields.get('doi'),"url":fields.get('url'),"abstract":fields.get('abstract','')})
    return records


def zotero_status():
    import os
    configured=bool(os.getenv('JARVIS_ZOTERO_LIBRARY_ID') and os.getenv('JARVIS_ZOTERO_API_KEY'))
    return {"provider":"zotero","configured":configured,"mode":"read_only_import",
      "library_type":os.getenv('JARVIS_ZOTERO_LIBRARY_TYPE','users'),
      "note":"Configure JARVIS_ZOTERO_LIBRARY_ID, JARVIS_ZOTERO_API_KEY e opcionalmente JARVIS_ZOTERO_LIBRARY_TYPE. A chave fica somente no ambiente local."}

def sync_zotero(project_id=None, limit=100):
    import os, requests
    if not zotero_status()['configured']: raise RuntimeError('Zotero não configurado no ambiente.')
    library_id=os.environ['JARVIS_ZOTERO_LIBRARY_ID']; key=os.environ['JARVIS_ZOTERO_API_KEY']
    kind=os.getenv('JARVIS_ZOTERO_LIBRARY_TYPE','users')
    if kind not in {'users','groups'}: raise ValueError('JARVIS_ZOTERO_LIBRARY_TYPE deve ser users ou groups.')
    limit=max(1,min(int(limit),100))
    url=f'https://api.zotero.org/{kind}/{library_id}/items'
    response=requests.get(url,headers={'Zotero-API-Key':key,'Zotero-API-Version':'3'},params={'limit':limit,'format':'json'},timeout=20)
    response.raise_for_status(); payload=response.json(); saved=[]
    from .catalog import save_record
    for item in payload:
        data=item.get('data',{})
        title=data.get('title','').strip()
        if not title or data.get('itemType') in {'attachment','note'}: continue
        creators=data.get('creators',[])
        authors=[{'given':c.get('firstName',''),'family':c.get('lastName',''),'name':c.get('name','')} for c in creators if c.get('creatorType') in {'author','editor'}]
        year=None
        m=re.search(r'\b(1[4-9]\d{2}|20\d{2}|21\d{2})\b',data.get('date',''))
        if m: year=int(m.group())
        saved.append(save_record({'title':title,'doi':data.get('DOI'),'authors':authors,'year':year,
          'venue':data.get('publicationTitle',''),'abstract':data.get('abstractNote',''),
          'url':data.get('url') or data.get('DOI'),'source':'zotero','source_id':item.get('key'),'raw':data},project_id))
    return {'provider':'zotero','received':len(payload),'imported':len(saved),'records':saved,'mode':'read_only_import'}
