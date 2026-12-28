"""JARVIS 7.11 — educational ML experiments on synthetic signal features only.
No real EEG acquisition, clinical inference, or hardware integration.
"""
from __future__ import annotations
import json, math, random, uuid
from datetime import datetime, timezone
from .database import connect
from .signal_lab_v79 import generate_synthetic, analyze_signal

LABELS = ("sine", "square", "synthetic_eeg")
NOTICE = ("Experimento educacional com dados artificiais. Métricas não representam validade clínica, "
          "desempenho em pessoas ou leitura neural real.")

def _now(): return datetime.now(timezone.utc).isoformat()

def init_v711():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v711_ml_experiments(
          id TEXT PRIMARY KEY, name TEXT NOT NULL, config_json TEXT NOT NULL,
          result_json TEXT NOT NULL, created_at TEXT NOT NULL)""")

def _features(kind, seed, sample_rate=128, duration=2):
    generated=generate_synthetic(kind, sample_rate, duration, seed)
    a=analyze_signal(generated['samples'], sample_rate, 1)
    spectrum=a['spectrum']
    total=sum(x['power'] for x in spectrum) or 1e-12
    low=sum(x['power'] for x in spectrum if x['frequency_hz'] < 8)
    mid=sum(x['power'] for x in spectrum if 8 <= x['frequency_hz'] < 20)
    high=sum(x['power'] for x in spectrum if x['frequency_hz'] >= 20)
    return [a['rms'], a['zero_crossing_rate'], low/total, mid/total, high/total]

def _dataset(samples_per_class, seed):
    rows=[]
    for ci, label in enumerate(LABELS):
        for j in range(samples_per_class):
            # Different deterministic seeds generate independent synthetic examples.
            rows.append({"x":_features(label, seed + ci*100003 + j*7919), "y":label})
    random.Random(seed).shuffle(rows)
    return rows

def _split(rows, seed):
    rng=random.Random(seed); train=[]; val=[]; test=[]
    for label in LABELS:
        group=[r for r in rows if r['y']==label]; rng.shuffle(group)
        n=len(group); ntr=max(1,int(n*.6)); nv=max(1,int(n*.2))
        if ntr+nv>=n: ntr=n-2; nv=1
        train += group[:ntr]; val += group[ntr:ntr+nv]; test += group[ntr+nv:]
    rng.shuffle(train); rng.shuffle(val); rng.shuffle(test)
    return train,val,test

def _scale_fit(rows):
    width=len(rows[0]['x']); means=[sum(r['x'][i] for r in rows)/len(rows) for i in range(width)]
    scales=[]
    for i,m in enumerate(means):
        sd=math.sqrt(sum((r['x'][i]-m)**2 for r in rows)/len(rows))
        scales.append(sd if sd>1e-12 else 1.0)
    return means,scales

def _transform(rows, params):
    means,scales=params
    return [[(v-means[i])/scales[i] for i,v in enumerate(r['x'])] for r in rows]

def _distance(a,b): return sum((x-y)**2 for x,y in zip(a,b))

def _fit_predict(model, train_x, train_y, query_x, k=3):
    if model=="nearest_centroid":
        centers={}
        for label in LABELS:
            group=[x for x,y in zip(train_x,train_y) if y==label]
            centers[label]=[sum(x[i] for x in group)/len(group) for i in range(len(group[0]))]
        return [min(LABELS,key=lambda label:_distance(q,centers[label])) for q in query_x]
    predictions=[]
    for q in query_x:
        nearest=sorted(((_distance(q,x),y) for x,y in zip(train_x,train_y)),key=lambda z:z[0])[:k]
        votes={label:0.0 for label in LABELS}
        for dist,label in nearest: votes[label]+=1.0/(math.sqrt(dist)+1e-9)
        predictions.append(max(LABELS,key=lambda label:votes[label]))
    return predictions

def _loo_predict(model, xs, ys):
    out=[]
    for i,q in enumerate(xs):
        other_x=xs[:i]+xs[i+1:]; other_y=ys[:i]+ys[i+1:]
        out.extend(_fit_predict(model,other_x,other_y,[q]))
    return out

def _metrics(actual,predicted):
    matrix={a:{p:0 for p in LABELS} for a in LABELS}
    for a,p in zip(actual,predicted): matrix[a][p]+=1
    per={}
    for label in LABELS:
        tp=matrix[label][label]; fp=sum(matrix[a][label] for a in LABELS if a!=label)
        fn=sum(matrix[label][p] for p in LABELS if p!=label)
        precision=tp/(tp+fp) if tp+fp else 0.0; recall=tp/(tp+fn) if tp+fn else 0.0
        f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
        per[label]={"precision":round(precision,4),"recall":round(recall,4),"f1":round(f1,4),"support":sum(matrix[label].values())}
    accuracy=sum(matrix[l][l] for l in LABELS)/max(1,len(actual))
    return {"accuracy":round(accuracy,4),"macro_f1":round(sum(per[l]['f1'] for l in LABELS)/len(LABELS),4),"per_class":per,"confusion_matrix":matrix,"sample_count":len(actual)}

def run_experiment(name="Comparação de classificadores sintéticos", samples_per_class=30, seed=23):
    init_v711(); name=(name or "").strip()
    if not name or len(name)>160: raise ValueError("Nome do experimento inválido.")
    if not isinstance(samples_per_class,int) or not 12<=samples_per_class<=100: raise ValueError("Use entre 12 e 100 amostras por classe.")
    if not isinstance(seed,int) or not 0<=seed<=1000000: raise ValueError("Semente inválida.")
    rows=_dataset(samples_per_class,seed); train,val,test=_split(rows,seed)
    params=_scale_fit(train); train_x=_transform(train,params); val_x=_transform(val,params); test_x=_transform(test,params)
    train_y=[r['y'] for r in train]; val_y=[r['y'] for r in val]; test_y=[r['y'] for r in test]
    models=[]
    for model in ("knn_k3","nearest_centroid"):
        kind="knn" if model.startswith("knn") else model
        train_pred=_loo_predict(kind,train_x,train_y)
        val_pred=_fit_predict(kind,train_x,train_y,val_x)
        test_pred=_fit_predict(kind,train_x,train_y,test_x)
        train_m=_metrics(train_y,train_pred); val_m=_metrics(val_y,val_pred); test_m=_metrics(test_y,test_pred)
        gap=round(train_m['accuracy']-test_m['accuracy'],4)
        models.append({"model":model,"train":train_m,"validation":val_m,"test":test_m,
                       "generalization_gap":gap,"overfit_warning":gap>0.2})
    config={"samples_per_class":samples_per_class,"seed":seed,"classes":list(LABELS),"split":{"train":len(train),"validation":len(val),"test":len(test)},"features":["rms","zero_crossing_rate","relative_power_below_8hz","relative_power_8_to_20hz","relative_power_20hz_plus"],"normalization":"z-score fitted only on training partition"}
    result={"models":models,"dataset_size":len(rows),"split":config['split'],"notice":NOTICE,
            "methodology":"Estratificação determinística; normalização ajustada somente no treino; métrica de treino por validação leave-one-out; validação e teste separados; sem ajuste de hiperparâmetros no teste."}
    item={"id":str(uuid.uuid4()),"name":name,"config":config,"result":result,"created_at":_now()}
    with connect() as db:
        db.execute("INSERT INTO v711_ml_experiments VALUES(?,?,?,?,?)",(item['id'],name,json.dumps(config),json.dumps(result),item['created_at']))
    return item

def list_experiments(limit=50):
    init_v711(); limit=max(1,min(int(limit),100))
    with connect() as db: rows=db.execute("SELECT * FROM v711_ml_experiments ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
    return [{"id":r['id'],"name":r['name'],"config":json.loads(r['config_json']),"result":json.loads(r['result_json']),"created_at":r['created_at']} for r in rows]

def get_experiment(experiment_id):
    return next((x for x in list_experiments(100) if x['id']==experiment_id),None)
