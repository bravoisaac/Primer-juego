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
reduce.ratio=.70
bpy.ops.object.modifier_apply(modifier=reduce.name)
# Soften the coarse sculpt around the cheekbones and narrow the lower face.
group=obj.vertex_groups.new(name='Visage')
for vert in obj.data.vertices:
    x,z,y=vert.co*100
    if y>153:
        vert.co.x*=1-.15*exp(-((y-164)/5)**2)-.11*exp(-((y-158)/4)**2)
        if y>161: group.add([vert.index],.95,'REPLACE')
smooth=obj.modifiers.new('Soft planes','SMOOTH')
smooth.factor=.72
smooth.iterations=6
smooth.vertex_group=group.name
bpy.ops.object.modifier_apply(modifier=smooth.name)
for vert in obj.data.vertices:
    x,z,y=vert.co*100
    if z<-5 and 162<y<180:
        vert.co.y+=.01*(.45*exp(-((y-170.2)/1.8)**2-(x/2)**2)
            -.61*exp(-((y-167)/2.4)**2-(x/3.4)**2)
            -.33*exp(-((y-171.4)/2)**2-((abs(x)-4.2)/2)**2))
obj.data.update()
bpy.context.view_layer.update()
# Coordinates are centimetres, +Y up, +Z toward the viewer.
v=[]; zones=[]; parts=[]; faces=[]; strands={}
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
def sweep(path,width,depth,c,part=0,axis=(0,0,1),steps=13,n=8):
    """Taper a flattened strand along a cubic, with a stable cross section."""
    a,b,d,e=map(Vector,path)
    start=len(v)
    for i in range(steps+1):
        t=i/steps
        u=1-t
        p=u**3*a+3*u*u*t*b+3*u*t*t*d+t**3*e
        tangent=(u*u*(b-a)+2*t*u*(d-b)+t*t*(e-d)).normalized()
        right=tangent.cross(Vector(axis)).normalized()
        normal=right.cross(tangent)
        f=.006+sin(pi*t)**.61*(1.27-.63*t)
        for j in range(n):
            theta=2*pi*j/n
            if c==1:
                strands[len(v)]=(.5+.49*cos(theta),.01+.99*t)
            vertex(tuple(p+f*(width*cos(theta)*right+depth*sin(theta)*normal)),c,part)
        if i:
            for j in range(n):
                k=start+(i-1)*n+j; l=start+(i-1)*n+(j+1)%n
                faces.extend([(k,k+n,l),(l,k+n,l+n)])

def gem(x,y,z,w,h,c,part=0):
    i=len(v)
    for p in [(x,y+h,z),(x-w,y,z),(x,y-h,z),(x+w,y,z),(x,y,z+w*.65),(x,y,z-w*.65)]:
        vertex(p,c,part)
    for j in range(4):
        a=i+j;b=i+(j+1)%4
        faces.extend([(a,b,i+4),(b,a,i+5)])

