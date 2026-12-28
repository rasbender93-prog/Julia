"""JARVIS 7.3: documentary evaluation of commercial BCI-related hardware only."""
CRITERIA = ('intended_use','regulatory_status','published_evidence','data_format_documentation',
            'privacy_and_security','vendor_support','total_cost','limitations','independent_validation')
PROHIBITED = {'device_connection':False,'device_control':False,'stimulation':False,
              'human_testing_protocols':False,'clinical_recommendation':False}

def evaluation_template(product_name: str, manufacturer: str = '') -> dict:
    name=(product_name or '').strip()
    if not name or len(name)>160: raise ValueError('Informe um nome de equipamento válido.')
    return {'product_name':name,'manufacturer':manufacturer.strip()[:160],
            'evaluation_type':'documentary_only','criteria':{k:{'status':'not_reviewed','notes':''} for k in CRITERIA},
            'prohibited_capabilities':PROHIBITED.copy(),
            'decision':'pending_human_review',
            'warning':'Não é autorização para conectar, testar ou utilizar equipamento em pessoas.'}

def score_documentation(record: dict) -> dict:
    criteria=record.get('criteria',{})
    reviewed=sum(1 for k in CRITERIA if criteria.get(k,{}).get('status') in {'documented','independently_verified'})
    return {'reviewed_criteria':reviewed,'total_criteria':len(CRITERIA),
            'coverage_percent':round(reviewed/len(CRITERIA)*100,1),
            'decision':'pending_human_review','not_a_safety_rating':True}
