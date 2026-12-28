"""Native, renderer-neutral parametric 3D scene builder for JARVIS.

This module creates validated scene manifests. It does not claim to render meshes
or invoke optional third-party applications.
"""
from __future__ import annotations
from typing import Any
import re

_ALLOWED_GEOMETRIES = {"box", "sphere", "cylinder", "cone", "torus"}
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _vector(value: Any, label: str, *, positive: bool = False) -> list[float]:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{label} deve conter exatamente três números.")
    result = []
    for item in value:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValueError(f"{label} deve conter apenas números.")
        number = float(item)
        if abs(number) > 10000:
            raise ValueError(f"{label} excede o limite de coordenadas/dimensões.")
        if positive and number <= 0:
            raise ValueError(f"{label} deve conter valores positivos.")
        result.append(round(number, 5))
    return result


def build_scene(title: str, objects: list[dict], units: str = "m", description: str = "") -> dict:
    title = str(title).strip()
    if len(title) < 3 or len(title) > 160:
        raise ValueError("O título deve ter entre 3 e 160 caracteres.")
    if units not in {"m", "cm", "mm"}:
        raise ValueError("Unidade deve ser m, cm ou mm.")
    if not isinstance(objects, list) or not 1 <= len(objects) <= 100:
        raise ValueError("A cena deve conter de 1 a 100 objetos.")
    normalized = []
    ids = set()
    for index, item in enumerate(objects):
        if not isinstance(item, dict):
            raise ValueError(f"Objeto {index + 1} deve ser um objeto JSON.")
        oid = str(item.get("id", f"part-{index + 1}")).strip()
        name = str(item.get("name", oid)).strip()
        geometry = str(item.get("geometry", "box")).lower()
        if not oid or len(oid) > 64 or oid in ids:
            raise ValueError("IDs de objetos devem ser únicos e ter até 64 caracteres.")
        if geometry not in _ALLOWED_GEOMETRIES:
            raise ValueError(f"Geometria não suportada: {geometry}.")
        ids.add(oid)
        dimensions = _vector(item.get("dimensions", [1, 1, 1]), f"dimensions de {oid}", positive=True)
        position = _vector(item.get("position", [0, 0, 0]), f"position de {oid}")
        rotation = _vector(item.get("rotation", [0, 0, 0]), f"rotation de {oid}")
        color = str(item.get("color", "#8aa4bd"))
        if not _HEX.fullmatch(color):
            raise ValueError(f"Cor de {oid} deve estar no formato hexadecimal #RRGGBB.")
        normalized.append({
            "id": oid, "name": name[:120], "geometry": geometry,
            "dimensions": dimensions, "position": position, "rotation": rotation,
            "material": {"color": color.lower(), "roughness": 0.65, "metalness": 0.05},
        })
    return {
        "schema": "jarvis.scene.v1", "title": title, "description": description[:1000],
        "units": units, "coordinate_system": "right-handed-y-up",
        "renderer_target": "threejs", "objects": normalized,
        "object_count": len(normalized),
        "validation": {"passed": True, "checks": ["unique_ids", "supported_geometry", "positive_dimensions", "bounded_coordinates", "valid_colors"]},
        "limitations": ["Manifesto paramétrico; não é ainda um arquivo GLB/FBX.", "Não substitui validação estrutural, tolerâncias ou análise de engenharia."],
    }


def capabilities() -> dict:
    return {"native_scene_manifest": True, "renderer_target": "threejs", "supported_primitives": sorted(_ALLOWED_GEOMETRIES),
            "max_objects_per_scene": 100, "units": ["m", "cm", "mm"],
            "export_formats": ["json", "glb"], "external_renderers": {"threejs": "glTF 2.0 export available; interactive viewer pending", "blender": "optional; not invoked", "img2threejs": "optional; not invoked", "triposplat": "separate adapter; not invoked"}}

# JARVIS 4.9: native glTF 2.0 binary export using only the Python standard library.
import json
import math
import struct


