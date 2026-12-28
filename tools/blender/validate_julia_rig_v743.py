"""Run inside Blender: blender --background --python validate_julia_rig_v743.py -- --input julia_rigged_v743.glb"""
import bpy, sys, json
from pathlib import Path

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    path=Path(args[args.index('--input')+1]).resolve() if '--input' in args else Path('julia_rigged_v743.glb').resolve()
    if not path.is_file(): raise FileNotFoundError(path)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(path))
    rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if len(rigs)!=1: raise RuntimeError(f'Esperado 1 armature; encontrado {len(rigs)}')
    rig=rigs[0]; skinned=[o for o in meshes if any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
    blendshapes={o.name:[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [] for o in meshes}
    if not skinned: raise RuntimeError('Nenhuma mesh vinculada ao armature.')
    if not any(len(v)>1 for v in blendshapes.values()): raise RuntimeError('Nenhum blendshape importado.')
    report={'file':str(path),'armature':rig.name,'bones':len(rig.data.bones),'meshes':len(meshes),'skinned_meshes':len(skinned),'blendshapes':blendshapes,'validated_in_blender':True}
    print('JULIA_RIG_VALIDATION='+json.dumps(report,ensure_ascii=False))
if __name__=='__main__': main()
