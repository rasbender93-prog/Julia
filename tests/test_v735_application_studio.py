import pytest
from pathlib import Path
from jarvis import application_studio_v735 as app

def test_freecad_operation_requires_confirmation():
    assert app.prepare_freecad_operation("create_box", {}, False)["approval_required"]

def test_freecad_macro_is_allowlisted_and_parametric(tmp_path):
    macro=app._macro_text("create_box",{"length":10,"width":5,"height":3},tmp_path/"x.FCStd")
    assert 'Part::Box' in macro and 'obj.Length = 10.0' in macro
    assert 'saveAs' in macro and 'exec(' not in macro

def test_freecad_rejects_unknown_operation(tmp_path):
    with pytest.raises(ValueError):
        app._macro_text("run_python",{"code":"print(1)"},tmp_path/"x.FCStd")

def test_freecad_rejects_out_of_range_dimension(tmp_path):
    with pytest.raises(ValueError):
        app._macro_text("create_box",{"length":0,"width":2,"height":2},tmp_path/"x.FCStd")

def test_workspace_rejects_external_paths(monkeypatch,tmp_path):
    monkeypatch.setattr(app,"env",lambda k,d="":str(tmp_path/"workspace"))
    (tmp_path/"workspace").mkdir()
    with pytest.raises(PermissionError):
        app._inside_workspace(str(tmp_path/"outside"))

def test_arduino_organization_plan_is_dry_run(monkeypatch,tmp_path):
    project=tmp_path/"workspace"/"Demo"
    project.mkdir(parents=True)
    (project/"Demo.ino").write_text("void setup(){} void loop(){}")
    (project/"readme.md").write_text("demo")
    monkeypatch.setattr(app,"env",lambda k,d="":str(tmp_path/"workspace"))
    result=app.arduino_organization_plan(str(project))
    assert result["changed"] is False
    assert result["groups"]["sketch"]==["Demo.ino"]
    assert (project/"readme.md").exists()

def test_arduino_compile_requires_confirmation(monkeypatch,tmp_path):
    monkeypatch.setattr(app,"env",lambda k,d="":str(tmp_path/"workspace"))
    project=tmp_path/"workspace"/"Demo";project.mkdir(parents=True)
    (project/"Demo.ino").write_text("void setup(){} void loop(){}")
    result=app.compile_arduino_project(str(project),"arduino:avr:uno",False)
    assert result["approval_required"]

def test_arduino_compile_rejects_bad_fqbn_before_cli(monkeypatch,tmp_path):
    monkeypatch.setattr(app,"env",lambda k,d="":str(tmp_path/"workspace"))
    project=tmp_path/"workspace"/"Demo";project.mkdir(parents=True)
    (project/"Demo.ino").write_text("void setup(){} void loop(){}")
    monkeypatch.setattr(app.shutil,"which",lambda x:pytest.fail("CLI must not be queried for invalid FQBN"))
    with pytest.raises(ValueError):
        app.compile_arduino_project(str(project),"not-a-fqbn",True)


def test_inspection_macro_is_read_only_and_requires_confirmation(monkeypatch,tmp_path):
    monkeypatch.setattr(app,"env",lambda k,d="":str(tmp_path/"workspace"))
    assert app.prepare_freecad_inspection(False)["approval_required"]
    result=app.prepare_freecad_inspection(True)
    code=Path(result["macro"]).read_text()
    compile(code,"inspection.FCMacro","exec")
    assert "App.listDocuments()" in code
    assert "saveAs" not in code and "addObject" not in code
