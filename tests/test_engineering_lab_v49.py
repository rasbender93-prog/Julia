import json, struct
import pytest
from jarvis.engineering_lab import build_scene, export_glb, capabilities


def sample():
    return build_scene("Montagem 3D", [
        {"id":"base", "geometry":"box", "dimensions":[100,20,80], "position":[0,0,0], "color":"#336699"},
        {"id":"eixo", "geometry":"cylinder", "dimensions":[10,40,10], "position":[0,30,0]},
        {"id":"rotor", "geometry":"torus", "dimensions":[50,8,50], "position":[0,55,0]},
    ], units="mm")


def test_glb_header_and_json_chunk_are_valid():
    data=export_glb(sample())
    magic, version, total=struct.unpack_from("<4sII",data,0)
    assert magic == b"glTF" and version == 2 and total == len(data)
    json_len, kind=struct.unpack_from("<I4s",data,12)
    assert kind == b"JSON"
    doc=json.loads(data[20:20+json_len].decode("utf-8"))
    assert doc["asset"]["version"] == "2.0"
    assert len(doc["meshes"]) == 3
    assert doc["nodes"][0]["translation"] == [0.0,0.0,0.0]
    assert doc["accessors"][0]["max"] == [0.05,0.01,0.04]


def test_glb_rejects_unvalidated_scene():
    with pytest.raises(ValueError):
        export_glb({"schema":"jarvis.scene.v1"})


def test_glb_contains_binary_chunk_and_all_primitives():
    scene=build_scene("Primitivas", [{"id":g,"geometry":g} for g in ["box","sphere","cylinder","cone","torus"]])
    data=export_glb(scene)
    json_len=struct.unpack_from("<I",data,12)[0]
    bin_header=20+json_len
    bin_len, bin_type=struct.unpack_from("<I4s",data,bin_header)
    assert bin_type == b"BIN\0"
    assert bin_len > 0 and bin_header+8+bin_len == len(data)
    assert capabilities()["export_formats"] == ["json","glb"]
