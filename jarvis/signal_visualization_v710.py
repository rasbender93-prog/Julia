"""JARVIS 7.10 — visualization and comparison for synthetic DSP experiments."""
from __future__ import annotations
import math
from .signal_lab_v79 import get_experiment, generate_synthetic, analyze_signal

NOTICE = "Visualização de sinais artificiais; não representa aquisição fisiológica, diagnóstico ou leitura neural real."

def _dft_power(values, sample_rate):
    n=len(values); out=[]
    for k in range(1, min(n//2, 64)+1):
        re=im=0.0
        for i,x in enumerate(values):
            angle=2*math.pi*k*i/n
            re += x*math.cos(angle); im -= x*math.sin(angle)
        out.append({"frequency_hz": round(k*sample_rate/n, 4), "power": round((re*re+im*im)/(n*n), 8)})
    return out

def _spectrogram(samples, sample_rate, window=64, hop=32):
    if len(samples)<window: window=max(16, 2**int(math.log2(len(samples))))
    rows=[]
    for start in range(0, len(samples)-window+1, hop):
        segment=samples[start:start+window]
        mean=sum(segment)/len(segment)
        centered=[(x-mean)*(0.5-0.5*math.cos(2*math.pi*i/(window-1))) for i,x in enumerate(segment)]
        bins=_dft_power(centered, sample_rate)
        rows.append({"time_seconds":round((start+window/2)/sample_rate,4),"power":[x['power'] for x in bins]})
    return {"window_samples":window,"hop_samples":hop,"frequency_bins_hz":[x['frequency_hz'] for x in _dft_power([0.0]*window,sample_rate)],"frames":rows}

def visualization(experiment_id):
    item=get_experiment(experiment_id)
    if not item: raise KeyError(experiment_id)
    cfg=item['config']; generated=generate_synthetic(cfg['kind'],cfg['sample_rate_hz'],cfg['duration_seconds'],cfg['seed'])
    samples=generated['samples']; rate=cfg['sample_rate_hz']; step=max(1,len(samples)//512)
    points=[{"time_seconds":round(i/rate,4),"amplitude":samples[i]} for i in range(0,len(samples),step)]
    analysis=analyze_signal(samples,rate,cfg.get('filter_window',1))
    return {"experiment_id":experiment_id,"name":item['name'],"signal":points,"spectrum":analysis['spectrum'],"spectrogram":_spectrogram(samples,rate),"summary":{"sample_count":analysis['sample_count'],"sample_rate_hz":rate,"duration_seconds":analysis['duration_seconds'],"rms":analysis['rms'],"dominant_frequency_hz":analysis['dominant_frequency_hz']},"notice":NOTICE}

def compare_experiments(experiment_ids):
    if not isinstance(experiment_ids,list) or not 2<=len(experiment_ids)<=5: raise ValueError('Informe de 2 a 5 experimentos.')
    items=[]
    for eid in dict.fromkeys(experiment_ids):
        item=get_experiment(eid)
        if not item: raise KeyError(eid)
        cfg=item['config']; data=generate_synthetic(cfg['kind'],cfg['sample_rate_hz'],cfg['duration_seconds'],cfg['seed'])
        metrics=analyze_signal(data['samples'],cfg['sample_rate_hz'],cfg.get('filter_window',1))
        items.append({"id":eid,"name":item['name'],"kind":cfg['kind'],"sample_rate_hz":cfg['sample_rate_hz'],"duration_seconds":cfg['duration_seconds'],"rms":metrics['rms'],"dominant_frequency_hz":metrics['dominant_frequency_hz']})
    return {"experiments":items,"notice":NOTICE}
