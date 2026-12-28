import pytest
from jarvis import database
from jarvis.bioprocess_studio_v721 import init_v721,status,polymer_catalog,add_record,list_records,teaching_model

def setup_db(tmp_path,monkeypatch):
 monkeypatch.setattr(database,"DB_PATH",str(tmp_path/"test.sqlite3")); init_v721()

def test_catalog_includes_chitin_and_chitosan():
 c=polymer_catalog(); assert "chitin" in c and "chitosan" in c
 assert c["chitin"]["name"]=="Quitina"

def test_add_and_list_literature_record(tmp_path,monkeypatch):
 setup_db(tmp_path,monkeypatch)
 r=add_record({"record_type":"biopolymer","title":"Revisão de quitosana","source_url":"https://example.org/review","identifier":"doi:example","summary":"Revisão descritiva de propriedades publicadas.","limitations":"Escopo limitado."})
 assert list_records()[0]["id"]==r["id"]

def test_rejects_non_https_url(tmp_path,monkeypatch):
 setup_db(tmp_path,monkeypatch)
 with pytest.raises(ValueError): add_record({"record_type":"biopolymer","title":"Registro de material","source_url":"http://example.org","summary":"Descrição suficiente para o teste."})

def test_synthetic_model_is_descriptive_only():
 r=teaching_model({"values":[1,2,3]})
 assert r["mean"]==2 and r["not_for_process_control"] is True
 assert status()["physical_process_control"] is False