for s in (-1,1):
    # Fit curved almond eyes to the sculpt, including the outer lash and lower lid.
    def eye(t):
        x=s*(3.32+1.59*t)
        y=173.8+.16*t
        return x,y,surface(x,y)
    def lens(t,u):
        return .055+.33*(1-t*t)*(1-.55*u*u)
    start=len(v)
    for i,t in enumerate(np.linspace(-.997,.997,21)):
        x,y,z=eye(t)
        for j,u in enumerate(np.linspace(-1,1,7)):
            vertex((x,y+(.62 if u>0 else .46)*u*(1-t*t),z+lens(t,u)),2)
            if i and j:
                k=start+i*7+j
                for tri in [(k-8,k-1,k),(k-8,k,k-7)]:faces.append(tri if s>0 else tri[::-1])
    x,y,z=eye(0)
    for r,d,col in [(.624,.405,4),(.562,.457,3),(.286,.52,4)]:
        ball((x,y+.045,z+d),(r,r*.91,.066),col,rot=(0,s*.34,0),n=16)
    ball((x-.166,y+.236,z+.661),(.088,.079,.062),11,n=8)
    ball((x+.19,y-.093,z+.617),(.035,.034,.031),11,n=8)
    upper=[];lower=[];crease=[]
    for t in np.linspace(-.99,1.14,15):
        x,y,z=eye(t);w=max(0,1-t*t)
        top=y+.61*w+max(0,t-.87)*1.43
        upper.append((x,top,.037+.082*(t+1)*w**.42,z+lens(t,1)-surface(x,top)+.045))
        if t<1:
            bottom=y-.46*w
            lower.append((x,bottom,.032+.066*w,z+lens(t,-1)-surface(x,bottom)+.032))
            crease.append((x,top+.32,.018+.032*w,.035))
    stroke(upper,4);stroke(lower,0);stroke(crease,7)
    stroke([(s*(1.55+4.27*t),175.48+.69*sin(t*pi)-.1*t,.025+.269*(sin(t*pi)**.52)*(1.35-t),.07)
            for t in np.linspace(0,1,16)],1)
    ball((s*.8,169.92,surface(s*.8,169.92)),(.265,.089,.085),7,rot=(0,0,-s*.22),n=8)
    stroke([(s*x,y,r,.135) for x,y,r in [(.03,168,.09),(.85,168.09,.32),(2,167.84,.33),(2.82,167.07,.055)]],1,4)
    for i in range(10):
        x=.14+i*.45
        y=163.7+.106*x*x
        sweep([(s*x,y+1.32,surface(s*x,y+1.32)-.16),(s*x,y+.43,surface(s*x,y)+.3),
               (s*x,y-.78,surface(s*x,y)+.63),(s*x*.8,y-1.94,surface(s*x,y)-1.6)],.77,.82,1,4,steps=7,n=6)
    # Hanging eclipse pendants and paired cheek inlays.
    gem(7.98*s,169.77,1.65,.46,.62,8)
    gem(8.02*s,168.11,1.68,.29,1.16,10)
    for k in range(3):
        x=s*(5.27-k*.39);y=172.31-k*.38
        gem(x,y,surface(x,y)+.088,.13,.41 if k==0 else .23,10,5)
for sign in (1,-1):
    stroke([(x,167.09+.19*exp(-((abs(x)-.58)/.53)**2)+sign*.19*(1-(x/2.47)**2)+.32*(x/2.47)**2,
        .024+(.26 if sign==1 else .326)*(1-(x/2.47)**2),.045) for x in np.linspace(-2.43,2.43,19)],5)
stroke([(x,167.08+.106*exp(-((abs(x)-.58)/.53)**2)+.339*(x/2.43)**2,.043,.20-.136*(x/2.43)**2)
         for x in np.linspace(-2.43,2.43,19)],7)
# High tailored collar with raised bronze rims. Its edges dip at the throat.
for j,(y,rx,rz,c) in enumerate([(145,15,12.4,6),(151,10.4,10.6,6),(159.1,7.78,8.1,6),
                              (159.1,7.87,8.17,8),(159.55,7.96,8.26,8),(159.55,7.1,7.3,7),(157,6.4,6.3,7)]):
    start=len(v)
    for i in range(56):
        t=i*2*pi/56
        vertex((rx*sin(t),y-2.36*max(0,cos(t))**8,rz*cos(t)),c)
    if j and j!=3:
        for i in range(56):
            a=start+i;b=start+(i+1)%56
            faces.extend([(a-56,b-56,a),(a,b-56,b)])
gem(0,155.7,9.22,1.03,1.66,8)
gem(0,155.7,9.77,.59,1.12,3)
for s in (-1,1):
    sweep([(s*.6,155.8,9.32),(s*3,155.5,9.25),(s*6.1,157.7,7),(s*7.94,158,2)],.105,.12,8)
    for i in range(4):
        x=1.5+1.16*i
        gem(s*x,154.8+.25*i,9.68-.061*x*x,.17,.41,8)
