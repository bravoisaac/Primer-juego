"""Neutral adult figure study, centimetres in profiles, metres in Blender."""
import bpy, pathlib, sys, math, bmesh, json
from mathutils import Vector, Euler
from math import pi, sin, cos, exp
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from forge import pbr
assert not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
root=pathlib.Path(__file__).resolve().parents[2]/'Art3D/Peregrino/v02'
for d in ('Blend','Renders'): (root/d).mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
clay=pbr('Arcilla',(.46,.475,.49),0,.72)
verts=[]
faces=[]
def profile(rows,side=1,detail=None,steps=40):
    # z, centre x, centre y, half width, anterior and posterior depth
    start=len(verts)
    for row in rows:
        z,x,y,w,front,*back=row
        for i in range(steps):
            a=2*pi*i/steps
            u,v=cos(a),sin(a)
            r=front if v<0 or not back else back[0]
            dy=detail(z,w*u,v) if detail else 0
            verts.append((side*(x+w*u)*.01,(y+r*v+dy)*.01,z*.01))
    def face(ids): faces.append(tuple(ids if side>0 else reversed(ids)))
    for j in range(len(rows)-1):
        k=start+j*steps
        for i in range(steps):
            a,b=k+i,k+(i+1)%steps
            face([a,b,b+steps,a+steps])
    face(list(range(start+steps-1,start-1,-1)))
    face(list(range(k+steps,k+2*steps)))

def oval(side,xyz,r,angle=(0,0,0)):
    base=len(verts)
    rot=Euler(tuple(math.radians(a) for a in angle)).to_matrix()
    profile([(i,0,0,cos(i*pi/24),cos(i*pi/24)) for i in range(-11,12)],side,steps=24)
    for i in range(base,len(verts)):
        x,y,z=verts[i]
        v=rot@Vector((side*x*100*r[0],y*100*r[1],r[2]*sin(z*100*pi/24)))+Vector(xyz)
        verts[i]=(side*v.x*.01,v.y*.01,v.z*.01)

def torso(z,x,v):
    if v>0:
        return v*(1.25*exp(-((abs(x)-9)/5)**2-((z-139)/10)**2)-.93*exp(-(x/1.7)**2))
    return v*(2.1*exp(-((abs(x)-9)/7.3)**4-((z-137)/5.9)**4)+
              .65*exp(-((abs(x)-4)/4)**2-((z-122)/12)**2)-.48*exp(-(x/1.3)**2))
profile([(85,0,0,4,4),(88,0,0,10,7),(92,0,0,15,9,10),(97,0,.5,16.9,11,12),
 (102,0,.5,16.3,11.4,11),(106,0,0,15.4,11,10),(111,0,-.6,14.3,10.4,9.3),
 (115,0,-.5,14.4,10.5,9.7),(120,0,0,15.7,11.3,10),(125,0,.3,17.5,11.9,11),
 (130,0,.3,19.3,12.1,11.8),(133,0,.3,20.1,12,12),(136,0,.5,20.7,12.1,11.9),
 (140,0,.8,21.1,12,11.6),(144,0,1,21.7,11.1,11),(147,0,1,20,9.8,10.2),
 (150,0,1.5,14.2,8,9),(153,0,1.7,9,6.6,7.5),(156,0,1,6.6,6,7),
 (161,0,0,6,6.4,6.5),(168,0,0,6,6)],detail=torso,steps=80)
def head(z,x,v):
    if v>0: return 0
    return -v*(1.45*exp(-((abs(x)-3.45)/2.65)**2-((z-174)/1.7)**2)
        -.56*exp(-((abs(x)-4)/2.2)**2-((z-171.5)/1.6)**2)
        -.65*exp(-(x/1.45)**2-((z-173)/2.6)**2))