def _mesh_geometry(kind: str, dims: list[float], segments: int = 24) -> tuple[list[tuple[float, float, float]], list[int]]:
    """Return centered triangle mesh vertices/indices in scene units."""
    x, y, z = (v / 2.0 for v in dims)
    vertices: list[tuple[float, float, float]] = []
    faces: list[int] = []
    if kind == "box":
        vertices = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        faces = [0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5]
    elif kind == "sphere":
        rings, slices = 12, segments
        for r in range(rings + 1):
            phi = math.pi * r / rings
            for s in range(slices + 1):
                theta = 2 * math.pi * s / slices
                vertices.append((x * math.sin(phi) * math.cos(theta), y * math.cos(phi), z * math.sin(phi) * math.sin(theta)))
        for r in range(rings):
            for s in range(slices):
                a = r*(slices+1)+s; b=a+slices+1
                faces.extend((a,b,a+1,a+1,b,b+1))
    elif kind in {"cylinder", "cone"}:
        for yy in (-y, y):
            for s in range(segments):
                t=2*math.pi*s/segments
                vertices.append((x*math.cos(t), yy, z*math.sin(t)))
        if kind == "cone":
            vertices.append((0.0,y,0.0))
        for s in range(segments):
            n=(s+1)%segments
            faces.extend((s,n,segments+n,s,segments+n,segments+s))
            if kind == "cone": faces.extend((segments+s,segments+n,2*segments))
            else: faces.extend((0,n,s,segments,segments+s,segments+n))
    elif kind == "torus":
        major = min(x, z) * 0.68
        tube_x=max(0.001,x-major); tube_y=max(0.001,min(y,tube_x)); tube_z=max(0.001,z-major)
        rings, sides = segments, 10
        for i in range(rings):
            u=2*math.pi*i/rings
            for j in range(sides):
                v=2*math.pi*j/sides
                vertices.append(((major+tube_x*math.cos(v))*math.cos(u), tube_y*math.sin(v), (major+tube_z*math.cos(v))*math.sin(u)))
        for i in range(rings):
            for j in range(sides):
                a=i*sides+j; b=((i+1)%rings)*sides+j; c=((i+1)%rings)*sides+(j+1)%sides; d=i*sides+(j+1)%sides
                faces.extend((a,b,d,b,c,d))
    return vertices, faces


def _quaternion_xyz(degrees: list[float]) -> list[float]:
    rx, ry, rz = (math.radians(v) / 2 for v in degrees)
    cx,sx=math.cos(rx),math.sin(rx); cy,sy=math.cos(ry),math.sin(ry); cz,sz=math.cos(rz),math.sin(rz)
    return [sx*cy*cz-cx*sy*sz, cx*sy*cz+sx*cy*sz, cx*cy*sz-sx*sy*cz, cx*cy*cz+sx*sy*sz]


def export_glb(scene: dict) -> bytes:
    """Serialize a validated scene as a glTF 2.0 GLB without external dependencies."""
    if not isinstance(scene, dict) or scene.get("schema") != "jarvis.scene.v1" or not scene.get("validation", {}).get("passed"):
        raise ValueError("É necessário fornecer uma cena JARVIS validada.")
    factor = {"m": 1.0, "cm": 0.01, "mm": 0.001}[scene["units"]]
    binary=bytearray(); views=[]; accessors=[]; meshes=[]; nodes=[]; materials=[]
    for index, obj in enumerate(scene["objects"]):
        verts, indices = _mesh_geometry(obj["geometry"], obj["dimensions"])
        verts_m=[(a*factor,b*factor,c*factor) for a,b,c in verts]
        start=(len(binary)+3)&~3; binary.extend(b"\0"*(start-len(binary)))
        pos_blob=b"".join(struct.pack("<3f",*v) for v in verts_m); binary.extend(pos_blob)
        pos_view=len(views); views.append({"buffer":0,"byteOffset":start,"byteLength":len(pos_blob),"target":34962})
        mins=[min(v[k] for v in verts_m) for k in range(3)]; maxs=[max(v[k] for v in verts_m) for k in range(3)]
        pos_accessor=len(accessors); accessors.append({"bufferView":pos_view,"componentType":5126,"count":len(verts_m),"type":"VEC3","min":mins,"max":maxs})
        start=(len(binary)+3)&~3; binary.extend(b"\0"*(start-len(binary)))
        index_blob=struct.pack("<"+"I"*len(indices),*indices); binary.extend(index_blob)
        idx_view=len(views); views.append({"buffer":0,"byteOffset":start,"byteLength":len(index_blob),"target":34963})
        idx_accessor=len(accessors); accessors.append({"bufferView":idx_view,"componentType":5125,"count":len(indices),"type":"SCALAR"})
        color=obj["material"]["color"]
        rgba=[int(color[i:i+2],16)/255 for i in (1,3,5)]+[1.0]
        materials.append({"name":obj["name"],"pbrMetallicRoughness":{"baseColorFactor":rgba,"metallicFactor":obj["material"].get("metalness",0.05),"roughnessFactor":obj["material"].get("roughness",0.65)}})
        meshes.append({"name":obj["name"],"primitives":[{"attributes":{"POSITION":pos_accessor},"indices":idx_accessor,"material":index,"mode":4}]})
        nodes.append({"name":obj["name"],"mesh":index,"translation":[v*factor for v in obj["position"]],"rotation":_quaternion_xyz(obj["rotation"])})
    while len(binary)%4: binary.append(0)
    doc={"asset":{"version":"2.0","generator":"JARVIS 4.9 Engineering Lab"},"scene":0,"scenes":[{"nodes":list(range(len(nodes)))}],"nodes":nodes,"meshes":meshes,"materials":materials,"buffers":[{"byteLength":len(binary)}],"bufferViews":views,"accessors":accessors}
    json_chunk=json.dumps(doc,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    while len(json_chunk)%4: json_chunk+=b" "
    total=12+8+len(json_chunk)+8+len(binary)
    return struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(json_chunk),b"JSON")+json_chunk+struct.pack("<I4s",len(binary),b"BIN\0")+bytes(binary)
