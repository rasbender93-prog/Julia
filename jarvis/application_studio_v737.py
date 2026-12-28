"""JARVIS 7.37 — advanced FreeCAD review, Julia rig pipeline and engineering orchestration.
All CAD macros are generated for explicit manual execution; no arbitrary code execution.
"""
from __future__ import annotations
import json, re, shutil, subprocess, platform
from pathlib import Path
from datetime import datetime, timezone
from .application_studio_v736 import _workspace, _inside, _write_unique, _safe_num, add_operational_event, get_operational_task


def prepare_cad_review(confirmed: bool) -> dict:
    if not confirmed: return {"approval_required": True}
    folder=_workspace()/"Julia_CAD_Output"; folder.mkdir(exist_ok=True)
    macro=_write_unique(folder,"Julia_CAD_Review737",".FCMacro")
    report=macro.with_suffix('.json')
    # The macro records object tree, feature history, sketch constraints and exports a neutral mesh for visual review.
    code='''import FreeCAD as App, json, os
from FreeCAD import Vector
D=App.ActiveDocument
if D is None: raise RuntimeError('Nenhum documento ativo')
objects=[]
for o in D.Objects:
    row={'name':o.Name,'label':o.Label,'type':o.TypeId,'state':str(getattr(o,'State',[])),'visibility':None,'properties':{},'parents':[],'children':[],'constraints':[]}
    try: row['visibility']=bool(o.ViewObject.Visibility)
    except: pass
    for p in o.PropertiesList:
        try:
            v=getattr(o,p)
            if isinstance(v,(str,int,float,bool)) or v is None: row['properties'][p]=v
            elif hasattr(v,'Value') and isinstance(v.Value,(int,float)): row['properties'][p]=v.Value
        except: pass
    try: row['parents']=[x.Name for x in o.InList]
    except: pass
    try: row['children']=[x.Name for x in o.Group]
    except: pass
    if o.TypeId=='Sketcher::SketchObject':
        try:
            for i,c in enumerate(o.Constraints):
                driving=getattr(c,'isDriving',True)
                if callable(driving): driving=driving()
                row['constraints'].append({'index':i,'type':c.Type,'name':c.Name,'value':c.Value if c.Type in ('Distance','DistanceX','DistanceY','Radius','Diameter','Angle') else None,'driving':bool(driving)})
        except Exception as e: row['constraint_error']=str(e)
    objects.append(row)
report={'document':D.Name,'label':D.Label,'file':D.FileName,'created_utc':__import__('datetime').datetime.utcnow().isoformat()+'Z','objects':objects}
with open(REPORT,'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2,default=str)
# Export visible, shape-bearing objects to STL for an independent visual preview; no document edits.
shapes=[]
for o in D.Objects:
    try:
        if o.ViewObject.Visibility and not o.Shape.isNull(): shapes.append(o)
    except: pass
if shapes:
    import Part
    Part.export(shapes, MESH)
'''.replace('REPORT',repr(str(report))).replace('MESH',repr(str(macro.with_suffix('.stl'))))
    macro.write_text(code,encoding='utf-8')
    return {"prepared":True,"macro":str(macro),"report":str(report),"mesh_preview":str(macro.with_suffix('.stl')),"scope":"árvore, relações pai/filho, propriedades simples, estado, histórico por dependências, restrições de sketches e exportação STL somente leitura","manual_execution":True}