# Swept fringe, high knot and long waves.
for part in (1,2,3):
    ball((0,180,.25),(8.68,7.63,10.73),1,part,n=32)
    ball((0,176,-5),(8.24,8.92,6.3),1,part,n=20)
    if part==1:
        for i in range(-5,6):
            t=i*.26
            sweep([(1.3*sin(t),186,-1),(10.6*sin(t-.12),187,-13.5*cos(t-.12)),
                   (9.6*sin(t+.09),174,-12.6*cos(t+.09)),(7.3*sin(t-.13),166+1.1*cos(5*t),-8.65*cos(t-.13))],
                  1.97,1.57,1,part,axis=(sin(t),0,-cos(t)),steps=14)
    elif part==2:
        for i in range(-6,7):
            t=i*.23
            sweep([(5.5*sin(t),168,-7.2*cos(t)),(10.4*sin(t),169,-14*cos(t)),
                   (10.55*sin(t),178,-13.24*cos(t)),(2.6*sin(t),184,-10)],
                  1.67,1.42,1,part,axis=(sin(t),0,-cos(t)),steps=13)
        for i in range(12):
            t=i*pi/6
            sweep([(2*sin(t),182,-8+2*cos(t)),(8*sin(t),182,-8+8*cos(t)),
                   (6.9*sin(t+.46),190,-8+6.9*cos(t+.46)),(0,190.3,-8)],
                  1.81,1.06,1,part,axis=(cos(t),0,-sin(t)),steps=10)
    for s in (-1,1):
        for i in range(6 if part!=3 else 2):
            a=i/5
            sweep([(s*(.35+1.9*a),185.3,4-9*a),(s*9.65,186,6-11*a),
                   (s*(8.2+1.1*a),178,6-13*a),(s*(7.42-2*a),172-5*a+1.55*sin(i*5)+(7*a if part==2 else 0),4-13*a)],
                  2,1.38,1,part,axis=(s,0,.2),steps=11)
    if part==1:
        for i in range(8):
            t=i/7
            sweep([(5-7*t,184,1.5),(4-9*t,189.7+sin(i*3),10.85),(1.9-13*t,178.6,14-6*t*t),
                   (-3.6-5.1*t,176.65+3.1*sin(pi*t)+.8*sin(i*4)-1.4*t,11.86-6*t)],
                  1.84,1.49,1,part,steps=16)
        for i in range(4):
            sweep([(1,185,3),(6+i*.67,186,9),(5.2+i,180,10-i),(6+i,175+i,6-i)],1.42,1.4,1,part)
    elif part==2:
        ball((0,185,-8),(5.6,5.33,5.28),1,part,n=20)
        ball((0,182,-8),(5.7,1.12,4.86),8,part)
        for s in (-1,1):
            for i in range(4):
                sweep([(-s*.53,178.59+i*1.27,10.93-i*.36),(s*6,180+i*1.74,11.4),
                       (s*9.4,184+i*.65,2),(s*1.4,186,-8)],1.22,1.11,1,part)
            sweep([(s*5,182,6),(s*8,176,10),(s*5,174,10),(s*7.5,170,7)],.64,.57,1,part)
            stroke([(s*x,y,r,.16) for x,y,r in [(.08,177.72,.08),(2.2,178.3,.12),(4.2,179,.1),(6,179.6,.055)]],8,part)
        gem(0,177.5,surface(0,177.5)+.34,.5,1.04,10,part)
    else:
        for i in range(-7,8):
            t=i*pi/14
            sweep([(1.5*sin(t),186,-2*cos(t)),(14*sin(t+.12),184,-16*cos(t)),
                   (7*sin(t-.22),161,-9*cos(t)),(13*sin(t+.15),151+3*sin(t*7),-11*cos(t))],
                  2.87,2.26,1,part,axis=(sin(t),0,-cos(t)),steps=15)
        for s in (-1,1):
            for i in range(5):
                sweep([(-s*.65,179.94+i*1.33,10.83-i*1.14),(s*(9+i*.91),185+i*.8,12.55-i*1.12),
                       (s*(5.4+i*.65),172,7.95-i*.55),(s*(9.4+i*.5),164-i*1.35+2*sin(i*3.7),4-i*.4)],1.7,1.52,1,part,steps=17)
        for i in range(-4,5):
            t=i*.31
            sweep([(0,186,0),(13*sin(t),190,-13*cos(t)),(10*sin(t+.21),174,-15*cos(t+.21)),(9*sin(t-.16),165+4*sin(i*2.2),-9*cos(t-.16))],2.23,1.94,1,part,axis=(sin(t),0,-cos(t)),steps=13)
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
# Short-range occlusion per hairstyle. Do not bake selectable beards into bare skin.
from mathutils.bvhtree import BVHTree
def bake_visibility():
    tri=np.asarray(faces)
    origins=P[tri[:,0]]
    normals=np.cross(P[tri[:,1]]-origins,P[tri[:,2]]-origins)
    vn=np.zeros_like(P)
    for i in range(3):np.add.at(vn,tri[:,i],normals)
    vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-10)
    samples=28
    directions=[]
    for i in range(samples):
        t=i*2.39996323
        r=sqrt((i+.5)/samples)
        directions.append((r*cos(t),r*sin(t),sqrt(1-r*r)))
    occ=np.ones((len(P),4))
    part=np.asarray(parts)
    for style in range(4):
        selected=(part==0)|(part==style)
        head=tri[selected[tri[:,0]] & (origins[:,1]>133)]
        tree=BVHTree.FromPolygons(P.tolist(),head.tolist(),all_triangles=True)
        for i in np.flatnonzero(selected & (Y>140)):
            normal=Vector(vn[i])
            x=normal.orthogonal().normalized()
            y=normal.cross(x)
            o=Vector(P[i])+normal*.026
            shade=0.
            for a,b,c in directions:
                hit=tree.ray_cast(o,x*a+y*b+normal*c,5.5)[3]
                if hit is not None:shade+=1-hit/5.5
            occ[i,style]=1-shade/samples
        a=head.ravel(); b=np.roll(head,1,axis=1).ravel()
        for _ in range(2):
            occ[:,style]=(.5*occ[:,style]+.5*(np.bincount(a,weights=occ[b,style],minlength=len(P))+occ[:,style])/
                          (1+np.bincount(a,minlength=len(P))))
        print('Baked occlusion',style,flush=True)
    return np.rint(np.clip(occ,0,1)*255).astype('u1')
