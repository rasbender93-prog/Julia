"""JARVIS 7.41: Julia multimodal UI, allowlisted Windows desktop and Android handoff."""
from __future__ import annotations
import base64, json, os, re, uuid, mimetypes, platform
from pathlib import Path
from datetime import datetime, timezone
from .config import ROOT, env
from .database import connect, audit

MAX_UPLOAD=8*1024*1024
ALLOWED_MIME={'image/png','image/jpeg','image/webp','application/pdf','text/plain','text/csv','application/zip','application/vnd.openxmlformats-officedocument.wordprocessingml.document','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','application/vnd.openxmlformats-officedocument.presentationml.presentation'}
APP_ID=re.compile(r'^[a-zA-Z0-9_.-]{1,100}$')
def now(): return datetime.now(timezone.utc).isoformat()
def init_v741():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS julia_desktop_tickets_v741(id TEXT PRIMARY KEY,app_key TEXT NOT NULL,action TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,confirmed_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_mobile_notifications_v741(id TEXT PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,device_id TEXT NOT NULL DEFAULT '',status TEXT NOT NULL,created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_mobile_files_v741(id TEXT PRIMARY KEY,name TEXT NOT NULL,mime TEXT NOT NULL,size INTEGER NOT NULL,path TEXT NOT NULL,created_at TEXT NOT NULL)''')
def _allowed_apps():
    out={}
    for item in env('JARVIS_ALLOWED_APPS','').split(';'):
        if '=' in item:
            k,v=item.split('=',1); k=k.strip().lower(); v=os.path.expandvars(v.strip().strip('"'))
            if k and v: out[k]=v
    return out
def desktop_status():
    apps=_allowed_apps(); processes=[]
    windows=[]
    if platform.system()=='Windows':
        try:
            import psutil
            names={Path(v).name.lower() for v in apps.values()}
            for p in psutil.process_iter(['pid','name']):
                try:
                    if (p.info.get('name') or '').lower() in names: processes.append({'pid':p.info['pid'],'name':p.info['name']})
                except (psutil.NoSuchProcess,psutil.AccessDenied): pass
            allowed_pids={x['pid'] for x in processes}
            if allowed_pids:
                import ctypes
                from ctypes import wintypes
                user32=ctypes.windll.user32
                callback_type=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
                def visit(hwnd,lparam):
                    if not user32.IsWindowVisible(hwnd): return True
                    pid=wintypes.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
                    if pid.value in allowed_pids:
                        n=user32.GetWindowTextLengthW(hwnd)
                        if n:
                            buf=ctypes.create_unicode_buffer(min(n+1,512)); user32.GetWindowTextW(hwnd,buf,len(buf))
                            if buf.value: windows.append({'pid':pid.value,'title':buf.value})
                    return True
                user32.EnumWindows(callback_type(visit),0)
        except ImportError: pass
    return {'platform':platform.system(),'authorized_apps':[{'key':k,'executable':v} for k,v in sorted(apps.items())], 'matching_processes':processes,'authorized_windows':windows,'window_enumeration':'visible top-level windows for allowlisted process names only' if windows else 'unavailable or no matching visible windows','arbitrary_input_control':False}
def prepare_launch(app_key):
    key=str(app_key).strip().lower()
    if key not in _allowed_apps(): raise PermissionError('Aplicativo não consta em JARVIS_ALLOWED_APPS.')
    ticket=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_desktop_tickets_v741 VALUES(?,?,?,?,?,NULL)',(ticket,key,'launch','pending',now()))
    return {'ticket_id':ticket,'app_key':key,'status':'pending_confirmation','action':'launch','will_execute':False}
def confirm_launch(ticket_id,confirmed=False):
    if not confirmed: return {'confirmation_required':True,'executed':False}
    with connect() as c:
        row=c.execute('SELECT * FROM julia_desktop_tickets_v741 WHERE id=?',(ticket_id,)).fetchone()
        if not row: raise KeyError('Solicitação não encontrada.')
        if row['status']!='pending': raise ValueError('Solicitação já processada.')
        key=row['app_key']; apps=_allowed_apps()
        if key not in apps: raise PermissionError('Aplicativo deixou de estar autorizado.')
        path=Path(os.path.expandvars(apps[key]))
        if not path.is_file(): raise FileNotFoundError('Executável autorizado não encontrado.')
        if platform.system()!='Windows': raise RuntimeError('A execução só está disponível no Windows.')
        import subprocess
        subprocess.Popen([str(path)],shell=False)
        c.execute("UPDATE julia_desktop_tickets_v741 SET status='executed',confirmed_at=? WHERE id=?",(now(),ticket_id))
    audit('julia_desktop_launch_confirmed',key)
    return {'executed':True,'app_key':key,'shell':False}
def android_intent_catalog():
    return {'intents':[{'id':'open_url','label':'Abrir endereço web','scheme':'https','client_action':'openURL'},{'id':'share_text','label':'Compartilhar texto','client_action':'share'},{'id':'open_file','label':'Abrir arquivo compartilhado','client_action':'openFile'}], 'arbitrary_package_launch':False,'note':'O servidor apenas descreve a intenção; o cliente Android solicita a ação ao sistema e respeita suas permissões.'}
def queue_notification(title,body,device_id=''):
    title=str(title).strip()[:120]; body=str(body).strip()[:1000]; device_id=str(device_id).strip()[:120]
    if not title or not body: raise ValueError('Título e mensagem são obrigatórios.')
    nid=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_mobile_notifications_v741 VALUES(?,?,?,?,?,?)',(nid,title,body,device_id,'pending',now()))
    return {'notification_id':nid,'status':'queued','delivery':'requires_connected_client'}
def pending_notifications(device_id=''):
    with connect() as c:
        rows=c.execute("SELECT * FROM julia_mobile_notifications_v741 WHERE status='pending' AND (device_id='' OR device_id=?) ORDER BY created_at LIMIT 50",(str(device_id)[:120],)).fetchall()
    return [dict(r) for r in rows]
def acknowledge_notification(nid):
    with connect() as c:
        cur=c.execute("UPDATE julia_mobile_notifications_v741 SET status='delivered' WHERE id=? AND status='pending'",(nid,))
    return {'acknowledged':bool(cur.rowcount)}
def save_mobile_file(name,mime,data_b64):
    name=Path(str(name)).name
    if not name or name in {'.','..'}: raise ValueError('Nome de arquivo inválido.')
    mime=str(mime).lower().split(';')[0].strip()
    if mime not in ALLOWED_MIME: raise ValueError('Tipo de arquivo não permitido.')
    try: raw=base64.b64decode(data_b64,validate=True)
    except Exception as e: raise ValueError('Conteúdo base64 inválido.') from e
    if not raw or len(raw)>MAX_UPLOAD: raise ValueError('Arquivo vazio ou acima de 8 MB.')
    fid=uuid.uuid4().hex; folder=ROOT/'data'/'mobile_shared'; folder.mkdir(parents=True,exist_ok=True)
    target=folder/f'{fid}_{name}'
    target.write_bytes(raw)
    with connect() as c: c.execute('INSERT INTO julia_mobile_files_v741 VALUES(?,?,?,?,?,?)',(fid,name,mime,len(raw),str(target),now()))
    return {'file_id':fid,'name':name,'mime':mime,'size':len(raw),'stored':True}
def list_mobile_files():
    with connect() as c: rows=c.execute('SELECT id,name,mime,size,created_at FROM julia_mobile_files_v741 ORDER BY created_at DESC LIMIT 100').fetchall()
    return [dict(r) for r in rows]
def multimodal_capabilities():
    return {'voice_input':'browser_speech_recognition_on_explicit_action','voice_output':'browser_speech_synthesis','language':'pt-BR','avatar':'GLB v736 with runtime expressions and viseme approximation','expressions':['neutral','happy','thinking','concerned','wave'],'always_listening':False,'server_audio_storage':False,'lip_sync':'grapheme/viseme approximation; not phoneme-aligned speech'}
