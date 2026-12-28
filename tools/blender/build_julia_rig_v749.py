"""Build a Y-up source GLB into a Z-up Blender rig and export a skinned animated GLB.

Run: blender --background --python tools/blender/build_julia_rig_v749.py -- \
  --input jarvis/static/assets/julia_starter_v736.glb \
  --output jarvis/static/assets/julia_functional_v749.glb

The source is modular geometry. This creates a semantic starter skeleton, normalized
vertex groups, facial morph targets, and named animation clips. It is not motion-capture
quality; inspect the exported file in a glTF viewer before production use.
"""
from __future__ import annotations
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="jarvis/static/assets/julia_starter_v736.glb")
    parser.add_argument("--output", default="jarvis/static/assets/julia_functional_v749.glb")
    return parser.parse_args(argv)


def bounds_world(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return (Vector(tuple(min(p[i] for p in pts) for i in range(3))),
            Vector(tuple(max(p[i] for p in pts) for i in range(3))))


def main():
    args = parse_args()
    src, dst = Path(args.input).resolve(), Path(args.output).resolve()
    if not src.is_file():
        raise FileNotFoundError(src)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(src))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("GLB de origem não contém meshes.")

    # glTF source is Y-up. Apply importer axis conversion to mesh geometry so rig
    # coordinates and all subsequent weight calculations share Blender's Z-up frame.
    for obj in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        obj.select_set(False)

    by_name = {o.name: o for o in meshes}
    required = {"Torso", "Head", "Neck", "LeftArm", "RightArm", "LeftLeg", "RightLeg", "LeftEye", "RightEye", "Mouth"}
    missing = required - set(by_name)
    if missing:
        raise RuntimeError(f"Meshes semânticos ausentes: {sorted(missing)}")

    all_bounds = [bounds_world(o) for o in meshes]
    z_min = min(b[0].z for b in all_bounds)
    z_max = max(b[1].z for b in all_bounds)
    height = z_max - z_min
    if height < 1.0:
        raise RuntimeError(f"Escala/altura inesperada após conversão de eixo: {height:.3f}")

    def center(name):
        lo, hi = bounds_world(by_name[name])
        return (lo + hi) * 0.5

    torso_lo, torso_hi = bounds_world(by_name["Torso"])
    head_lo, head_hi = bounds_world(by_name["Head"])
    neck_c = center("Neck")
    torso_c = center("Torso")
    head_c = center("Head")
    pelvis_z = torso_lo.z + (torso_hi.z - torso_lo.z) * 0.18
    spine_z = torso_lo.z + (torso_hi.z - torso_lo.z) * 0.48
    chest_z = torso_lo.z + (torso_hi.z - torso_lo.z) * 0.82
    shoulder_z = chest_z + 0.06 * height
    hip_z = pelvis_z - 0.04 * height
    arm_centers = {s: center(f"{s}Arm") for s in ("Left", "Right")}
    leg_centers = {s: center(f"{s}Leg") for s in ("Left", "Right")}

    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    rig = bpy.context.object
    rig.name = "Julia_Rig_v749"
    rig.data.name = "Julia_Skeleton_v749"
    eb = rig.data.edit_bones
    root = eb[0]
    root.name = "root"
    root.head = (0, 0, z_min)
    root.tail = (0, 0, z_min + 0.12 * height)

    def bone(name, head, tail, parent):
        b = eb.new(name)
        b.head, b.tail = head, tail
        b.parent = eb.get(parent)
        b.use_connect = False
        return b

    bone("pelvis", (torso_c.x, torso_c.y, hip_z), (torso_c.x, torso_c.y, pelvis_z), "root")
    bone("spine", (torso_c.x, torso_c.y, pelvis_z), (torso_c.x, torso_c.y, spine_z), "pelvis")
    bone("chest", (torso_c.x, torso_c.y, spine_z), (torso_c.x, torso_c.y, chest_z), "spine")
    bone("neck", (neck_c.x, neck_c.y, chest_z), (neck_c.x, neck_c.y, neck_c.z), "chest")
    bone("head", (head_c.x, head_c.y, neck_c.z), (head_c.x, head_c.y, head_hi.z), "neck")

    side_data = {}
    for side, suffix, sign in (("Left", "L", -1), ("Right", "R", 1)):
        ac = arm_centers[side]
        ab = bounds_world(by_name[f"{side}Arm"])
        shoulder = (ac.x * 0.72 + torso_c.x * 0.28, ac.y, shoulder_z)
        elbow = (ac.x, ac.y, (ab[0].z + ab[1].z) * 0.52)
        wrist = (ac.x, ac.y, ab[0].z + (ab[1].z - ab[0].z) * 0.12)
        hand_end = (ac.x, ac.y, ab[0].z)
        bone(f"upper_arm.{suffix}", shoulder, elbow, "chest")
        bone(f"forearm.{suffix}", elbow, wrist, f"upper_arm.{suffix}")
        bone(f"hand.{suffix}", wrist, hand_end, f"forearm.{suffix}")

        lc = leg_centers[side]
        lb = bounds_world(by_name[f"{side}Leg"])
        hip = (lc.x, lc.y, pelvis_z - 0.015 * height)
        knee = (lc.x, lc.y, lb[0].z + (lb[1].z - lb[0].z) * 0.48)
        ankle = (lc.x, lc.y, lb[0].z + 0.08 * (lb[1].z - lb[0].z))
        foot = (lc.x, lc.y + 0.10 * height, lb[0].z)
        bone(f"thigh.{suffix}", hip, knee, "pelvis")
        bone(f"shin.{suffix}", knee, ankle, f"thigh.{suffix}")
        bone(f"foot.{suffix}", ankle, foot, f"shin.{suffix}")
        side_data[side] = (suffix, ab, lb)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Bind modular body pieces to semantic bones; torso and long limbs blend along Z.
    rigid_map = {
        "Neck": "neck", "Head": "head", "HairCap": "head",
        "LeftEye": "head", "RightEye": "head", "LeftPupil": "head", "RightPupil": "head",
        "Mouth": "head", "LeftHairLock": "head", "RightHairLock": "head",
    }
    for obj in meshes:
        if not obj.data.vertices:
            continue
        if obj.name == "Torso":
            names = ("pelvis", "spine", "chest")
        elif obj.name in ("LeftArm", "RightArm"):
            suf = "L" if obj.name.startswith("Left") else "R"
            names = (f"upper_arm.{suf}", f"forearm.{suf}", f"hand.{suf}")
        elif obj.name in ("LeftLeg", "RightLeg"):
            suf = "L" if obj.name.startswith("Left") else "R"
            names = (f"thigh.{suf}", f"shin.{suf}", f"foot.{suf}")
        else:
            names = (rigid_map.get(obj.name, "spine"),)
        groups = {n: (obj.vertex_groups.get(n) or obj.vertex_groups.new(name=n)) for n in names}
        zs = [v.co.z for v in obj.data.vertices]
        lo, hi = min(zs), max(zs)
        span = max(hi - lo, 1e-5)
        for v in obj.data.vertices:
            t = max(0.0, min(1.0, (v.co.z - lo) / span))
            if len(names) == 1:
                weights = (1.0,)
            elif len(names) == 2:
                weights = (1.0 - t, t)
            else:
                # Smooth triangular partition with no zero-total vertices.
                weights = (max(0.0, 1.0 - 2.0*t), max(0.0, 1.0 - abs(2.0*t - 1.0)), max(0.0, 2.0*t - 1.0))
                total = sum(weights) or 1.0
                weights = tuple(w / total for w in weights)
            for n, w in zip(names, weights):
                if w > 1e-6:
                    groups[n].add([v.index], float(w), "REPLACE")
        mod = obj.modifiers.new("Julia_Skin_v749", "ARMATURE")
        mod.object = rig
        obj.parent = rig

    def face_keys(obj, keys):
        if obj.data.shape_keys is None:
            obj.shape_key_add(name="Basis", from_mix=False)
        basis = obj.data.shape_keys.key_blocks["Basis"]
        coords = [v.co.copy() for v in basis.data]
        xs, zs = [p.x for p in coords], [p.z for p in coords]
        cx, cz = (min(xs)+max(xs))*0.5, (min(zs)+max(zs))*0.5
        rx, rz = max((max(xs)-min(xs))*0.5, 1e-5), max((max(zs)-min(zs))*0.5, 1e-5)
        for key in keys:
            sk = obj.shape_key_add(name=key, from_mix=False)
            for i, p in enumerate(coords):
                nx, nz = (p.x-cx)/rx, (p.z-cz)/rz
                q = p.copy()
                if key.startswith("blink"):
                    q.z = cz + (p.z-cz) * 0.12
                elif key == "smile":
                    q.z += (abs(nx)**1.5) * 0.035 * height
                    q.x += nx * 0.008 * height
                elif key == "viseme_A": q.z = cz + (p.z-cz) * 1.8
                elif key == "viseme_E": q.x = cx + (p.x-cx) * 1.3; q.z = cz + (p.z-cz) * 0.8
                elif key == "viseme_O": q.x = cx + (p.x-cx) * 0.65; q.z = cz + (p.z-cz) * 1.35
                elif key == "viseme_MBP": q.z = cz + (p.z-cz) * 0.35
                elif key == "viseme_FV": q.z += 0.012 * height * (1.0-abs(nx))
                sk.data[i].co = q
        return obj.data.shape_keys

    face_keys(by_name["LeftEye"], ["blink_L"])
    face_keys(by_name["RightEye"], ["blink_R"])
    mouth_keys = face_keys(by_name["Mouth"], ["smile", "viseme_A", "viseme_E", "viseme_O", "viseme_MBP", "viseme_FV"])

    def add_rig_action(name, tracks):
        rig.animation_data_create()
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        for bone_name, poses in tracks.items():
            pb = rig.pose.bones[bone_name]
            pb.rotation_mode = "XYZ"
            for frame, rotation in poses:
                pb.rotation_euler = rotation
                pb.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
        for fc in getattr(action, "fcurves", []):
            for point in fc.keyframe_points:
                point.interpolation = "BEZIER"
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)
        rig.animation_data.action = None

    add_rig_action("Julia_Idle_Breathing_v749", {
        "spine": [(1,(0,0,0)),(24,(0.025,0,0)),(48,(0,0,0))],
        "chest": [(1,(0,0,0)),(24,(-0.02,0,0)),(48,(0,0,0))],
    })
    add_rig_action("Julia_Greeting_Wave_v749", {
        "upper_arm.R": [(1,(0,0,0)),(12,(0,0,-0.65)),(24,(0,0,-0.3)),(36,(0,0,-0.65)),(48,(0,0,0))],
        "forearm.R": [(1,(0,0,0)),(12,(0,0,-0.25)),(24,(0,0,0.4)),(36,(0,0,-0.25)),(48,(0,0,0))],
    })
    mouth_keys.animation_data_create()
    smile_action = bpy.data.actions.new("Julia_Facial_Smile_v749")
    mouth_keys.animation_data.action = smile_action
    smile = mouth_keys.key_blocks["smile"]
    for frame, value in ((1,0.0),(12,0.85),(36,0.85),(48,0.0)):
        smile.value = value
        smile.keyframe_insert(data_path="value", frame=frame, group="Julia_Face")
    face_track = mouth_keys.animation_data.nla_tracks.new()
    face_track.name = "Julia_Facial_Smile_v749"
    face_track.strips.new("Julia_Facial_Smile_v749", 1, smile_action)
    mouth_keys.animation_data.action = None

    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 48
    rig["rig_status"] = "skinned_semantic_rig_with_facial_morphs_and_actions_v749"
    rig["coordinate_conversion"] = "glTF_Y_up_to_Blender_Z_up_applied"
    rig["body_actions"] = "Julia_Idle_Breathing_v749;Julia_Greeting_Wave_v749"
    rig["facial_actions"] = "Julia_Facial_Smile_v749"
    dst.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format="GLB", export_animations=True,
                              export_skins=True, export_morph=True, export_apply=True)
    print(f"EXPORTED {dst}")


if __name__ == "__main__":
    main()
