import json
import pytest
from pathlib import Path
from jarvis import application_studio_v736 as app

def test_structured_inspection_requires_confirmation():
    assert app.freecad_document_inspection(False)["approval_required"]

def test_parametric_change_allowlist_and_preview(tmp_path,monkeypatch):
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    result=app.prepare_cad_change("Box001","box_dimensions",{"Length":25,"Width":12},True)
    preview=Path(result["preview_macro"]).read_text()
    apply=Path(result["approved_apply_macro"]).read_text()
    compile(preview,"preview.FCMacro","exec")
    compile(apply,"apply.FCMacro","exec")
    assert "before" in preview and "proposed" in preview
    assert "obj.Length=25.0" in apply
    assert "saveAs" not in apply

def test_parametric_change_rejects_python_injection(tmp_path,monkeypatch):
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    with pytest.raises(ValueError):
        app.prepare_cad_change("Box","box_dimensions",{"Length":"__import__('os')"},True)

def test_sketch_macro_is_allowlisted(tmp_path,monkeypatch):
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    result=app.prepare_sketch("rectangle",{"width":20,"height":10},True)
    code=Path(result["macro"]).read_text()
    compile(code,"sketch.FCMacro","exec")
    assert "Sketcher::SketchObject" in code and "LineSegment" in code

def test_sketch_rejects_unknown_kind(tmp_path,monkeypatch):
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    with pytest.raises(ValueError):
        app.prepare_sketch("arbitrary",{},True)

def test_arduino_library_analysis_is_read_only(tmp_path,monkeypatch):
    project=tmp_path/"Demo";project.mkdir()
    (project/"Demo.ino").write_text('#include <Arduino.h>\n#include <Wire.h>\n#include <UnknownThing.h>\n')
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    monkeypatch.setattr(app.shutil,"which",lambda _:None)
    result=app.arduino_library_analysis(str(project))
    assert "UnknownThing.h" in result["review_needed"]
    assert (project/"Demo.ino").exists()

def test_arduino_source_preview_limits_to_source_files(tmp_path,monkeypatch):
    project=tmp_path/"Demo";project.mkdir()
    (project/"Demo.ino").write_text("void setup(){}")
    (project/"notes.txt").write_text("not source")
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    result=app.arduino_source_preview(str(project))
    assert [x["name"] for x in result["files"]]==["Demo.ino"]

def test_operational_memory_roundtrip():
    from jarvis.database import init_db
    init_db()
    app.init_operational_memory()
    task=app.create_operational_task("Teste integração","Validar continuidade")
    tid=task["task"]["id"]
    updated=app.add_operational_event(tid,"checkpoint","FreeCAD","Documento consultado","/projects/demo.FCStd",{"objects":3})
    assert updated["task"]["current_app"]=="FreeCAD"
    assert updated["events"][-1]["metadata"]["objects"]==3
    paused=app.update_operational_task(tid,"paused",{"last_step":"inspeção"})
    assert paused["task"]["status"]=="paused"
    assert paused["context"]["last_step"]=="inspeção"

def test_operational_memory_rejects_unknown_app():
    task=app.create_operational_task("Teste app inválido","")
    with pytest.raises(ValueError):
        app.add_operational_event(task["task"]["id"],"note","UnknownApp","x")


def test_freecad_structured_inspection_macro_compiles(tmp_path,monkeypatch):
    monkeypatch.setattr(app,"_workspace",lambda:tmp_path)
    result=app.freecad_document_inspection(True)
    code=Path(result["macro"]).read_text()
    compile(code,"inspection.FCMacro","exec")
    assert "PropertiesList" in code and "ExpressionEngine" in code
    assert "saveAs" not in code
