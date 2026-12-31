"""Build the heroine in an isolated Blender process. Source views provided by the project owner."""
import bpy, math, struct, sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
out=root/'Art3D/Heroina/v02'
assets=root/'Unity/TenFe/Assets/Resources/TenFe'
for folder in ['Blend','Texturas','FBX','Renders','Referencias']:
    (out/folder).mkdir(parents=True,exist_ok=True)
ref=Path(sys.argv[sys.argv.index('--')+1])
pic=bpy.data.images.load(str(ref))
assert tuple(pic.size)==(1774,887)
pix=np.empty(1774*887*4,'f')
pic.pixels.foreach_get(pix)
pix=pix.reshape(887,1774,4)[::-1,:,:3]
import numpy as np
b=(assets/'Pilgrim.bytes').read_bytes()
n,m,k=map(int,np.frombuffer(b,'<u4',3))
p=np.frombuffer(b,'<i2',3*n,12).reshape(n,3)*.01
q=p+np.frombuffer(b,'<i2',3*n,len(b)-6*n).reshape(n,3)*.01
z,t=np.frombuffer(b,'u1',2*n,12+6*n).reshape(2,n)
tri=np.frombuffer(b,'<u2',m,12+8*n).reshape(-1,3)
def g(x):return np.exp(-x*x)
def ramp(x):return np.clip(x,0,1)
def mix(a,b,u):return a+(b-a)*u
def sample(x,y):
    return pix[np.clip(np.rint(y).astype(int),0,886),np.clip(np.rint(x).astype(int),0,1773)]
# Narrow the ankle stance and align the elbows, wrists and hips to the full-height plate.
x,y,d=q.T.copy()
ax=np.abs(x);sg=np.sign(x)
arm=ramp((ax-16)/5)*ramp((147-y)/11)*ramp((y-60)/5)
leg=ramp((95-y)/22)*(1-arm)
x-=sg*leg*np.interp(y,[0,15,35,50,65,80],[7.55,6.9,4.6,3.9,2.05,0])
x-=sg*arm*(3.25*g((y-80)/30)+.65)
x*=1-.091*g((y-108)/16)-.065*g((y-128)/10)
d*=1-.13*g((y-115)/30)
d-=arm*2
y+=arm*12.9*ramp((134-y)/45)
y+=4.2*g((y-49)/25)*(1-arm)
y+=2.1*g((y-127)/18)
x*=1-.17*ramp((y-141)/6)
d-=1.1*ramp((y-142)/4)
x-=sg*(ax-np.interp(y,[0,30,54,80],[13,12,10.9,9.9]))*(.13*g((y-54)/18)+.06*g((y-30)/14))*leg
x+=sg*.55*leg*g((y-22)/18)
x*=1-.065*g((y-140)/6)
d+=ramp(d/7)*g((y-129)/5)*1.4*(1-arm)
x+=sg*arm*(1.4*g((y-112)/18)+.6*g((y-134)/10))
x*=1+.026*g((y-142)/4)
d-=1.35*g((y-67)/16)*(1-arm)*ramp(d/7)
x-=sg*leg*.78*g((y-35)/20)
q2=np.stack((x,y,d),axis=1)
keep=((z<128)&(q[:,1]<145.8))|((t==7)&(q[:,1]<9))
ff=tri[keep[tri].all(axis=1)]
ids,idx=np.unique(ff.ravel(),return_inverse=True)
# Smooth irregularities around the hips and shoulders while preserving fingers.
a=ff.ravel();b=np.roll(ff,-1,axis=1).ravel()
weight=(.32*ramp((y-50)/19)*ramp((144-y)/5)*ramp((29-ax)/6))[:,None]
for _ in range(5):
    average=np.stack([np.bincount(a,weights=q2[b,j],minlength=n) for j in range(3)],axis=1)
    q2+=weight*((q2+average)/(1+np.bincount(a,minlength=n)[:,None])-q2)
