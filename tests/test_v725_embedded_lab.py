from jarvis.embedded_lab_v725 import status, create_project, add_artifact, report, simulate_logic, init_v725
init_v725()

def test_platform_catalog_and_boundaries():
    data=status()
    assert set(data['platforms']) == {'arduino','esp32','raspberry_pi'}
    assert data['disabled'] and 'acesso a USB/serial' in data['disabled']

def test_embedded_project_artifact_and_report():
    p=create_project({'title':'Projeto embarcado teste','platform':'esp32','project_type':'biomaterials_data_pipeline','objective':'Organizar dados sintéticos de pesquisa de biomateriais','description':'Projeto digital.'})
    a=add_artifact({'project_id':p['id'],'kind':'architecture_note','title':'Arquitetura lógica','content':'Separar aquisição sintética, processamento e painel.','evidence':'concept'})
    r=report(p['id'])
    assert a['project_id']==p['id']
    assert r['summary']['artifact_count']==1
    assert r['project']['platform']=='esp32'

def test_logic_simulation_and_invalid_transition():
    r=simulate_logic({'states':['OFF','READ','REPORT'],'initial_state':'OFF','transitions':[{'from':'OFF','event':'start','to':'READ'},{'from':'READ','event':'finish','to':'REPORT'}]})
    assert r['trace']==['OFF','READ','REPORT']
    try:
        simulate_logic({'states':['OFF','READ'],'initial_state':'OFF','transitions':[{'from':'READ','event':'bad','to':'OFF'}]})
    except ValueError as e:
        assert 'Transição inválida' in str(e)
    else:
        raise AssertionError('Transição inconsistente deveria ser rejeitada')


def test_v726_telemetry_is_deterministic_and_flagged():
    from jarvis.virtual_twin_v726 import simulate_telemetry
    args = {'signal_name':'temperatura_demo','points':12,'baseline':10,'amplitude':8,'lower_limit':0,'upper_limit':15,'window':2}
    result = simulate_telemetry(args)
    assert result['mode'] == 'synthetic_telemetry'
    assert len(result['samples']) == 12
    assert result['summary']['count'] == 12
    assert result['physical_equivalence'] is False
    assert simulate_telemetry(args)['samples'] == result['samples']


def test_v726_telemetry_rejects_invalid_limits():
    from jarvis.virtual_twin_v726 import simulate_telemetry
    try:
        simulate_telemetry({'signal_name':'x','points':4,'lower_limit':9,'upper_limit':2})
    except ValueError:
        pass
    else:
        raise AssertionError('Limites invertidos deveriam ser rejeitados')


def test_v726_digital_twin_trace():
    from jarvis.virtual_twin_v726 import simulate_twin
    result = simulate_twin({'states':['IDLE','COLLECT','REVIEW'],'initial_state':'IDLE','transitions':[{'from':'IDLE','to':'COLLECT'},{'from':'COLLECT','to':'REVIEW'}]})
    assert result['trace'] == ['IDLE','COLLECT','REVIEW']
    assert result['physical_equivalence'] is False
