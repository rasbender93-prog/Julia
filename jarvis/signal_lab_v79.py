"""JARVIS 7.9 — reproducible DSP sandbox using synthetic signals only.
No hardware acquisition, device drivers, stimulation, or human-subject workflow.
"""
from __future__ import annotations
import json, math, uuid, random
from datetime import datetime, timezone
from .database import connect

ALLOWED_WAVES={"sine","square","synthetic_eeg"}

def _now(): return datetime.now(timezone.utc).isoformat()

def init_v79():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v79_experiments(
          id TEXT PRIMARY KEY, name TEXT NOT NULL, config_json TEXT NOT NULL,
          result_json TEXT NOT NULL, created_at TEXT NOT NULL)""")

def _dft_power(samples, sample_rate):
    n=len(samples); bins=[]
    # Direct DFT intentionally capped to keep the portable sandbox predictable.
    for k in range(1, min(n//2, 128)+1):
        re=im=0.0
        for i,x in enumerate(samples):
            a=2*math.pi*k*i/n; re += x*math.cos(a); im -= x*math.sin(a)
        bins.append({"frequency_hz": round(k*sample_rate/n, 4), "power": round((re*re+im*im)/(n*n), 8)})
    return bins

def _moving_average(xs, window):
    out=[]; acc=0.0
    for i,x in enumerate(xs):
        acc += x
        if i>=window: acc -= xs[i-window]
        out.append(acc/min(i+1,window))
    return out

def analyze_signal(samples, sample_rate, filter_window=1):
    if not isinstance(samples,list) or not 16<=len(samples)<=2048: raise ValueError("Amostras devem conter entre 16 e 2048 pontos.")
    if not all(isinstance(x,(int,float)) and math.isfinite(x) for x in samples): raise ValueError("Sinal contém valores inválidos.")
    if not isinstance(sample_rate,(int,float)) or not 1<=sample_rate<=4096: raise ValueError("Taxa de amostragem inválida.")
    if not isinstance(filter_window,int) or not 1<=filter_window<=min(64,len(samples)): raise ValueError("Janela de filtro inválida.")
    xs=[float(x) for x in samples]; filtered=_moving_average(xs,filter_window)
    mean=sum(filtered)/len(filtered); centered=[x-mean for x in filtered]
    rms=math.sqrt(sum(x*x for x in centered)/len(centered))
    crossings=sum(1 for a,b in zip(centered,centered[1:]) if (a<=0<b) or (a>=0>b))
    spectrum=_dft_power(centered,float(sample_rate))
    peak=max(spectrum,key=lambda x:x['power']) if spectrum else {"frequency_hz":0,"power":0}
    return {"sample_count":len(xs),"sample_rate_hz":float(sample_rate),"duration_seconds":round(len(xs)/float(sample_rate),6),
      "mean":round(mean,8),"rms":round(rms,8),"zero_crossings":crossings,
      "zero_crossing_rate":round(crossings/max(1,len(xs)-1),8),"dominant_frequency_hz":peak['frequency_hz'],
      "spectrum":spectrum,"filtered_samples":[round(x,8) for x in filtered],
      "notice":"Dados sintéticos ou fornecidos pelo usuário para análise matemática; não são diagnóstico nem leitura neural."}

def generate_synthetic(kind="synthetic_eeg", sample_rate=128, duration=4, seed=7):
    if kind not in ALLOWED_WAVES: raise ValueError("Tipo de sinal não permitido.")
    if not isinstance(sample_rate,int) or not 16<=sample_rate<=512: raise ValueError("Taxa de amostragem deve ficar entre 16 e 512 Hz.")
    if not isinstance(duration,int) or not 1<=duration<=8: raise ValueError("Duração deve ficar entre 1 e 8 segundos.")
    rng=random.Random(seed); n=sample_rate*duration; values=[]
    for i in range(n):
        t=i/sample_rate
        if kind=="sine": x=math.sin(2*math.pi*10*t)
        elif kind=="square": x=1.0 if math.sin(2*math.pi*5*t)>=0 else -1.0
        else: x=0.65*math.sin(2*math.pi*10*t)+0.25*math.sin(2*math.pi*18*t)+0.1*math.sin(2*math.pi*3*t)+rng.gauss(0,0.12)
        values.append(round(x,8))
    return {"kind":kind,"sample_rate_hz":sample_rate,"duration_seconds":duration,"seed":seed,"samples":values,
      "notice":"Sinal artificial para demonstração de processamento digital; não representa uma pessoa nem aquisição de EEG real."}

def create_experiment(name, kind="synthetic_eeg", sample_rate=128, duration=4, seed=7, filter_window=3):
    init_v79(); name=(name or "").strip()
    if not name or len(name)>160: raise ValueError("Nome do experimento inválido.")
    generated=generate_synthetic(kind,sample_rate,duration,seed)
    analysis=analyze_signal(generated['samples'],sample_rate,filter_window)
    config={k:generated[k] for k in ('kind','sample_rate_hz','duration_seconds','seed')}; config['filter_window']=filter_window
    result={"analysis":analysis,"signal_preview":generated['samples'][:256],"notice":generated['notice']}
    item={"id":str(uuid.uuid4()),"name":name,"config":config,"result":result,"created_at":_now()}
    with connect() as db:
        db.execute('INSERT INTO v79_experiments VALUES(?,?,?,?,?)',(item['id'],name,json.dumps(config),json.dumps(result),item['created_at']))
    return item

def list_experiments(limit=50):
    init_v79(); limit=max(1,min(int(limit),100))
    with connect() as db: rows=db.execute('SELECT * FROM v79_experiments ORDER BY created_at DESC LIMIT ?',(limit,)).fetchall()
    return [{"id":r['id'],"name":r['name'],"config":json.loads(r['config_json']),"result":json.loads(r['result_json']),"created_at":r['created_at']} for r in rows]

def get_experiment(experiment_id):
    return next((x for x in list_experiments(100) if x['id']==experiment_id),None)
