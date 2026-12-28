"""Blender 4.x starter-rig generator for Julia's modular GLB.
Run from Blender's Python console or: blender --background --python this_file.py -- --input model.glb --output julia_rigged.glb
This creates a heuristic starter rig, not a production facial performance rig.
"""
import bpy, sys, math
from mathutils import Vector
from pathlib import Path

def args():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    d={'input':'jarvis/static/assets/julia_starter_v736.glb','output':'julia_rigged_v744.glb'}
    for i,x in enumerate(a[:-1]):
        if x in ('--input','--output'): d[x[2:]]=a[i+1]
    return d

def main():
    opt=args(); src=Path(opt['input']).resolve(); dst=Path(opt['output']).resolve()
    if not src.is_file(): raise FileNotFoundError(src)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(src))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes: raise RuntimeError('GLB não contém meshes.')
    bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
    rig=bpy.context.object; rig.name='Julia_Rig_v743'; rig.data.name='Julia_Skeleton_v743'
    # The bundled character is Y-up (not Z-up); bone coordinates follow the asset.
    eb=rig.data.edit_bones; root=eb[0]; root.name='root'; root.head=(0,-2.08,0); root.tail=(0,-1.78,0)
    specs={
      'pelvis':((0,-0.95,0),(0,-0.68,0),'root'), 'spine':((0,-0.68,0),(0,-0.35,0),'pelvis'),
      'chest':((0,-0.35,0),(0,-0.05,0),'spine'), 'neck':((0,-0.05,0),(0,0.30,0),'chest'),
      'head':((0,0.30,0),(0,1.05,0),'neck'),
      'upper_arm.L':((0.24,-0.12,0),(0.49,-0.40,0),'chest'),'forearm.L':((0.49,-0.40,0),(0.57,-0.78,0),'upper_arm.L'),
      'hand.L':((0.57,-0.78,0),(0.57,-0.94,0),'forearm.L'),
      'upper_arm.R':((-0.24,-0.12,0),(-0.49,-0.40,0),'chest'),'forearm.R':((-0.49,-0.40,0),(-0.57,-0.78,0),'upper_arm.R'),
      'hand.R':((-0.57,-0.78,0),(-0.57,-0.94,0),'forearm.R'),
      'thigh.L':((0.15,-0.86,0),(0.15,-1.35,0),'pelvis'),'shin.L':((0.15,-1.35,0),(0.15,-1.82,0),'thigh.L'),
      'foot.L':((0.15,-1.82,0),(0.15,-2.02,0.22),'shin.L'),
      'thigh.R':((-0.15,-0.86,0),(-0.15,-1.35,0),'pelvis'),'shin.R':((-0.15,-1.35,0),(-0.15,-1.82,0),'thigh.R'),
      'foot.R':((-0.15,-1.82,0),(-0.15,-2.02,0.22),'shin.R')}
    for name,(h,t,parent) in specs.items():
        b=eb.new(name); b.head=h; b.tail=t; b.parent=eb.get(parent); b.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT')
    # Stable modular binding: facial/limb meshes bind to their semantic bone;
    # torso gets a smooth pelvis/spine/chest blend to avoid cross-body nearest-bone artifacts.
    semantic={
      'Torso':('pelvis','spine','chest'),'Neck':('neck',),'Head':('head',),'HairCap':('head',),
      'LeftEye':('head',),'RightEye':('head',),'LeftPupil':('head',),'RightPupil':('head',),'Mouth':('head',),
      'LeftArm':('upper_arm.L','forearm.L'),'RightArm':('upper_arm.R','forearm.R'),
      'LeftLeg':('thigh.L','shin.L'),'RightLeg':('thigh.R','shin.R'),
      'LeftHairLock':('head',),'RightHairLock':('head',)}
    for obj in meshes:
        if len(obj.data.vertices)==0: continue
        names=semantic.get(obj.name,('head',) if 'hair' in obj.name.lower() else ('spine',))
        groups={name:obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name) for name in names}
        for v in obj.data.vertices:
            if len(names)==1: groups[names[0]].add([v.index],1.0,'REPLACE')
            else:
                # Blend across each modular torso/limb segment using normalized local Y.
                y=(v.co.y-obj.bound_box[0][1]) / max(1e-6,(obj.bound_box[6][1]-obj.bound_box[0][1]))
                if len(names)==3:
                    weights=(max(0,1-y*2), max(0,1-abs(y-.5)*2), max(0,(y-.35)*1.55))
                else: weights=(max(0,1-y),max(0,y))
                total=sum(weights) or 1
                for name,w in zip(names,weights):
                    if w>0: groups[name].add([v.index],w/total,'REPLACE')
        mod=obj.modifiers.new('Julia Armature Deform','ARMATURE'); mod.object=rig
        obj.parent=rig
    # Real geometric starter blendshapes on modular facial meshes.
    def add_face_keys(obj, keys):
        if obj.data.shape_keys is None: obj.shape_key_add(name='Basis',from_mix=False)
        basis=obj.data.shape_keys.key_blocks['Basis']
        ys=[v.co.y for v in obj.data.vertices]; xs=[v.co.x for v in obj.data.vertices]
        ymin,ymax=min(ys),max(ys); xmin,xmax=min(xs),max(xs)
        cy=(ymin+ymax)/2; cx=(xmin+xmax)/2
        for key in keys:
            sk=obj.shape_key_add(name=key,from_mix=False)
            for i,v in enumerate(obj.data.vertices):
                co=basis.data[i].co.copy(); nx=(co.x-cx)/max((xmax-xmin)/2,1e-5); ny=(co.y-cy)/max((ymax-ymin)/2,1e-5)
                if key.startswith('blink'):
                    co.y=cy+(co.y-cy)*0.25
                elif key=='smile':
                    co.y += (abs(nx)**1.5)*0.045; co.x += nx*0.012
                elif key=='viseme_A': co.y=cy+(co.y-cy)*1.8
                elif key=='viseme_E': co.x=cx+(co.x-cx)*1.35; co.y=cy+(co.y-cy)*0.75
                elif key=='viseme_O': co.x=cx+(co.x-cx)*0.65; co.y=cy+(co.y-cy)*1.35
                elif key=='viseme_MBP': co.y=cy+(co.y-cy)*0.35
                elif key=='viseme_FV': co.y += 0.015*(1-abs(nx))
                sk.data[i].co=co
    for obj in meshes:
        if obj.name in {'LeftEye','RightEye'}: add_face_keys(obj,['blink_L' if obj.name=='LeftEye' else 'blink_R'])
        elif obj.name=='Mouth': add_face_keys(obj,['smile','viseme_A','viseme_E','viseme_O','viseme_MBP','viseme_FV'])
    # Body actions are exported as glTF animation clips.
    def make_action(name, tracks):
        rig.animation_data_create(); action=bpy.data.actions.new(name); rig.animation_data.action=action
        for bone_name, poses in tracks.items():
            pb=rig.pose.bones.get(bone_name)
            if not pb: continue
            pb.rotation_mode='XYZ'
            for frame,rot in poses:
                pb.rotation_euler=rot; pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=bone_name)
        for curve in action.fcurves:
            for key in curve.keyframe_points: key.interpolation='BEZIER'
        track=rig.animation_data.nla_tracks.new(); track.name=name; track.strips.new(name,1,action)
        rig.animation_data.action=None
        return action
    make_action('Julia_Idle_Breathing_v744',{'spine':[(1,(0,0,0)),(24,(0.025,0,0)),(48,(0,0,0))],'chest':[(1,(0,0,0)),(24,(-0.02,0,0)),(48,(0,0,0))]})
    make_action('Julia_Greeting_Wave_v744',{'upper_arm.R':[(1,(0,0,0)),(12,(0,0,-0.55)),(24,(0,0,-0.25)),(36,(0,0,-0.55)),(48,(0,0,0))],'forearm.R':[(1,(0,0,0)),(12,(0,0,-0.25)),(24,(0,0,0.35)),(36,(0,0,-0.25)),(48,(0,0,0))]})
    for obj in meshes:
        if obj.data.shape_keys and 'smile' in obj.data.shape_keys.key_blocks:
            keys=obj.data.shape_keys; keys.animation_data_create(); action=bpy.data.actions.new('Julia_Facial_Smile_v744'); keys.animation_data.action=action
            shape=keys.key_blocks['smile']
            for frame,value in [(1,0.0),(12,0.85),(36,0.85),(48,0.0)]: shape.value=value; shape.keyframe_insert(data_path='value',frame=frame,group=obj.name+'.face')
            track=keys.animation_data.nla_tracks.new(); track.name='Julia_Facial_Smile_v744'; track.strips.new('Julia_Facial_Smile_v744',1,action); keys.animation_data.action=None
    bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=48
    rig['rig_status']='heuristic_starter_skeleton_with_animations_v744'
    rig['body_actions']='Julia_Idle_Breathing_v744;Julia_Greeting_Wave_v744'
    rig['facial_actions']='Julia_Facial_Smile_v744_if_mouth_shape_key_exists'
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active=rig
    dst.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',use_selection=False,export_animations=True,morph=True,skins=True)
    print('EXPORTED',dst)
if __name__=='__main__': main()
