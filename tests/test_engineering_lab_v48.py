import pytest
from jarvis.engineering_lab import build_scene, capabilities

def test_scene_manifest_normalizes_and_validates():
    scene = build_scene("Motor experimental", [{"id":"stator", "geometry":"cylinder", "dimensions":[0.2,0.2,0.1], "color":"#AABBCC"}])
    assert scene["schema"] == "jarvis.scene.v1"
    assert scene["objects"][0]["material"]["color"] == "#aabbcc"
    assert scene["validation"]["passed"] is True

def test_scene_rejects_duplicate_ids_and_invalid_geometry():
    with pytest.raises(ValueError):
        build_scene("Cena teste", [{"id":"x"}, {"id":"x"}])
    with pytest.raises(ValueError):
        build_scene("Cena teste", [{"geometry":"unknown"}])

def test_scene_rejects_nonpositive_dimensions_and_bad_units():
    with pytest.raises(ValueError):
        build_scene("Cena teste", [{"dimensions":[1,0,1]}])
    with pytest.raises(ValueError):
        build_scene("Cena teste", [{"id":"a"}], units="inch")

def test_capabilities_do_not_claim_external_rendering():
    info = capabilities()
    assert info["native_scene_manifest"] is True
    assert "pending" in info["external_renderers"]["threejs"]
