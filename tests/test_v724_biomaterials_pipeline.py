import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jarvis.biomaterials_pipeline_v724 import STAGES, status, create_project, add_record, project_report, init_v724
init_v724()

def test_pipeline_has_eight_ordered_stages():
    assert len(STAGES) == 8
    assert STAGES[0]['id'] == 'genomic_question'
    assert STAGES[-1]['id'] == 'review_gate'
    assert status()['physical_bioprocessor_control'] is False

def test_pipeline_project_and_traceability(tmp_path, monkeypatch):
    # The shared database adapter uses the configured local DB; project IDs are isolated per test.
    project = create_project({'title':'Projeto teste v724','objective':'Avaliar documentalmente um biomaterial de referência','scope':'Dados públicos e literatura.'})
    rec = add_record({'project_id':project['id'],'stage_id':'genomic_question','kind':'question','title':'Pergunta central','description':'Qual evidência pública sustenta a hipótese de pesquisa?','evidence_class':'hypothesis','limitations':'Hipótese inicial.'})
    report = project_report(project['id'])
    assert rec['project_id'] == project['id']
    assert report['summary']['records'] == 1
    assert report['summary']['stages_with_records'] == 1
    assert 'bioinformatics_evidence' in report['summary']['empty_stages']

def test_pipeline_rejects_unknown_stage():
    p = create_project({'title':'Projeto teste inválido','objective':'Projeto para validar restrições do pipeline','scope':''})
    try:
        add_record({'project_id':p['id'],'stage_id':'unknown','kind':'question','title':'Registro inválido','description':'Descrição suficientemente longa','evidence_class':'hypothesis'})
    except ValueError as exc:
        assert 'Etapa desconhecida' in str(exc)
    else:
        raise AssertionError('Etapa desconhecida deveria ser rejeitada')
