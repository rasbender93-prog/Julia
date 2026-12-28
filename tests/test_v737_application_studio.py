from pathlib import Path
import pytest
from jarvis import application_studio_v737 as app


def test_review_requires_confirmation():
    assert app.prepare_cad_review(False)['approval_required']


def test_review_macro_is_read_only_and_export_enabled(tmp_path,monkeypatch):
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    d=app.prepare_cad_review(True)
    code=Path(d['macro']).read_text()
    compile(code,'review.FCMacro','exec')
    assert 'Sketcher::SketchObject' in code and 'Part.export' in code
    assert 'saveAs' not in code


def test_constrained_rectangle_macro(tmp_path,monkeypatch):
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    d=app.prepare_constrained_sketch('rectangle',{'width':20,'height':10},True)
    code=Path(d['macro']).read_text(); compile(code,'sketch.FCMacro','exec')
    assert 'Coincident' in code and 'Horizontal' in code and 'Distance' in code


def test_constrained_sketch_rejects_injection(tmp_path,monkeypatch):
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    with pytest.raises(ValueError): app.prepare_constrained_sketch('circle',{'radius':'__import__("os")'},True)


def test_blender_rig_script_created_and_compiles(tmp_path,monkeypatch):
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    d=app.prepare_julia_blender_rig(True)
    code=Path(d['blender_script']).read_text(); compile(code,'rig.py','exec')
    assert 'shape_key_add' in code and 'edit_bones.new' in code and 'export_skins=True' in code


def test_engineering_workflow_and_report(tmp_path,monkeypatch):
    from jarvis.database import init_db
    from jarvis import application_studio_v736 as v736
    init_db()
    project=tmp_path/'cad.FCStd'; project.write_bytes(b'placeholder')
    fw=tmp_path/'Firmware'; fw.mkdir(); (fw/'Firmware.ino').write_text('#include <Arduino.h>\nvoid setup(){}')
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    monkeypatch.setattr(v736,'_workspace',lambda:tmp_path)
    d=app.create_engineering_workflow('Motor axial','Revisar CAD e firmware',str(project),str(fw),True)
    assert d['created'] and d['workflow'][0]['status']=='pending'
    report=app.consolidate_engineering_report(d['task_id'],True)
    assert Path(report['report']).is_file()
    assert 'Firmware.ino' in Path(report['report']).read_text() or 'Firmware' in Path(report['report']).read_text()


def test_workflow_requires_confirmation():
    d=app.create_engineering_workflow('A','B','','',False)
    assert d['approval_required']


def test_3d_preview_macro_exports_before_and_after_without_source_mutation(tmp_path,monkeypatch):
    monkeypatch.setattr(app,'_workspace',lambda:tmp_path)
    d=app.prepare_3d_change_preview('Body','box_dimensions',{'Length':30,'Width':20,'Height':10},True)
    code=Path(d['macro']).read_text(); compile(code,'preview3d.FCMacro','exec')
    assert 'Part.export' in code and 'JARVIS_Preview_Proposed' in code
    assert 'obj.Length=' not in code and 'saveAs' not in code
