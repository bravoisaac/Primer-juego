"""Pack a derived, indexed character with sparse additive sculpt targets for both viewers."""
from pathlib import Path
import bpy, struct, math
import numpy as np
from math import pi, cos, sin, sqrt, exp
from mathutils import Vector, Euler
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'Art3D/Peregrino/v02/Blend/Peregrino.blend'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
# Work on the unsaved in-memory scene. Reserve part of the budget for hair and eyes.
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
reduce=obj.modifiers.new('Presupuesto','DECIMATE')
reduce.ratio=.84
bpy.ops.object.modifier_apply(modifier=reduce.name)
bpy.context.view_layer.update()
# Coordinates are centimetres, +Y up, +Z toward the viewer.
v=[]; zones=[]; parts=[]; faces=[]
def vertex(p,c,part=0):
    v.append(p); zones.append(c); parts.append(part)
def cloth(x,y,z):
    a=abs(x)
    if y>150+min(a*.33,4) or (a>50 and y<97):return 0
    if a>31 and y<119:return 8 if 114<y<116 or 98<y<100 else 7
    if y<36:return 8 if 32<y<34 else 7
    if y<87:return 9
    if y<90 or 102<y<104 or 109<y<111:return 8
    if y<109:return 7
    if y>146 and a<10:return 8 if y<149 else 7
    return 6
for vert in obj.data.vertices:
    x,z,y=vert.co*100
    z=-z
    c=cloth(x,y,z)
    if 85<y<109 and abs(x)<23:z*=1.07
    vertex((x,y,z),c)
obj.data.calc_loop_triangles()
faces.extend(tuple(f.vertices) for f in obj.data.loop_triangles)
def surface(x,y):
    hit,p,*_=obj.ray_cast((x*.01,-.35,y*.01),(0,1,0))
    assert hit,(x,y)
    return -p.y*100
def ball(center,r,c,part=0,rot=(0,0,0),n=12):
    mat=Euler(rot).to_matrix()
    start=len(v)
    def pt(x,y,z):
        vertex(tuple(Vector(center)+mat@Vector((x*r[0],y*r[1],z*r[2]))),c,part)
    pt(0,-1,0)
    h=n//2
    for i in range(1,h):
        a=i*pi/h-pi/2
        for j in range(n):
            b=2*pi*j/n
            pt(cos(a)*cos(b),sin(a),cos(a)*sin(b))
    pt(0,1,0)
    for j in range(n):
        u=start+1+j; w=start+1+(j+1)%n
        faces.append((start,u,w))
        for i in range(h-2):
            faces.extend([(u,u+n,w),(w,u+n,w+n)])
            u+=n; w+=n
        faces.append((u,len(v)-1,w))
def stroke(points,c,part=0,n=7):
    start=len(v)
    for i,(x,y,r,d) in enumerate(points):
        a=points[max(0,i-1)]; b=points[min(len(points)-1,i+1)]
        angle=math.atan2(b[1]-a[1],b[0]-a[0])
        z=surface(x,y)+d
        for j in range(n):
            t=2*pi*j/n
            vertex((x-sin(angle)*r*cos(t),y+cos(angle)*r*cos(t),z+r*sin(t)),c,part)
        if i:
            for j in range(n):
                u=start+(i-1)*n+j; w=start+(i-1)*n+(j+1)%n
                faces.extend([(u,w,u+n),(w,w+n,u+n)])
for s in (-1,1):
    x=3.34*s; y=173.82; z=surface(x,y)
    ball((x,y,z-.06),(1.54,.55,.55),2,rot=(0,s*.32,s*.06),n=20)
    ball((x,y,z+.44),(.54,.52,.155),3,n=16)
    ball((x,y,z+.57),(.26,.28,.06),4)
    ball((x-.13,y+.14,z+.63),(.09,.09,.04),11,n=8)
    stroke([(s*a,b,r,.06) for a,b,r in [(1.58,175.06,.09),(2.45,175.32,.32),(4,175.73,.37),(5.1,175.72,.23),(6,175.24,.04)]],1)
    stroke([(s*a,b,r,d) for a,b,r,d in [(1.7,173.72,.035,0),(2.4,174.12,.12,.19),(3.38,174.32,.12,.17),(4.35,174.2,.12,.1),(5,173.97,.03,0)]],4)
    ball((s*.92,169.81,surface(s*.92,169.81)),(.37,.14,.15),4,n=8)
    for i in range(7):
        x=s*(.3+i*.73)
        y=163.15+.079*x*x
        ball((x,y,surface(x,y)-.12),(.97,1.85,.75),1,4,rot=(0,s*.35,-s*.14))
    stroke([(s*x,y,r,.2) for x,y,r in [(.03,168,.14),(.85,168.15,.4),(2,167.86,.45),(2.9,167.14,.23)]],1,4)
    stroke([(s*x,y,r,.1) for x,y,r in [(5.4,173,.05),(5,172,.21),(4.6,170.95,.06)]],10,5)