V=q2[ids].tolist();F=idx.reshape(-1,3).tolist()
U=[((q2[i,0]+46)/92,(q2[i,1]+3)/320) for i in ids]
parts=[0]*len(V)
# The atlas is bottom-up. Body, hair swatch, then the cylindrical portrait.
W=2048;H=2048
atlas=np.ones((H,W,4),'f')
Y,X=np.mgrid[:1000,:W];X=X/W*92-46;Y=Y/H*320-3
A=np.abs(X)
rng=np.random.default_rng(44)
skin=np.array([.732,.591,.533])
noise=rng.standard_normal(X.shape)
cloth=(Y>79.7+.14*np.cos(X*.6))&(A<np.interp(Y,[78,98,112,126,136,142,146,155],[19.2,19,16.3,14.45,11.4,8.6,6.8,6.5]))
fabric=np.array([.205,.186,.195])
waist=102+.018*X**2
edge=np.minimum(abs(Y-waist),abs(Y-81.2))
seam=abs(A-(7.45+.009*(Y-114)**2))
stitch=np.minimum(edge,seam+np.where((Y<102)|(Y>133),10,0))
tex= np.where(cloth[:,:,None],fabric,skin)
tex+=np.where(cloth,.014,.009)[:,:,None]*noise[:,:,None]
tex+=np.where(cloth,(-.071*g(stitch/.16)+.034*g((stitch-.27)/.12)+.014*np.cos(Y*3+.22*X)*g((Y-110)/7)),0)[:,:,None]
atlas[:1000,:,:3]=tex
atlas[1000:1040,:,:3]=np.array([.154,.113,.092])[None,None,:]*(.88+.29*rng.random((1,W,1)))
atlas[1000:1040,:180,:3]=np.linspace(.86,.48,40)[:,None,None]*skin
# Measured front half widths, mid-face silhouette and occipital contour in portrait pixels.
rows=np.array([[128,1,669,670],[135,50,624,751],[154,91,581,793],[188,125,543,840],
 [230,144,516,864],[270,153,513,878],[315,150,519,880],[340,143,520,877],
 [367,134,535,870],[385,129,526,865],[404,124,515,859],[422,119,501,842],
 [434,115,494,824],[444,111,500,807],[451,108,517,787],[462,104,523,769],
 [478,99,517,747],[486,94,520,736],[495,89,522,722],[506,82,531,707],
 [523,70,539,687],[538,50,540,656],[547,34,549,614],[553,.6,568,569]])
def portrait(v,u):
    w,front,back=[np.interp(v,rows[:,0],r) for r in rows.T[1:]]
    co=np.cos(u);si=np.sin(u)
    a=w*si;ab=abs(a)
    # Local facial planes relative to the nose and lips. Use a continuous falloff at the temple.
    projection=11*g((v-375)/39)+21*g((v-431)/34)+8*g((v-483)/19)
    f=np.interp(v,[128,155,188,230,270,315,338,362,392,420,451,480,504,524,538,547,553],
                    [669,581,543,516,513,519,525,533,531,533,535,536,538,541,545,552,568])
    projection=f-front
    side=(back+f)*.5
    depth=side-(back-f)*.5*co
    mask=ramp(co*3)
    depth+=mask*(-projection*g(a/(15+10*g((v-438)/13)))+7*g((ab-54)/32)*g((v-366)/19)
          -6*g((ab-69)/35)*g((v-404)/25)-5*g((ab-49)/41)*g((v-339)/14)
          -5*g(a/34)*g((v-485)/11)-8*g((ab-17)/10)*g((v-441)/8))
    depth+=mask*1.1*g(a/27)*g((v-433)/18)
    a+=np.sign(a)*6*g((v-389)/39)*g((abs(u)-1.67)/.23)
    return a,depth
r,c=np.mgrid[0:1008,0:W]
v=553-r/1007*425;u=(c/(W-1)-.5)*2*np.pi
a,depth=portrait(v,u)
# Portrait landmarks in pixels on the unannotated source. Give the texture
# the same metric anchors as the neutral face without moving the hairline.
half_width=np.interp(np.linspace(128,553,73),rows[:,0],rows[:,1]).max()
cm_per_pixel=7.25/half_width
def facial_scale(v):
    return np.interp(v,[280,335,367,389,439,449,485,505,540],
        [.971,.92,55*cm_per_pixel/3.1,.90,27*cm_per_pixel/1.6,
         27*cm_per_pixel/1.6,40*cm_per_pixel/2.4,.87,.971])