profile([(162,-0.,-6,2.35,3),(163,0,-5,4.4,5.1,5),(165,0,-3,6.2,7,8),
 (167,0,-1.6,7,8.8,9),(169,0,-1,7.2,9.2,10),(171,0,-.6,7.7,9.8,10.5),
 (172,0,-.5,7.85,9.75,11),(174,0,-.3,7.8,9.9,11),(176,0,-.2,7.95,10.4,11),
 (177,0,0,8,10.3,11),(180,0,.3,7.9,9.9,10),(182,0,.5,7.4,9.2,9),
 (184,0,.6,6,7.4),(185.5,0,.6,3.7,4.4),(186,0,.6,1,1)],detail=head,steps=64)
profile([(169,0,-10,1.3,1),(170,0,-10,1.75,2.6),(171,0,-10,1.35,2.4),
 (174,0,-9.4,.94,1.6),(176,0,-9.6,.9,1)])
for s in (-1,1):
    oval(s,(7.75,-.2,171.8),(1.12,1.74,3.15),(-12,0,0))
    # Shoulder girdle, upper arm, forearm and hand in a relaxed A.
    oval(s,(21.4,.45,140.8),(7.45,8.1,9.7),(0,-29,0))
    profile([(94,53,-6,3,3.45),(97,51,-5.6,3.05,3.65),(103,46,-4,4.1,4.4),
      (109,41,-2,5.4,5.65),(113,38.4,-1,5.9,5.95),(117,36,0,5.15,5.05),
      (120,34,.34,4.9,5.1),(124,32,.3,5.9,5.8),(129,29,.3,6.8,6.8),
      (134,26,.55,7.3,7.15),(141,22,0,6.9,6.9),(145,20,0,4,4)],s)
    oval(s,(29,-2.9,129),(4.5,3.94,10.5),(0,-30,0))
    oval(s,(29,4,130),(4.6,3.6,10.4),(0,-29,0))
    oval(s,(40.7,-2.75,109),(3.7,3.35,9.4),(-9,-36,0))
    # Palm, four gently curved fingers and opposing thumb.
    profile([(86,58,-7,1.85,3.75),(88,57.5,-7,2.35,4.55),
      (92,54.8,-6.6,2.85,4.35),(96,52,-5.85,2.55,3.25),(99,50,-5,2,2.75)],s)
    for j,length in enumerate([7.6,8.2,7.6,6.1]):
        y=-7+(j-1.5)*2.13
        profile([(87-length*t,58+4*t-1.75*t*t,y+(j-1.5)*.49*t,r,r*.91)
                 for t,r in [(1,.44),(.93,.76),(.59,.83),(.33,.94),(0,1.03),(-.26,.9)]],s,steps=20)
    profile([(85.5,54.7,-13,.64,.64),(86,54.6,-12.9,1,1.05),(89,54.2,-12.2,1.35,1.3),
      (92,54.2,-10,1.8,1.65),(94,54,-9,1.15,1.38)],s)
    # Pelvis, knee, offset calf and ankle.
    oval(s,(8.1,5.3,94.4),(8.9,8.18,10.5),(-7,0,0))
    profile([(4,13.4,2,3.6,4),(9,13.3,2,3.59,4.65),(13,13,2,3.4,4.17),
      (19,12.9,1.9,4.3,5.25),(26,12.8,1.85,5.6,6.4,7.85),(32,12.3,1,6.4,7.2,9),
      (37,11.9,.4,6.55,7.25,8.6),(42,11.7,-.5,5.91,6.8,7.4),
      (46,11.6,-1.25,5.5,6.4),(50,11.5,-1.7,6.2,6.9),(54,11.3,-1.55,6.23,7),
      (59,11,-1.3,7.05,8.6),(67,10.7,-.77,8.35,10.35),(75,10.2,0,9.36,11.44),
      (83,9.5,.3,9.48,11.5),(90,8.85,.55,9.3,11.6),(96,8.4,.4,8.7,10.1),
      (101,8.2,0,6.4,7.5)],s)
    oval(s,(11.55,-5.93,50.7),(4,2.95,5.2))
    oval(s,(12.3,-5.3,73),(5.85,6.44,16),(-4,3,0))
    oval(s,(10.15,4.77,33.4),(4.2,5.45,11.2),(6,-6,0))
    oval(s,(13.56,2.2,7.2),(4.22,4.61,3.4))
    profile([(0,14,-5.7,4.5,13,11.8),(.85,14,-5.8,5.2,14.4,12.65),
      (3.5,14,-5.8,5.36,14.5,13),(5,13.9,-4.9,5,13.6,12),
      (7,13.6,-1.3,4.16,10,8.42),(10,13.4,1,3.58,6.15,5),(14,13,2,3,3.6)],s)

