"""JARVIS 7.2: synthetic-only signal lab. No hardware acquisition or stimulation."""
import math
from statistics import mean, pstdev

SAFE_STATUS = {'enabled': True, 'mode': 'synthetic_simulation_only', 'hardware_io': False,
               'neural_stimulation': False, 'human_data_ingestion': False}

def generate_synthetic_signal(samples: int = 256, frequency_hz: float = 10.0,
                              sample_rate_hz: float = 128.0, noise: float = 0.0) -> dict:
    if not 32 <= samples <= 4096: raise ValueError('Amostras devem estar entre 32 e 4096.')
    if not 1 <= frequency_hz <= 40 or not 64 <= sample_rate_hz <= 512:
        raise ValueError('Parâmetros fora dos limites da simulação.')
    if not 0 <= noise <= 0.25: raise ValueError('Ruído deve estar entre 0 e 0.25.')
    # Deterministic synthetic noise makes experiments reproducible.
    values=[]
    for i in range(samples):
        base=math.sin(2*math.pi*frequency_hz*i/sample_rate_hz)
        pseudo=((i*1103515245+12345) % 65536)/65535.0*2-1
        values.append(base + noise*pseudo)
    return {'samples':values,'sample_rate_hz':sample_rate_hz,'frequency_hz':frequency_hz,
            'source':'synthetic_generated','hardware_io':False}

def extract_features(signal: dict) -> dict:
    if signal.get('source') != 'synthetic_generated' or signal.get('hardware_io') is not False:
        raise ValueError('Somente sinais sintéticos gerados pelo laboratório são aceitos.')
    x=signal.get('samples')
    if not isinstance(x,list) or len(x)<32 or len(x)>4096: raise ValueError('Sinal inválido.')
    vals=[float(v) for v in x]
    if any(not math.isfinite(v) for v in vals): raise ValueError('Sinal contém valor não finito.')
    return {'sample_count':len(vals),'mean':mean(vals),'std_dev':pstdev(vals),
            'min':min(vals),'max':max(vals),'rms':math.sqrt(mean(v*v for v in vals)),
            'source':'synthetic_generated','clinical_interpretation':False}

def research_dashboard() -> dict:
    signal=generate_synthetic_signal()
    return {'status':SAFE_STATUS,'features':extract_features(signal),
            'research_notice':'Demonstração matemática; não representa diagnóstico nem aquisição neural.'}