def prepare_constrained_sketch(kind:str, dimensions:dict, confirmed:bool)->dict:
    if not confirmed: return {"approval_required":True}
    if kind not in {'rectangle','circle'}: raise ValueError('Tipo de sketch não permitido.')
    if not isinstance(dimensions,dict): raise ValueError('Dimensões inválidas.')
    folder=_workspace()/"Julia_CAD_Output"; folder.mkdir(exist_ok=True)
    macro=_write_unique(folder,'Julia_Constrained_Sketch737','.FCMacro')
    if kind=='rectangle':
        w=_safe_num(dimensions.get('width'),'width'); h=_safe_num(dimensions.get('height'),'height')
        # Closed profile with horizontal/vertical/coincident constraints and dimensional driving constraints.
        code=f'''import FreeCAD as App, Part, Sketcher
D=App.ActiveDocument or App.newDocument('Julia_Constrained_Sketch')
S=D.addObject('Sketcher::SketchObject','Julia_Constrained_Rectangle')
p=[App.Vector(0,0,0),App.Vector({w},0,0),App.Vector({w},{h},0),App.Vector(0,{h},0)]
for i in range(4): S.addGeometry(Part.LineSegment(p[i],p[(i+1)%4]),False)
for i in range(4): S.addConstraint(Sketcher.Constraint('Coincident',i,2,(i+1)%4,1))
for i in (0,2): S.addConstraint(Sketcher.Constraint('Horizontal',i))
for i in (1,3): S.addConstraint(Sketcher.Constraint('Vertical',i))
S.addConstraint(Sketcher.Constraint('Distance',0,{w}))
S.addConstraint(Sketcher.Constraint('Distance',1,{h}))
D.recompute()
Gui.activeDocument().activeView().viewAxonometric(); Gui.activeDocument().activeView().fitAll()
'''
    else:
        r=_safe_num(dimensions.get('radius'),'radius')
        code=f'''import FreeCAD as App, Part, Sketcher
D=App.ActiveDocument or App.newDocument('Julia_Constrained_Sketch')
S=D.addObject('Sketcher::SketchObject','Julia_Constrained_Circle')
S.addGeometry(Part.Circle(App.Vector(0,0,0),App.Vector(0,0,1),{r}),False)
S.addConstraint(Sketcher.Constraint('Radius',0,{r}))
D.recompute(); Gui.activeDocument().activeView().fitAll()
'''
    macro.write_text(code,encoding='utf-8')
    return {"prepared":True,"macro":str(macro),"kind":kind,"dimensions":dimensions,"constraints":"coincidência, horizontalidade, verticalidade e cotas dimensionais" if kind=='rectangle' else "cota radial","manual_execution":True,"auto_save":False}


