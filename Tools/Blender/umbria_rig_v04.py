"""Add an edit-friendly deform skeleton to a copy of the neutral heroine."""
import bpy, math, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'Art3D/Heroina/v04'
bpy.ops.wm.open_mainfile(filepath=str(root/'Blend/Umbria.blend'))
sc=bpy.context.scene
mesh=bpy.data.objects['Umbria']
bpy.ops.object.select_all(action='DESELECT')
arm=bpy.data.armatures.new('Umbria')
rig=bpy.data.objects.new('Umbria_Rig',arm)
sc.collection.objects.link(rig)
rig.show_in_front=True
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    j=arm.edit_bones.new(name)
    j.head=np.asarray(a)*.01;j.tail=np.asarray(b)*.01
    if parent:j.parent=arm.edit_bones[parent]
bone('Pelvis',(0,0,87),(0,0,99))
bone('Spine',(0,0,99),(0,0,118),'Pelvis')
bone('Chest',(0,0,118),(0,0,142),'Spine')
bone('Neck',(0,0,142),(0,0,153),'Chest')
bone('Head',(0,0,153),(0,0,172),'Neck')
bone('Ponytail',(0,9,156),(0,11,135),'Head')
for s,k in [(-1,'.R'),(1,'.L')]:
    bone('Clavicle'+k,(0,0,141),(14.5*s,0,141),'Chest')
    bone('UpperArm'+k,(14.5*s,0,141),(23.2*s,0,113.33576),'Clavicle'+k)
    bone('Forearm'+k,(23.2*s,0,113.33576),(33.28*s,0,87.21309),'UpperArm'+k)
    bone('Hand'+k,(33.28*s,0,87.21309),(38.68*s,0,73.2188),'Forearm'+k)
    bone('Thigh'+k,(8*s,0,88),(7*s,-1,46),'Pelvis')
    bone('Shin'+k,(7*s,-1,46),(6*s,2,7),'Thigh'+k)
    bone('Foot'+k,(6*s,2,7),(6*s,-9,3),'Shin'+k)
    bone('Toe'+k,(6*s,-9,3),(6*s,-16,1.5),'Foot'+k)
bpy.ops.object.mode_set(mode='OBJECT')
def t(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def chain(y,names,levels):
    w={}
    for i,(at,r) in enumerate(levels):
        if y<at+r:
            f=t((y-at+r)/(2*r))
            return {names[i]:1-f,names[i+1]:f}
    return {names[-1]:1}
import json
sections=json.loads((root/'Anillos.json').read_text(encoding='utf8'))
for ob in [mesh,bpy.data.objects['Umbria_LOD1'],bpy.data.objects['Umbria_LOD2']]:
    groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.bones}
    for v in ob.data.vertices:
        x,d,y=v.co*100
        k='.R' if x<0 else '.L';a=abs(x)
        on_arm=any(sections[tag][0]<=v.index<sections[tag][1] for tag in ['Arm1','Arm-1']) if ob==mesh else 69<y<144 and a>15+7*t((120-y)/20)
        if (sections['Coleta'][0]<=v.index<sections['Coleta'][1] if ob==mesh else 133<y<158 and d>8.3):
            w=chain(y,['Ponytail','Head'],[(155.8,1.7)])
        elif y>148 and d<-.5:
            w=chain(y,['Neck','Head'],[(150.3,1.7)])
        elif on_arm:
            w=chain(y,['Hand'+k,'Forearm'+k,'UpperArm'+k,'Clavicle'+k],[(87.213,4),(113.336,5),(141,6)])
            shoulder=1-.43*t((y-135)/8)
            w={key:wt*shoulder for key,wt in w.items()}
            w['Chest' if y>115 else 'Spine']=1-shoulder
        elif y<98:
            w=chain(y,['Foot'+k,'Shin'+k,'Thigh'+k,'Pelvis'],[(7,4),(46,6),(88,10)])
            if y<7 and d<-6:w=chain(-d,['Foot'+k,'Toe'+k],[(9,3)])
        else:
            w=chain(y,['Pelvis','Spine','Chest','Neck','Head'],[(100,7),(119,9),(143,3),(151,3)])
            if a>6 and 133<y<145:
                f=t((a-6)/11)*t((y-133)/5)
                w={key:wt*(1-f) for key,wt in w.items()}
                w['Clavicle'+k]=f
        for key,wt in w.items():
            if wt>0:groups[key].add([v.index],float(wt),'REPLACE')
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in ob.data.vertices)
    ob.parent=rig
    mod=ob.modifiers.new('Movimiento','ARMATURE');mod.object=rig
    mod.use_deform_preserve_volume=True
mesh.select_set(True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blend/Umbria_Rig.blend'))
path=str(root/'FBX/Umbria_Rig.fbx')
bpy.ops.export_scene.fbx(filepath=path,use_selection=True,use_mesh_modifiers=False,bake_anim=False,add_leaf_bones=False,path_mode='COPY',embed_textures=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
ob=next(o for o in sc.objects if o.type=='MESH')
assert len(rig.data.bones)==22 and len(ob.data.shape_keys.key_blocks)==13 and len(ob.data.uv_layers)
assert all(len(v.groups)>0 for v in ob.data.vertices)
assert abs(ob.dimensions.z-1.72)<.01
for n,i,angle in [('UpperArm.L',2,-22),('Forearm.L',0,22),('Thigh.R',0,21),('Shin.R',0,-28),('Ponytail',2,22),('Head',1,14)]:
    joint=rig.pose.bones[n]
    joint.rotation_mode='XYZ'
    joint.rotation_euler[i]=math.radians(angle)
bpy.context.view_layer.update()
deformed=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
assert max((v.co-w.co).length for v,w in zip(deformed.data.vertices,ob.data.vertices))>.08
print('VERIFIED RIG',len(rig.data.bones),len(ob.data.vertices),flush=True)
from mathutils import Vector
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100;sc.render.resolution_x=460;sc.render.resolution_y=650
sc.world=bpy.data.worlds.new('Fondo');sc.world.color=(.34,.33,.32)
sc.view_settings.view_transform='Standard'
bpy.ops.object.camera_add(location=(2,-4,1.1))
cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.97;sc.camera=cam
cam.rotation_euler=(Vector((0,0,.89))-cam.location).to_track_quat('-Z','Y').to_euler()
for x,y,z,w in [(-2,-3,4,190),(2,2,3,150),(2,-2,1,55)]:
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    lamp=bpy.context.object;lamp.data.energy=w;lamp.data.size=3
    lamp.rotation_euler=(Vector((0,0,1))-lamp.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(root/'Renders/PruebaRig.png')
bpy.ops.render.render(write_still=True)
