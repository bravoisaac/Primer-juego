import sys, pathlib, bpy, math, json
from math import sin, cos, pi
from mathutils import Vector, Quaternion
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from forge import pbr, reference, audit, unwrap, studio

root=pathlib.Path(__file__).resolve().parents[2]/'Art3D/Eclipse'
for d in ['Blend','Exports','Renders','Materials','Textures','Animations']:
    (root/d).mkdir(exist_ok=True)
assert not bpy.data.filepath, 'Run with --factory-startup in a new process'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world=bpy.data.worlds.new('Dusk')
reference(root/'References/Templo.jpg',4)
palette=json.loads((root/'Materials/palette.json').read_text())
stone,gold,jade,fire=[pbr(k,palette[k][:3],*palette[k][3:]) for k in ('Basalt','Auric','Verdigris','Ember')]
def build(level):
    n=[48,24,12][level]
    verts,faces,mats=[],[],[]
    # Revolve a profile around local Z. Rings can be closed, or capped at both ends.
    def turn(profile,mat,center=(0,0,0),angle=0,count=n,ring=False,axis='Y'):
        base=len(verts)
        q=Quaternion({'X':(1,0,0),'Y':(0,1,0)}.get(axis,axis),angle)
        for r,z in profile:
            for i in range(count):
                t=2*pi*i/count
                verts.append(Vector(center)+q@Vector((r*cos(t),r*sin(t),z)))
        def face(f):
            faces.append(f)
            mats.append([stone,gold,jade,fire].index(mat))
        for j in range(len(profile)-int(not ring)):
            a=base+j*count
            b=base+((j+1)%len(profile))*count
            for i in range(count):
                k=(i+1)%count
                face((a+i,a+k,b+k,b+i))
        if not ring:
            face(tuple(reversed(range(base,base+count))))
            face(tuple(range(b,b+count)))
    def hoop(r,w,mat,y=0):
        turn([(r+w*cos(i*pi/3),w*sin(i*pi/3)) for i in range(6)],mat,(0,y,1.39),pi/2,ring=True,axis='X')
    turn([(.37,0),(.395,.03),(.395,.1),(.33,.14),(.3,.22),(.215,.26),(.157,.35),(.122,.6),(.19,.74),(.19,.81),(.11,.91)],stone,count=n//2)
    for z,r in [(.1,.384),(.24,.27),(.324,.212),(.72,.215),(.8,.2)]:
        turn([(r-.024,z-.028),(r,z-.01),(r,z+.012),(r-.03,z+.027)],gold,count=n//2)
    hoop(.49,.044,gold)
    hoop(.418,.019,jade)
    turn([(.27,-.087),(.33,-.04),(.337,0),(.33,.04),(.27,.087)],stone,(0,0,1.39),pi/2,axis='X')
    hoop(.338,.013,fire)
    for sign in [-1,1]:
        hoop(.225,.012,gold,sign*.087)
        turn([(.072,-.12),(.11,0),(.072,.12),(.015,.155)],jade,(0,0,1.39),sign*pi/2,8,axis='X')
    for i in range(16):
        a=i*pi/8
        def radial(r,y=0): return (r*sin(a),y,1.39+r*cos(a))
        if i%4==0 or (i%2==0 and level<2):
            turn([(.012,0),(.036,.045),(.003,.13 if i%4==0 else .085)],gold,radial(.089,-.091),a,4)
        if level<2:
            turn([(.012,0),(.009,.03)],gold,radial(.258,-.084),a,5)
        length=.235 if i%4==0 else .145 if i%2==0 else .082
        turn([(.052,0),(.063,.042),(.006,length)],gold if i%2==0 else jade,radial(.504),a,4)
        if i%2==0:
            turn([(.019,0),(.032,.055),(.017,.162)],gold,radial(.326),a,5)
        if level<2:
            for sign in [-1,1]:
                turn([(.025,-.016),(.027,.013),(.012,.033)],fire if i%4==0 else jade,radial(.49,.045*sign),sign*pi/2,6,axis='X')
        if level==0:
            turn([(.022,0),(.012,.22),(.022,.4)],gold,(.177*sin(a),.177*cos(a),.317),-.032,6,axis=(-cos(a),sin(a),0))
    m=bpy.data.meshes.new('Eclipse_LOD'+str(level))
    m.from_pydata(verts,[],faces)
    m.update()
    obj=bpy.data.objects.new(m.name,m)
    bpy.context.collection.objects.link(obj)
    for mat in [stone,gold,jade,fire]: m.materials.append(mat)
    for f,idx in zip(m.polygons,mats): f.material_index=idx
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.shade_smooth_by_angle(angle=.79)
    unwrap(obj)
    obj.select_set(False)
    return obj
levels=[build(i) for i in range(3)]
stats=[audit(o,'prop') for o in levels]
assert stats[0]['triangles']>stats[1]['triangles']>stats[2]['triangles']
(root/'Exports/stats.json').write_text(json.dumps(stats,indent=2))
for o in levels: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(root/'Exports/Eclipse.fbx'),use_selection=True,object_types={'MESH'},
    bake_space_transform=True,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False)
for o in levels[1:]: o.hide_render=True; o.hide_set(True)
bpy.context.view_layer.objects.active=levels[0]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blend/Eclipse.blend'))
studio(root/'Renders')