def prepare_julia_blender_rig(confirmed:bool)->dict:
    if not confirmed: return {"approval_required":True}
    folder=_workspace()/"Julia_Character"; folder.mkdir(exist_ok=True)
    script=folder/'build_julia_rig_737.py'
    # Blender background script: builds a clean rig-ready humanoid proxy with weighted mesh,
    # facial shape keys, named controls and phoneme visemes. This is a generator, not a claimed exported asset.
    code=r'''"""Run with Blender 4.x: blender --background --python build_julia_rig_737.py"""
import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
# Create UV-sphere body parts as separate meshes, join into a single deforming mesh.
def ellipsoid(name, loc, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in o.data.polygons: p.use_smooth=True
    return o
parts=[ellipsoid('torso',(0,0,1.45),(.42,.25,.62)),ellipsoid('head',(0,0,2.35),(.34,.30,.42)),
 ellipsoid('upper_arm.L',(-.52,0,1.72),(.15,.15,.43)),ellipsoid('upper_arm.R',(.52,0,1.72),(.15,.15,.43)),
 ellipsoid('forearm.L',(-.62,0,1.18),(.12,.12,.38)),ellipsoid('forearm.R',(.62,0,1.18),(.12,.12,.38)),
 ellipsoid('thigh.L',(-.19,0,.62),(.18,.18,.48)),ellipsoid('thigh.R',(.19,0,.62),(.18,.18,.48)),
 ellipsoid('shin.L',(-.19,0,.12),(.14,.14,.42)),ellipsoid('shin.R',(.19,0,.12),(.14,.14,.42)),
 ellipsoid('eye.L',(-.11,-.315,2.43),(.045,.025,.035)),ellipsoid('eye.R',(.11,-.315,2.43),(.045,.025,.035)),ellipsoid('mouth',(0,-.316,2.27),(.075,.018,.018))]
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); mesh=bpy.context.object; mesh.name='Julia_DeformableMesh'
mesh.location=(0,0,0); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Face surface and facial blendshape keys.
face=ellipsoid('Julia_Face',(0,-.255,2.35),(.235,.065,.245))
# Join face into body mesh before shape keys.
mesh.select_set(True); face.select_set(True); bpy.context.view_layer.objects.active=mesh; bpy.ops.object.join(); mesh=bpy.context.object
mesh.shape_key_add(name='Basis')
for key in ['Smile','Blink_L','Blink_R','Mouth_A','Mouth_E','Mouth_O','Mouth_MBP','Brow_Up','Brow_Frown']:
    mesh.shape_key_add(name=key)
# Apply small, explicit facial deformations to the shape-key coordinates.
keys=mesh.data.shape_keys.key_blocks
for v in mesh.data.vertices:
    x,y,z=v.co
    if y < -.28 and 2.39 < z < 2.47:
        if x < 0: keys['Blink_L'].data[v.index].co.z -= .018
        else: keys['Blink_R'].data[v.index].co.z -= .018
    if y < -.29 and abs(x) < .10 and 2.24 < z < 2.31:
        keys['Smile'].data[v.index].co.z += .012
        keys['Mouth_A'].data[v.index].co.z += .025
        keys['Mouth_O'].data[v.index].co.y -= .012
        keys['Mouth_MBP'].data[v.index].co.y += .008
    if y < -.28 and abs(x) < .14 and 2.46 < z < 2.53:
        keys['Brow_Up'].data[v.index].co.z += .012
        keys['Brow_Frown'].data[v.index].co.z -= .008
# Armature hierarchy.
arm_data=bpy.data.armatures.new('Julia_Rig'); arm=bpy.data.objects.new('Julia_Rig',arm_data); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent:b.parent=arm_data.edit_bones[parent]
    return b
bone('root',(0,0,0),(0,0,.35)); bone('spine',(0,0,.35),(0,0,1.75),'root'); bone('neck',(0,0,1.75),(0,0,2.0),'spine'); bone('head',(0,0,2.0),(0,0,2.7),'neck')
for side,sgn in [('L',-1),('R',1)]:
    bone('upper_arm.'+side,(sgn*.25,0,1.72),(sgn*.58,0,1.35),'spine'); bone('forearm.'+side,(sgn*.58,0,1.35),(sgn*.65,0,.95),'upper_arm.'+side)
    bone('thigh.'+side,(sgn*.18,0,.82),(sgn*.19,0,.38),'root'); bone('shin.'+side,(sgn*.19,0,.38),(sgn*.19,0,-.05),'thigh.'+side)
bpy.ops.object.mode_set(mode='OBJECT')
# Proximity weights, normalized per vertex, deterministic and editable.
for b in arm.data.bones: mesh.vertex_groups.new(name=b.name)
for v in mesh.data.vertices:
    z=v.co.z; x=v.co.x
    if z>1.95: candidates=['head','neck']
    elif z>1.25 and abs(x)>.38: candidates=['upper_arm.L' if x<0 else 'upper_arm.R','forearm.L' if x<0 else 'forearm.R']
    elif z<.9 and abs(x)>.06: candidates=['thigh.L' if x<0 else 'thigh.R','shin.L' if x<0 else 'shin.R']
    else: candidates=['spine','root']
    g=mesh.vertex_groups.get(candidates[0]); g.add([v.index],.8,'REPLACE')
    if len(candidates)>1: mesh.vertex_groups.get(candidates[1]).add([v.index],.2,'REPLACE')
mod=mesh.modifiers.new('Julia_Skin','ARMATURE'); mod.object=arm
# Named face controls; blendshape keys are present and animatable, with semantic drivers exposed as custom props.
for name in ['Smile','Blink_L','Blink_R','Mouth_A','Mouth_E','Mouth_O','Mouth_MBP','Brow_Up','Brow_Frown']:
    mesh.data.shape_keys.key_blocks[name].value=0.0
arm['viseme_set']='PT-BR: A, E, I, O, U, MBP, FV, L, WQ, REST'
arm['rig_version']='7.37-prototype'; arm['weights']='proximity-seeded; review and refine in Blender before production'
# Save native editable project and export GLB.
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//Julia_737_Rig.blend'))
bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=bpy.path.abspath('//Julia_737_Rig.glb'),export_format='GLB',export_skins=True,export_morph=True,export_animations=True)
'''
    script.write_text(code,encoding='utf-8')
    return {"prepared":True,"blender_script":str(script),"expected_outputs":[str(folder/'Julia_737_Rig.blend'),str(folder/'Julia_737_Rig.glb')],"requires":"Blender 4.x instalado no Windows ou estação de modelagem","manual_execution":True,"validation":"não executado neste ambiente: Blender não está instalado; script é um gerador inicial e seus pesos por proximidade exigem revisão artística/técnica antes de uso profissional","features":["hierarquia de ossos","malha com grupos de peso","shape keys para sorriso, piscadas, sobrancelhas e visemas PT-BR","exportação GLB com skin e morph targets"]}


