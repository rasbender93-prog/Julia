"""Strict structural validation for Julia's skinned, animated glTF 2.0 GLB."""
import json
import struct
import sys
from pathlib import Path

REQUIRED_BONES = {
    "root", "pelvis", "spine", "chest", "neck", "head",
    "upper_arm.L", "forearm.L", "hand.L", "upper_arm.R", "forearm.R", "hand.R",
    "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R",
}
REQUIRED_ANIMATIONS = {"Julia_Idle_Breathing_v749", "Julia_Greeting_Wave_v749", "Julia_Facial_Smile_v749"}


def read_glb(path):
    raw = Path(path).read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        raise ValueError("GLB magic/header inválido")
    version, total = struct.unpack_from("<II", raw, 4)
    if version != 2 or total != len(raw):
        raise ValueError("Versão/tamanho GLB inválido")
    offset, chunks = 12, []
    while offset < len(raw):
        if offset + 8 > len(raw):
            raise ValueError("Chunk GLB truncado")
        size, kind = struct.unpack_from("<II", raw, offset)
        offset += 8
        if offset + size > len(raw):
            raise ValueError("Tamanho de chunk GLB inválido")
        chunks.append((kind, raw[offset:offset+size]))
        offset += size
    json_chunks = [data for kind, data in chunks if kind == 0x4E4F534A]
    if not json_chunks:
        raise ValueError("Chunk JSON ausente")
    return json.loads(json_chunks[0].decode("utf-8").rstrip(" \x00")), chunks


def validate(path):
    doc, _ = read_glb(path)
    meshes = doc.get("meshes", [])
    nodes = doc.get("nodes", [])
    skins = doc.get("skins", [])
    animations = doc.get("animations", [])
    if not meshes or not nodes or not skins:
        raise ValueError("Avatar precisa conter meshes, nodes e skin")
    joint_names = {nodes[i].get("name") for skin in skins for i in skin.get("joints", []) if i < len(nodes)}
    missing_bones = sorted(REQUIRED_BONES - joint_names)
    if missing_bones:
        raise ValueError(f"Juntas ausentes: {missing_bones}")
    skinned_primitives = 0
    for mesh in meshes:
        for primitive in mesh.get("primitives", []):
            attrs = primitive.get("attributes", {})
            if "JOINTS_0" not in attrs or "WEIGHTS_0" not in attrs:
                raise ValueError(f"Mesh/primitiva sem JOINTS_0 e WEIGHTS_0: {mesh.get('name')}")
            skinned_primitives += 1
    if not skinned_primitives:
        raise ValueError("Nenhuma primitiva efetivamente ligada ao esqueleto")
    anim_names = {a.get("name", "") for a in animations}
    missing_anims = sorted(REQUIRED_ANIMATIONS - anim_names)
    if missing_anims:
        raise ValueError(f"Clipes de animação ausentes: {missing_anims}")
    if any(not a.get("channels") or not a.get("samplers") for a in animations):
        raise ValueError("Há animação sem canais ou samplers")
    morphs = {m.get("name", ""): sum(len(p.get("targets", [])) for p in m.get("primitives", [])) for m in meshes}
    if morphs.get("Mouth", 0) < 6 or morphs.get("LeftEye", 0) < 1 or morphs.get("RightEye", 0) < 1:
        raise ValueError(f"Morph targets faciais incompletos: {morphs}")
    return {
        "glb_v2": True,
        "meshes": len(meshes),
        "nodes": len(nodes),
        "skins": len(skins),
        "joint_count": len(joint_names),
        "skinned_primitives": skinned_primitives,
        "animations": sorted(anim_names),
        "morph_targets_by_mesh": morphs,
        "functional_structure": True,
    }

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)

    print(json.dumps(
        validate(args.input),
        ensure_ascii=False,
        indent=2
    ))
