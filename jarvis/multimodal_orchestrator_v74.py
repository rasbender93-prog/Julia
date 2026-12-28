"""JARVIS 7.4: supervised multimodal context; no continuous capture."""
from datetime import datetime, timezone
from .bci_sandbox import validate_command

ALLOWED_CHANNELS={'text','user_supplied_image_description','user_supplied_transcription','synthetic_bci'}

def prepare_multimodal_session(*, inputs: list[dict], explicit_session_consent: bool,
                               bci_command: str | None = None, confidence: float = 0.0,
                               signal_quality: float = 0.0) -> dict:
    if not explicit_session_consent: raise PermissionError('Inicie e autorize a sessão explicitamente.')
    if not isinstance(inputs,list) or not 1<=len(inputs)<=12: raise ValueError('Informe de 1 a 12 entradas.')
    normalized=[]
    for item in inputs:
        channel=item.get('channel')
        content=str(item.get('content','')).strip()
        if channel not in ALLOWED_CHANNELS or not content or len(content)>8000:
            raise ValueError('Entrada multimodal inválida ou canal não permitido.')
        if channel=='synthetic_bci' and item.get('source')!='synthetic_generated':
            raise ValueError('A entrada BCI deve ser gerada pelo simulador sintético.')
        normalized.append({'channel':channel,'content':content,'source':item.get('source','user_supplied')})
    decision=None
    if bci_command:
        decision=validate_command(bci_command,confidence,signal_quality)
        if decision.get('accepted'):
            decision['requires_confirmation']=True
    return {'session_id':datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'),
            'created_at':datetime.now(timezone.utc).isoformat(),'inputs':normalized,
            'bci_simulation_decision':decision,'continuous_capture':False,
            'microphone_access':False,'camera_access':False,'neural_hardware_access':False,
            'outputs':['screen','text','audio','commercial_haptic_peripheral'],
            'status':'prepared_for_assistant_review'}