def create_engineering_workflow(title:str,goal:str,cad_path:str,arduino_path:str,confirmed:bool)->dict:
    if not confirmed: return {"approval_required":True,"steps":["inspecionar CAD","registrar parâmetros e dependências","preparar sketch cotado","analisar fontes e bibliotecas Arduino","consolidar relatório"]}
    title=(title or '').strip(); goal=(goal or '').strip()
    if not title or len(title)>160 or len(goal)>3000: raise ValueError('Título/objetivo inválido.')
    cad=_inside(cad_path) if cad_path else None
    ard=_inside(arduino_path) if arduino_path else None
    if cad and (not cad.is_file() or cad.suffix.lower()!='.fcstd'): raise ValueError('Projeto CAD deve ser arquivo .FCStd dentro do workspace.')
    if ard and (not ard.is_dir() or len(list(ard.glob('*.ino')))!=1): raise ValueError('Projeto Arduino deve conter exatamente um .ino.')
    from .application_studio_v736 import create_operational_task, arduino_source_preview, arduino_library_analysis
    task=create_operational_task(title,goal); tid=task['task']['id']
    add_operational_event(tid,'checkpoint','JARVIS','Fluxo de engenharia criado; etapas aguardam execução/validação.','',{'cad_path':str(cad) if cad else '', 'arduino_path':str(ard) if ard else ''})
    source=arduino_source_preview(str(ard)) if ard else {'files':[]}
    libs=arduino_library_analysis(str(ard)) if ard else {'includes':[],'review_needed':[]}
    context={'workflow_version':'7.37','cad_project':str(cad) if cad else None,'arduino_project':str(ard) if ard else None,'arduino_files':[f['name'] for f in source['files']], 'headers':libs.get('includes',[]),'review_needed':libs.get('review_needed',[]),'steps':[{'name':'CAD review','status':'pending','requires_manual_freecad':True},{'name':'parameter register','status':'pending','requires_user_review':True},{'name':'constrained sketch','status':'pending','requires_manual_freecad':True},{'name':'firmware review','status':'prepared' if ard else 'not_configured','requires_compile_confirmation':True},{'name':'final report','status':'pending'}]}
    from .application_studio_v736 import update_operational_task
    update_operational_task(tid,context=context)
    return {'created':True,'task_id':tid,'task':get_operational_task(tid),'firmware_preview':source,'library_analysis':libs,'workflow':context['steps'],'next_action':'Executar inspeção CAD no FreeCAD; depois importar o JSON/STL e validar os parâmetros antes de gerar macros de alteração.'}