mesh=bpy.data.meshes.new('Peregrino')
mesh.from_pydata(verts,[],faces)
mesh.update()
obj=bpy.data.objects.new('Peregrino | Estudio 01',mesh)
scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
mesh.remesh_voxel_size=.0036
mesh.use_remesh_preserve_volume=True
bpy.ops.object.voxel_remesh()
blend=obj.vertex_groups.new(name='Transiciones')
for v in obj.data.vertices:
    x,y,z=v.co*100
    if z<158 and not (abs(x)>48 and z<99) and z>5:
        blend.add([v.index],1,'REPLACE')
mod=obj.modifiers.new('Transiciones','SMOOTH')
mod.vertex_group=blend.name
mod.iterations=32
mod.factor=.84
bpy.ops.object.modifier_apply(modifier=mod.name)
obj.vertex_groups.clear()
for v in obj.data.vertices:
    x,y,z=v.co*100
    if abs(x)<21 and y<-3 and 105<z<153:
        collar=exp(-((z-144-abs(x)*.18)/1.16)**2-((abs(x)-9)/8)**4)
        ribs=exp(-((abs(x)-6.5)/1.5)**2-((z-120)/9)**2)
        v.co.y+=.01*(.43*ribs-.85*collar)*min(1,(-3-y)/4)
    if z>155:
        v.co.y-=.012*min(1,(z-155)/9)
for kind,value in [('SMOOTH',7),('DECIMATE',56000)]:
    mod=obj.modifiers.new(kind,kind)
    if kind=='SMOOTH':
        mod.iterations=value
        mod.factor=.73
    else:
        obj.data.calc_loop_triangles()
        mod.ratio=min(1,value/len(obj.data.loop_triangles))
    bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.ops.object.shade_smooth()
for v in obj.data.vertices:
    if v.co.z<.005: v.co.z=0
obj.data.materials.append(clay)
bm=bmesh.new()
bm.from_mesh(obj.data)
remaining=set(bm.verts)
parts=[]
while remaining:
    stack=[remaining.pop()]
    n=0
    while stack:
        v=stack.pop()
        n+=1
        for e in v.link_edges:
            w=e.other_vert(v)
            if w in remaining:
                remaining.remove(w)
                stack.append(w)
    parts.append(n)
obj.data.calc_loop_triangles()
print('AUDIT',parts,len(obj.data.loop_triangles),sum(not e.is_manifold for e in bm.edges),obj.dimensions,flush=True)
assert len(parts)==1 and all(e.is_manifold for e in bm.edges)
assert min(f.calc_area() for f in bm.faces)>1e-12
bm.free()
scene.world=bpy.data.worlds.new('Fondo')
scene.world.color=(.065,.079,.101)
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=600
scene.render.resolution_y=800
scene.render.resolution_percentage=100
def aim(o):
    o.rotation_euler=(Vector((0,0,.94))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,energy,size in [((-2,-3,4),290,2.2),((3,-1,2),90,3),((1,2,3),250,1.6),((-2,2,1),80,2)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=energy
    l.data.size=size
    aim(l)
    l.hide_set(True)
bpy.ops.object.camera_add(location=(0,-5,.94))
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=2.055
aim(cam)
cam.hide_set(True)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.region_3d.view_location=(0,0,.94)
        view.region_3d.view_distance=2.8
        view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        view.region_3d.view_perspective='ORTHO'
        view.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blend/Peregrino.blend'))
for name,loc in [('Frente',(0,-5,.94)),('Perfil',(5,0,.94)),('Dorso',(0,5,.94)),('TresCuartos',(3,-5,1.34))]:
    cam.location=loc
    aim(cam)
    scene.render.filepath=str(root/'Renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