front=sample(284+a*mix(facial_scale(v),.971,ramp((abs(a)-68)/41)),v)
ear_v=np.interp(v,[250,390-2.9*425/21.5,390+2.9*425/21.5,515],[250,340,441,515])
side=sample(np.clip(depth,532,849),np.clip(mix(v,ear_v,g((depth-715)/64)),162,522))
back=sample(1140-a*.86,np.clip(v,144,476))
ang=abs(u)
face=mix(front,side,ramp((ang-.83)/.58)[:,:,None])
face=mix(face,back,ramp((ang-1.92)/.69)[:,:,None])
face=mix(face,skin,(ramp((v-484)/45)*ramp((ang-.72)/.7))[:,:,None])
face=mix(face,skin,(ramp((v-544)/9)*.38)[:,:,None])
atlas[1040:,:,:3]=face
def ring(grid,uv,part):
    start=len(V)
    for j,row in enumerate(grid):
        for i,val in enumerate(row):
            k=len(V);V.append(tuple(val));U.append(uv(j,i));parts.append(part)
            if i and j:
                a=k-len(row)
                F.extend([(a-1,a,k),(a-1,k,k-1)])
N=84;M=72
v,u=np.meshgrid(np.linspace(553,128,M+1),np.linspace(-np.pi,np.pi,N+1),indexing='ij')
a,dep=portrait(v,u)
ring(np.stack([a/19.45,172-(v-128)/19.45,(691-dep)/19.45],2),
     lambda j,i:((.5+i/N*(W-1))/W,(1040.5+1007*j/M)/H),1)