stroke([(x,167.15+.21*exp(-((abs(x)-.7)/.48)**2),.32*(1-(x/2.72)**2),.07) for x in np.linspace(-2.6,2.6,17)],5)
stroke([(x,166.59+.42*(x/2.5)**2,.37*(1-(x/2.62)**2),.07) for x in np.linspace(-2.5,2.5,17)],5)
stroke([(x,166.94+.13*(x/2.55)**2,.07,.295-.24*(x/2.55)**2) for x in np.linspace(-2.55,2.55,17)],4)
# Scalp and overlapping locks, three distinct silhouettes.
for part in (1,2,3):
    ball((0,180,.12),(8.63,7.36,10.76),1,part,n=28)
    ball((0,176,-5),(8.24,8.92,6.3),1,part,n=20)
    for s in (-1,1):
        for i in range(5):
            ball((s*(7.05-.12*i),178.3-i*.5,4.45-i*2.7),(1.66,5.14,3.6),1,part,rot=(.33,s*.09,0),n=16)
    if part==1:
        for i in range(-4,5):
            ball((i*1.55,182.3-.17*i*i,6.9-.19*i*i),(2.24,4.8,3.72),1,part,(-.63,0,-.42))
    elif part==2:
        ball((0,185,-8),(5.6,5.33,5.28),1,part,n=20)
        ball((0,182,-8),(5.7,1.12,4.86),8,part)
    else:
        for i in range(-6,7):
            t=i*pi/12
            ball((8.22*sin(t),169.8+1.3*cos(4*t),-7.5*cos(t)-1),(2.67,13.4,4.67),1,part,(.19,0,.067*sin(t)))
        for s in (-1,1):
            ball((s*7.4,174.5,5.33),(1.85,9.45,2.6),1,part,(.07,0,s*.13))
P=np.array(v)
X,Y,Z=P.T
A=np.abs(X)
S=np.sign(X)
F=Z>4
def g(a):return np.exp(-a*a)
def band(a,b,c,d):return np.clip(np.minimum((Y-a)/(b-a),(d-Y)/(d-c)),0,1)
eyes=band(171.3,173,175.9,177.6)*np.clip((A-.8)/1.15,0,1)*np.clip((7.5-A)/1.45,0,1)*F
jaw=band(159,162,166,171)
nose=g(X/1.75)*band(168,169.8,171,175)*F
body=band(85,101,143,156)
torso=np.clip((28-A)/6,0,1)
deltas=[
 (.22*X*jaw,0,0),
 (.13*X*band(165,170,173,177),0,0),
 (0,-.62*nose,1.35*nose),
 (S*.68*eyes,0,0),
 (0,band(174.55,175,176,177)*eyes*.93,0),
 (X*.23*band(165,166.1,168,169)*g(X/3.5)*F,0,0),
 (.15*np.clip(X,-24,24)*band(64,90,145,154)*np.clip((A-10)/10,0,1),0,0),
 (.22*X*torso*g((Y-111)/14),0,Z*.14*torso*g((Y-111)/14)),
 (.17*X*band(28,70,98,110)*torso,0,.14*Z*band(28,70,98,110)*torso),
 (.13*np.clip(X,-21,21)*body,0,.24*Z*body),
 (.12*X*band(155,163,194,195),0,.12*Z*band(155,163,194,195)),
 (0,Y*.047,0)]
target=root/'Unity/TenFe/Assets/Resources/TenFe/Pilgrim.bytes'
assert len(P)<65536 and np.isfinite(P).all()
with target.open('wb') as out:
    out.write(struct.pack('<III',len(P),len(faces)*3,len(deltas)))
    out.write(np.rint(P*100).astype('<i2').tobytes())
    out.write(bytes(zones)); out.write(bytes(parts))
    out.write(np.array(faces,dtype='<u2').tobytes())
    for delta in deltas:
        d=np.rint(np.array(np.broadcast_arrays(*delta)).T*100).astype('<i2')
        ids=np.flatnonzero(d.any(axis=1))
        out.write(struct.pack('<I',len(ids)))
        out.write(np.column_stack([ids,d[ids]]).astype('<u2').tobytes())
print('Packed',len(P),len(faces),target.stat().st_size)
for style in range(4):
    count=sum(parts[f[0]] in {0,style,4,5} for f in faces)
    print('Hair',style,count)
    assert count<=60000
template=Path(__file__).with_name('creator.html').read_text(encoding='utf-8')
import base64
(root/'Personalizador.html').write_text(template.replace('__DATA__',base64.b64encode(target.read_bytes()).decode()),encoding='utf-8')
