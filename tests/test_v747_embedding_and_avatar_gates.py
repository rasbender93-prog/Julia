import json, sys, types
from pathlib import Path
import pytest
from jarvis import julia_workspace_v745 as embeddings

def test_local_encoder_weights_are_loaded_once(monkeypatch, tmp_path):
    calls={"loads":0}
    class FakeModel:
        def encode(self, texts, **kwargs):
            import numpy as np
            return np.array([[1.0,0.0,0.0]],dtype="float32")
    class FakeSentenceTransformer:
        def __new__(cls, path, **kwargs):
            calls["loads"] += 1
            return FakeModel()
    monkeypatch.setenv("JARVIS_EMBEDDING_MODEL_PATH",str(tmp_path/"model"))
    monkeypatch.setenv("JARVIS_EMBEDDING_MODEL_ID","test-local")
    monkeypatch.setitem(sys.modules,"sentence_transformers",types.SimpleNamespace(SentenceTransformer=FakeSentenceTransformer))
    embeddings._MODEL_CACHE.clear()
    model_a,vec_a=embeddings._encode("primeira consulta")
    model_b,vec_b=embeddings._encode("segunda consulta")
    assert model_a == model_b == "test-local"
    assert calls["loads"] == 1
    assert vec_a == vec_b == [1.0,0.0,0.0]
    embeddings._MODEL_CACHE.clear()

def test_bundled_glb_is_not_misreported_as_final_avatar():
    from tools.blender.validate_julia_glb_v744 import validate
    asset=Path(__file__).parents[1]/"jarvis"/"static"/"assets"/"julia_starter_v736.glb"
    with pytest.raises(ValueError,match="meshes, skins, animações e morph targets"):
        validate(asset)