def consolidate_engineering_report(task_id:str,confirmed:bool)->dict:
    if not confirmed:return {'approval_required':True}
    task=get_operational_task(task_id); t=task['task']; ctx=task['context']
    folder=_workspace()/'Engineering_Reports'; folder.mkdir(exist_ok=True)
    out=_write_unique(folder,'Engineering_Workflow_'+task_id,'.md')
    lines=[f"# Relatório de engenharia — {t['title']}",'',f"**Objetivo:** {t['goal']}",f"**Estado:** {t['status']}",f"**Gerado (UTC):** {datetime.now(timezone.utc).isoformat()}",'','## Projetos',f"- CAD: {ctx.get('cad_project') or 'não informado'}",f"- Firmware: {ctx.get('arduino_project') or 'não informado'}",'','## Etapas']
    for s in ctx.get('steps',[]): lines.append(f"- **{s['name']}** — {s['status']}")
    lines += ['', '## Histórico de checkpoints']
    for e in task['events']: lines.append(f"- {e['created_at']} — {e['app']}: {e['summary']} (artefato: {e['artifact'] or 'não informado'})")
    lines += ['', '## Dependências de firmware',', '.join(ctx.get('headers',[])) or 'Não analisadas.','', '## Pontos pendentes',', '.join(ctx.get('review_needed',[])) or 'Nenhum apontamento heurístico; confirmar no ambiente Arduino.','', '> Este relatório consolida registros e inspeções declaradas. Não certifica geometria, segurança elétrica, compilação em hardware nem validade de projeto.']
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    add_operational_event(task_id,'artifact','JARVIS','Relatório de engenharia consolidado.',str(out),{'workflow_version':'7.37'})
    return {'created':True,'report':str(out),'bytes':out.stat().st_size,'task_id':task_id}


def prepare_3d_change_preview(object_name: str, operation: str, parameters: dict, confirmed: bool) -> dict:
    """Prepare baseline/proposed STL exports without changing the source object."""
    if not confirmed:
        return {"approval_required": True}
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", object_name or ""):
        raise ValueError("Nome interno inválido.")
    allowed = {"box_dimensions": {"Length", "Width", "Height"}, "cylinder_dimensions": {"Radius", "Height"}}
    if operation not in allowed or not isinstance(parameters, dict) or set(parameters) != allowed[operation]:
        raise ValueError("Informe todas as dimensões permitidas para a prévia 3D.")
    vals = {k: _safe_num(v, k) for k, v in parameters.items()}
    folder = _workspace() / "Julia_CAD_Output"
    folder.mkdir(exist_ok=True)
    macro = _write_unique(folder, "Julia_3D_Change_Preview", ".FCMacro")
    before = macro.with_name(macro.stem + "_before.stl")
    after = macro.with_name(macro.stem + "_proposed.stl")
    if operation == "box_dimensions":
        shape_expr = f"Part.makeBox({vals['Length']},{vals['Width']},{vals['Height']},obj.Shape.BoundBox.Center - App.Vector({vals['Length']/2},{vals['Width']/2},{vals['Height']/2}))"
    else:
        shape_expr = f"Part.makeCylinder({vals['Radius']},{vals['Height']},App.Vector(obj.Shape.BoundBox.Center.x,obj.Shape.BoundBox.Center.y,obj.Shape.BoundBox.ZMin))"
    code = "\n".join([
        "import FreeCAD as App, Part",
        "D=App.ActiveDocument",
        "if D is None: raise RuntimeError('Nenhum documento ativo')",
        f"obj=D.getObject({object_name!r})",
        "if obj is None or not hasattr(obj,'Shape') or obj.Shape.isNull(): raise RuntimeError('Objeto sem forma válida')",
        "before=D.addObject('Part::Feature','JARVIS_Preview_Before'); before.Shape=obj.Shape.copy()",
        f"after=D.addObject('Part::Feature','JARVIS_Preview_Proposed'); after.Shape={shape_expr}",
        f"Part.export([before],{str(before)!r}); Part.export([after],{str(after)!r})",
        "D.removeObject(before.Name); D.removeObject(after.Name); D.recompute()",
    ]) + "\n"
    macro.write_text(code, encoding="utf-8")
    return {"prepared": True, "macro": str(macro), "baseline_stl": str(before), "proposed_stl": str(after), "operation": operation, "parameters": vals, "scope": "gera dois STL para comparação e remove objetos auxiliares; não altera o objeto original nem salva o documento", "manual_execution": True}
