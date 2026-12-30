import ast
import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_blender_builder_is_valid_python_and_uses_axis_conversion():
    path = ROOT / "tools/blender/build_julia_rig_v749.py"
    source = path.read_text(encoding="utf-8")
    ast.parse(source)
    assert "transform_apply(location=False, rotation=True, scale=True)" in source
    assert "Julia_Greeting_Wave_v749" in source
    assert "viseme_MBP" in source


def test_strict_validator_rejects_unrigged_starter_glb():
    from tools.blender.validate_julia_glb_v749 import validate
    source = ROOT / "jarvis/static/assets/julia_starter_v736.glb"
    try:
        validate(source)
    except ValueError as exc:
        assert "meshes, nodes e skin" in str(exc) or "Juntas ausentes" in str(exc)
    else:
        raise AssertionError("Starter GLB não pode ser aceito como avatar funcional")


def test_android_release_metadata_and_ci_are_current():
    gradle = (ROOT / "android-native/app/build.gradle").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/validate-julia.yml").read_text(encoding="utf-8")
    assert "versionCode 749" in gradle
    assert "versionName '7.49.0'" in gradle
    assert "testDebugUnitTest" in workflow
    assert "assembleDebug" in workflow
    assert "bundleRelease" in workflow
    assert "build_julia_rig_v749.py" in workflow
    assert "validate_julia_glb_v749.py" in workflow
    assert "python3-numpy" in workflow


def test_strict_validator_accepts_complete_minimal_glb_structure(tmp_path):
    import struct
    from tools.blender.validate_julia_glb_v749 import REQUIRED_BONES, REQUIRED_ANIMATIONS, validate
    nodes = [{"name": name} for name in sorted(REQUIRED_BONES)]
    mesh = {"name": "Mouth", "primitives": [{"attributes": {"JOINTS_0": 0, "WEIGHTS_0": 1},
             "targets": [{} for _ in range(6)]}]}
    meshes = [mesh,
              {"name": "LeftEye", "primitives": [{"attributes": {"JOINTS_0": 0, "WEIGHTS_0": 1}, "targets": [{}]}]},
              {"name": "RightEye", "primitives": [{"attributes": {"JOINTS_0": 0, "WEIGHTS_0": 1}, "targets": [{}]}]}]
    animations = [{"name": name, "channels": [{"sampler": 0, "target": {"node": 0, "path": "rotation"}}],
                   "samplers": [{"input": 0, "output": 1}]} for name in sorted(REQUIRED_ANIMATIONS)]
    doc = {"asset": {"version": "2.0"}, "nodes": nodes, "meshes": meshes,
           "skins": [{"joints": list(range(len(nodes)))}], "animations": animations}
    raw_json = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    raw_json += b" " * ((4 - len(raw_json) % 4) % 4)
    total = 12 + 8 + len(raw_json)
    glb = b"glTF" + struct.pack("<II", 2, total) + struct.pack("<II", len(raw_json), 0x4E4F534A) + raw_json
    path = tmp_path / "complete.glb"
    path.write_bytes(glb)
    result = validate(path)
    assert result["functional_structure"] is True
    assert result["joint_count"] == len(REQUIRED_BONES)
    assert result["skinned_primitives"] == 3


def test_workspace_prefers_functional_avatar_runtime():
    workspace = (ROOT / "jarvis/static/workspace.html").read_text(encoding="utf-8")
    runtime = (ROOT / "jarvis/static/julia_glb_v749.js").read_text(encoding="utf-8")
    assert "julia_glb_v749.js" in workspace
    assert "julia_functional_v749.glb" in runtime
    assert "rigged" in runtime and "AnimationMixer" in runtime
    assert "modelo visual de compatibilidade" in runtime