def tube(path,width,depth,part=2,sides=7):
    pts=np.array(path,float)
    tangent=np.gradient(pts,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    axis=np.cross(tangent,[0,0,1])
    axis/=np.maximum(1e-7,np.linalg.norm(axis,axis=1))[:,None]
    normal=np.cross(axis,tangent)
    th=np.linspace(0,2*np.pi,sides+1)
    grid=pts[:,None,:]+np.array(width)[:,None,None]*axis[:,None,:]*np.cos(th)[None,:,None]+np.array(depth)[:,None,None]*normal[:,None,:]*np.sin(th)[None,:,None]
    ring(grid,lambda j,i:(.12+.85*i/sides,(1002+j/(len(path)-1)*36)/H),part)
def cubic(knots,num):
    t=np.linspace(0,1,num)[:,None]
    a,b,c,d=np.array(knots)
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
# Throat and standing collar.
for specs,part in [([(145,4.85,5.3),(149,4.4,5),(153,4.36,5.33),(156,4.55,5.9)],3),
 ([(141.2,6.2,6.22),(144,5.73,6.25),(145,5.58,6.48),(148.4,5.1,5.75),(148.61,5.24,5.87),(148.84,5.04,5.71),(148.85,4.1,4.81)],4)]:
    grid=[[(rx*np.sin(t),yy-.32*np.cos(t),rz*np.cos(t)-.8) for t in np.linspace(-np.pi,np.pi,41)] for yy,rx,rz in specs]
    ring(grid,lambda j,i:((.012+i*.001 if part==3 else .46+i*.002),((1004+j*10)/2048 if part==3 else (130+j*.4)/320)),part)
# Low ponytail and loose temple curls.
for i in range(21):
    th=2*np.pi*i/21
    path=cubic([(0,157,-6.4),(3*np.cos(th),156,-14+np.sin(th)*2),(3.6*np.cos(th),150,-10+np.sin(th)*3),(2.1*np.cos(th)+.8,145+np.sin(th*4)*1.72,-11+2*np.sin(th))],15)
    t=np.linspace(0,1,15)
    path[:,0]+=.85*np.sin(9*t+th)+.36*np.sin(13*t+i)
    path[:,2]+=.47*np.sin(10*t+i)
    w=.023+(.83+.21*np.cos(th*3))*np.sin(t*3.14)**.62
    tube(path,w,w*.97,2,6)
    if i%2:
        path[:,0]+=1.04*np.cos(th)*np.sin(3.14*t)
        path[:,2]+=1.04*np.sin(th)*np.sin(3.14*t)
        tube(path,w*.11,w*.11,2,4)
for s in [-1,1]:
    for j in range(5):
        t=np.linspace(0,1,21)
        path=cubic([(s*(4.9+j*.28),163,5.8-j*.68),(s*8.4,158,5-j*.31),(s*4.91,155,4.2-j*.3),(s*(5.5+j*.39),150+j*1.24,4.2-j*.9)],21)
        path[:,0]+=s*.38*np.sin(t*13+j*.51)
        w=(.11+.078*np.cos(j*4))*(1-t**1.7)+.009
        tube(path,w,w*.79,2,5)
for i in range(3):
    path=[(1.54*np.cos(t),155.3+i*.34+1.25*np.sin(t),-9.23+i*.21-.69*np.sin(t)) for t in np.linspace(0,2*np.pi,23)]
    tube(path,[.18]*23,[.18]*23,2,5)
# Reference coordinates in cm, floor at zero. Widths are horizontal sections.
V=np.array(V);part=np.array(parts)
body=part==0
hd=part==1
V[hd,0]*=14.5/np.ptp(V[hd,0])
V[hd,1]=172-(172-V[hd,1])*21.5/np.ptp(V[hd,1])
V[hd,2]*=19/np.ptp(V[hd,2])
V[part==2,0]*=.928
V[part==2,2]*=.964
edges=np.asarray(F).ravel();other=np.roll(F,1,axis=1).ravel()
def cut(axis,level):
    a,b=V[edges],V[other]
    active=(a[:,axis]<=level)&(b[:,axis]>level)
    a,b=a[active],b[active]
    return a+(b-a)*((level-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]
def width(height):
    s=cut(1,height)[:,0]
    return np.ptp(s[abs(s)<22])
x,y,d=V.T
floor=y.min()
y[body]=np.interp(y[body],[floor,9,53,72,95,141,148],[0,8,52,72,95,141,148])
d[body]*=1+(24/np.ptp(d[y<8])-1)*ramp((18-y[body])/10)
# Lift the inseam with a broad transition into the pelvis and inside thighs.
for _ in range(3):
    dy=84-cut(0,0)[:,1].min()
    y[body]+=dy*g(x[body]/6.3)*g((y[body]-79)/15)
for _ in range(4):
    x[body]*=1+(36/width(141)-1)*g((y[body]-141)/9)*ramp((abs(x[body])-6)/9)
    x[body]*=1+(34/width(95)-1)*g((y[body]-95)/9)*ramp((22-abs(x[body]))/4)
# Smooth the transition into the high hip without changing the measured section.
for h,target in [(90,34.1),(92,34.3),(87,33.9),(98,32.5)]:
    delta=target/width(h)-1
    x[body]*=1+delta*g((y[body]-h)/3.7)*ramp((22-abs(x[body]))/4)
for _ in range(3):
    x[body]*=1+(34/width(95)-1)*g((y[body]-95)/4)*ramp((22-abs(x[body]))/4)
# Relax the old shorts boundary, then remeasure the 95 cm section.
weights=.55*g((y-94)/7)*ramp((abs(x)-7)/6)*ramp((23-abs(x))/4)*body
counts=1+np.bincount(edges,minlength=len(V))
for _ in range(12):
    for axis in (x,d):
        avg=(axis+np.bincount(edges,weights=axis[other],minlength=len(V)))/counts
        axis+=weights*(avg-axis)
for _ in range(3):
    x[body]*=1+(34/width(95)-1)*g((y[body]-95)/6)*ramp((22-abs(x[body]))/4)
for i in np.flatnonzero(body):U[i]=((x[i]+46)/92,(y[i]+3)/320)
print('Counts',len(V),len(F),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1.0
sc.unit_settings.length_unit='METERS'
mesh=bpy.data.meshes.new('Umbria')
mesh.from_pydata(V,[],F);mesh.update()
obj=bpy.data.objects.new('Umbria',mesh);sc.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
uv=mesh.uv_layers.new(name='Atlas')
uv.data.foreach_set('uv',np.asarray(U,'f')[np.array(F).ravel()].ravel())
for poly in mesh.polygons:poly.use_smooth=True
for vert in mesh.vertices:
    x,y,z=vert.co;vert.co=(x*.01,-z*.01,y*.01)
img=bpy.data.images.new('Umbria',width=W,height=H,alpha=False)
img.pixels.foreach_set(np.clip(atlas,0,1).ravel())
img.filepath_raw=str(out/'Texturas/Umbria.png');img.file_format='PNG';img.save();img.pack()
mat=bpy.data.materials.new('Umbria');mat.use_nodes=True
tree=mat.node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
node=tree.nodes.new('ShaderNodeTexImage');node.image=img
tree.links.new(node.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82
mesh.materials.append(mat)
bpy.context.view_layer.update()
print('Size',obj.dimensions,flush=True)
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Fondo');sc.world.color=(.35,.33,.32)
sc.view_settings.view_transform='Standard'
bpy.ops.object.camera_add()
cam=bpy.context.object;cam.data.type='ORTHO';sc.camera=cam
from mathutils import Vector
for x,y,z,w in [(-2,-3,4,190),(2,2,3,150),(2,-2,1,55)]:
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    ob=bpy.context.object;ob.data.energy=w;ob.data.shape='DISK';ob.data.size=3
    ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
for close in [1,0]:
    sc.render.resolution_x=400 if close else 320;sc.render.resolution_y=500 if close else 690
    cam.data.ortho_scale=.354 if close else 1.84
    for i,ang in enumerate([0,.72,math.pi/2,math.pi]):
        cam.location=(4*math.sin(ang),-4*math.cos(ang),1.575 if close else .87)
        cam.rotation_euler=(math.pi/2,0,ang)
        sc.render.filepath=str(out/'Renders'/f'{close}_{i}.png')
        bpy.ops.render.render(write_still=True)
# Compact shared morph targets in centimetres. Positive camera depth faces the viewer.
P=np.array(V)
x,y,z=P.T;A=abs(x)
head=ramp((y-147)/4);front=ramp((z-2)/3)*head
eye=g((A-3.1)/1.94)*g((y-159.75)/1.35)*front
torso=ramp((19-A)/4)
face=front*g((y-154)/2)
nose=front*g(x/1.1)*g((y-156.5)/1.46)
changes=[(.12*x*face,0,0),(.07*x*g((y-158)/1.8)*front,0,0),
 (0,-.29*nose,.49*nose),(.37*np.sign(x)*eye,0,0),
 (0,.45*g((y-161.3)/.8)*front*g((A-3)/2),0),
 (.19*x*g((y-153.68)/.79)*front*g(x/3),0,0),
 (.087*x*g((y-135)/18)*ramp((A-6)/9),0,0),
 (.15*x*g((y-112)/12)*torso,0,.11*z*g((y-112)/12)*torso),
 (.089*x*g((y-79)/31)*torso,0,.08*z*g((y-79)/31)*torso),
 (.084*x*g((y-111)/30)*torso,0,.17*z*g((y-111)/30)*torso),
 (.077*x*head,0,.077*z*head),(0,.047*y,0)]
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
obj.shape_key_add(name='Basis')
assert len(F)<60000 and len(V)<65535 and np.isfinite(P).all()
with (out/'Umbria.bytes').open('wb') as file:
    file.write(struct.pack('<II',len(V),len(F)*3))
    file.write(np.column_stack([P*.01,U,parts]).astype('<f4').tobytes())
    file.write(np.array(F,'<u2').tobytes())
    for title,delta in zip('Mandibula Pomulos Nariz Ojos Cejas Boca Hombros Cintura Piernas Masa Cabeza Altura'.split(),changes):
        change=np.stack(np.broadcast_arrays(*delta),1)
        key=obj.shape_key_add(name=title,from_mix=False);key.slider_min=-1;key.value=0
        dest=(P+change)[:,[0,2,1]]*[.01,-.01,.01]
        key.data.foreach_set('co',dest.astype('f').ravel())
        packed=np.rint(change*100).astype('<i2')
        ii=np.flatnonzero(packed.any(axis=1))
        file.write(struct.pack('<I',len(ii)))
        file.write(np.column_stack([ii,packed[ii]]).astype('<i2').tobytes())
    file.write((out/'Texturas/Umbria.png').read_bytes())
for key in mesh.shape_keys.key_blocks:key.value=0
bpy.context.view_layer.update()
totals=[len(F)]
for i,r in enumerate([.55,.25],1):
    deps=bpy.context.evaluated_depsgraph_get()
    lod=bpy.data.objects.new('Umbria_LOD'+str(i),bpy.data.meshes.new_from_object(obj.evaluated_get(deps)))
    sc.collection.objects.link(lod)
    bpy.context.view_layer.objects.active=lod
    mod=lod.modifiers.new('Simplificar','DECIMATE');mod.ratio=r
    bpy.ops.object.modifier_apply(modifier=mod.name)
    totals.append(len(lod.data.polygons))
    lod.hide_set(True);lod.hide_render=True
bpy.context.view_layer.objects.active=obj
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Blend/Umbria.blend'))
fbx=str(out/'FBX/Umbria.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,use_mesh_modifiers=False,bake_anim=False,path_mode='COPY',embed_textures=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
assert len(ob.data.uv_layers) and len(ob.data.shape_keys.key_blocks)==13 and abs(ob.dimensions.z-1.72)<.01
print('FBX VERIFIED',totals,ob.dimensions.z)
