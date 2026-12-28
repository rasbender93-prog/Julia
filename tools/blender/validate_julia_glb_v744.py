"""Structural GLB 2.0 validation; complements the Blender re-import validator."""
import json, struct, sys
from pathlib import Path
def validate(path):
    raw=Path(path).read_bytes()
    if len(raw)<20 or raw[:4]!=b'glTF': raise ValueError('GLB magic/header inválido')
    version,total=struct.unpack_from('<II',raw,4)
    if version!=2 or total!=len(raw): raise ValueError('Versão/tamanho GLB inválido')
    size,kind=struct.unpack_from('<II',raw,12)
    if kind!=0x4E4F534A: raise ValueError('Chunk JSON ausente')
    doc=json.loads(raw[20:20+size].decode('utf-8').rstrip(' \x00'))
    meshes=doc.get('meshes',[]); skins=doc.get('skins',[]); anims=doc.get('animations',[])
    morph=sum(len(prim.get('targets',[])) for mesh in meshes for prim in mesh.get('primitives',[]))
    report={'glb_v2':True,'meshes':len(meshes),'skins':len(skins),'animations':len(anims),'morph_targets':morph,'animation_names':[a.get('name','') for a in anims]}
    if not meshes or not skins or not anims or not morph: raise ValueError('GLB precisa conter meshes, skins, animações e morph targets')
    return report
if __name__=='__main__': print(json.dumps(validate(sys.argv[1]),ensure_ascii=False))