ambient=bake_visibility()
fiber=np.zeros((len(P),2),dtype='u1')
for i,uv in strands.items():fiber[i]=np.rint(np.array(uv)*255)
target=root/'Unity/TenFe/Assets/Resources/TenFe/Pilgrim.bytes'
assert len(P)<65536 and np.isfinite(P).all()
with target.open('wb') as out:
    out.write(struct.pack('<III',len(P),len(faces)*3,len(deltas)))
    out.write(np.rint(P*100).astype('<i2').tobytes())
    out.write(bytes(c | (128 if i>=len(obj.data.vertices) else 0) for i,c in enumerate(zones))); out.write(bytes(parts))
    out.write(np.array(faces,dtype='<u2').tobytes())
    for delta in deltas:
        d=np.rint(np.array(np.broadcast_arrays(*delta)).T*100).astype('<i2')
        ids=np.flatnonzero(d.any(axis=1))
        out.write(struct.pack('<I',len(ids)))
        out.write(np.column_stack([ids,d[ids]]).astype('<u2').tobytes())
    out.write(ambient.tobytes())
    out.write(fiber.tobytes())
print('Packed',len(P),len(faces),target.stat().st_size)
for style in range(4):
    count=sum(parts[f[0]] in {0,style,4,5} for f in faces)
    print('Hair',style,count)
    assert count<=60000
template=Path(__file__).with_name('creator.html').read_text(encoding='utf-8')
import base64
(root/'Personalizador.html').write_text(template.replace('__DATA__',base64.b64encode(target.read_bytes()).decode()),encoding='utf-8')
