"""Build the heroine in an isolated Blender process. Source views provided by the project owner."""
import bpy, math, struct, sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
out=root/'Art3D/Heroina/v04'
assets=root/'Unity/TenFe/Assets/Resources/TenFe'
for folder in ['Blend','Texturas','FBX','Renders','Referencias']:
    (out/folder).mkdir(parents=True,exist_ok=True)
ref=Path(sys.argv[sys.argv.index('--')+1])
pic=bpy.data.images.load(str(ref))
assert tuple(pic.size)==(1774,887)
pix=np.empty(1774*887*4,'f')
pic.pixels.foreach_get(pix)
pix=pix.reshape(887,1774,4)[::-1,:,:3]
def g(x):return np.exp(-x*x)
def ramp(x):return np.clip(x,0,1)
def mix(a,b,u):return a+(b-a)*u
def sample(x,y):
    return pix[np.clip(np.rint(y).astype(int),0,886),np.clip(np.rint(x).astype(int),0,1773)]
# Parametric garment and anatomy sections, dimensions in cm.
import json
V=[];F=[];U=[];parts=[];samples={}
def trace(label,index):
    if label:samples[label]=list(map(int,index))
def contour(a,b,n=48,power=1.0,phase=0):
    angle=np.arange(n)*2*np.pi/n+phase
    def unit(u):return np.sign(u)*abs(u)**power
    return np.stack((unit(np.sin(angle))*a/2,unit(np.cos(angle))*b/2),1)
def perimeter(r):return np.linalg.norm(np.roll(r,-1,axis=0)-r,axis=1).sum()
def oval(w,d,c,n=48,phase=0):
    pts=contour(w,d,n,1,phase)
    return pts*c/perimeter(pts) if c else pts
def deposit(row,tag=None):
    start=len(V)
    for x,y,z in row:
        V.append((x,y,z));U.append(((x+48)/96,(y+3)/320));parts.append(0)
    idx=list(range(start,len(V)))
    trace(tag,idx)
    return idx
def cap(loop,reverse):
    # Close smooth tips and soles with a quad fan, two rim edges per face.
    center=deposit([np.mean([V[i] for i in loop],axis=0)])[0]
    for k in range(0,len(loop),2):
        q=[loop[k],loop[k+1],loop[(k+2)%len(loop)],center]
        F.append(q[::-1] if reverse else q)
def link(a,b,flip=False):
    assert len(a)==len(b)
    for i in range(len(a)):
        quad=[a[i-1],a[i],b[i],b[i-1]]
        F.append(quad[::-1] if flip else quad)
def flat(x,z,y):return np.column_stack([x,np.full(len(x),y),z])
def section(w,d,c,n=64,phase=0,sculpt=None):
    # Solve the exponent after the anatomical relief, holding both axes fixed.
    lo,hi=.42,1.65
    for _ in range(32):
        mid=(lo+hi)/2
        r=contour(w,d,n,mid,phase)
        if sculpt:sculpt(r[:,0],r[:,1])
        r-=.5*(r.min(0)+r.max(0))
        r*=np.array([w,d])/np.ptp(r,axis=0)
        if perimeter(r)>c:lo=mid
        else:hi=mid
    return r
pelvis=None
for y,w,d,center,c,label in [
 (82,34.6,18.8,0,0,''),(84,35,21.2,-.4,0,''),(86,35.2,23.2,-.74,0,''),
 (88,35,24,-.85,93.5,'Cadera'),(91,34.5,24,-.81,0,''),(94,33,23.22,-.57,0,''),
 (97,31,22,-.31,84,'Pelvis'),(100,29,21,0,0,''),(103,27,20,.25,74,'Abdomen'),
 (106,24.4,18.72,.37,0,''),(109,23,18,.4,65,'Cintura'),(112,23.45,18.21,.4,0,''),
 (115,24.45,18.56,.41,0,''),(118,26,19,.4,71,'Bajo pecho'),(120,26.55,19.51,.54,0,''),
 (122,27.4,20.5,.94,0,''),(124,28.4,21.6,1.26,0,''),(126,29,22,1.36,80.5,'Pecho'),
 (128,29.28,21.87,1.21,0,''),(131,29.49,20.83,.76,0,''),(134,29.7,19.56,.14,0,''),
 (137,30,18.26,-.31,0,''),(139,30.4,17.01,-.57,0,''),(141,29,16,-.71,0,'Hombros'),
 (142,26,15,-.85,0,''),(143,20,13.74,-.93,0,''),(144,14.5,12,-.96,0,''),(145.5,10,10.7,-1,0,'')]:
    def relief(x,z):
        z+=ramp(z/8)*g((y-126)/4)*(.46*g((abs(x)-6)/3.8)-.54*g(x/2.5))
        z+=ramp(-z/6)*g((y-84)/3)*1.1*g(x/2)
        z+=.065*np.sin(y*1.23+x*.42+z*.22)*g((y-106)/5)
    r=section(w,d,c,sculpt=relief) if c else contour(w,d,64)
    x,z=r.T
    if not c:relief(x,z)
    row=deposit(flat(x,z+center,y),label)
    if pelvis is not None:link(pelvis,row)
    else:seat=row
    pelvis=row
# The two inner edges use shared vertices and start at 80 cm.
bridge=deposit(flat(np.zeros(15),np.linspace(-9.4,9.4,17)[1:-1],80))
for side in (1,-1):
    prev=None
    for y,w,d,c,cx,cz,name in [
    (0,7.52,18.2,0,6.3,3.1,''),(.45,8.36,20.9,0,6.3,4.04,''),(1.42,8.5,21.5,0,6.3,4.25,'Pie'),
    (2.75,8.44,21.1,0,6.3,4.05,''),(3.6,7.88,18.4,0,6.3,2.8,''),(4.5,7.12,13.7,0,6.3,1.03,'Talón'),
    (5.7,6.87,9.4,0,6.3,-.44,''),(6.5,6.56,7,0,6.3,-.95,'Empeine'),(7,6.5,6,19.6,6.3,-1.25,'Tobillo'),
    (8.4,6.35,6.15,0,6.28,-1.4,''),(11,6.15,6.48,0,6.32,-1.51,''),(14,6.65,7.11,0,6.38,-1.67,''),
    (17,7.5,8,24.4,6.41,-1.9,'Pantorrilla inferior'),(20,8.18,8.94,0,6.52,-2.06,''),(23,9,10,29.9,6.59,-2.11,'Pantorrilla media'),
    (27,10.05,10.81,0,6.73,-2.21,''),(31,10.5,11,33.8,6.87,-2.1,'Pantorrilla superior'),
    (34,10.23,10.83,0,6.94,-1.55,''),(38,9.75,10.38,0,6.98,-.51,''),(41,9.31,9.96,0,7.06,.21,''),
    (44,9.26,10.22,0,7,.65,''),(46,9.5,10.5,31.4,7,.96,'Rodilla'),(48,9.84,10.92,0,7.06,1.02,''),
    (51,10.78,11.35,0,7.12,1.05,''),(54,11.5,12,36.9,7.42,1.14,'Muslo inferior'),(58,12.61,13.31,0,7.65,1.03,''),
    (62,14,14.5,44.8,7.87,.85,'Muslo medio'),(67,15.93,15.52,0,8.46,.72,''),
    (72,17,16,51.8,8.99,.51,'Muslo superior'),(75,17.18,16.6,0,9.01,.33,''),(77.7,17.22,16.9,0,8.93,.15,'')]:
        r=section(w,d,c,48,-np.pi/6) if c else oval(w,d,c,48,-np.pi/6)
        x,z=r.T
        if y<6:
            x*=np.interp(z/d,[-.5,-.32,-.12,0,.22,.5],[.92,.80,.84,.95,1.14,1])
            x*=w/np.ptp(x)
        if y in (44,48):
            z+=ramp(z/3)*.22*g(x/2.7)
        if y<6:
            heel=ramp((-z-2)/3)
            x*=1+heel*(.1*g((y-1.4)/2))
        if y==1.42:
            # Rear-foot section, three centimetres ahead of the heel.
            select=(z+cz<=-3.5)&(np.roll(z,-1)+cz>-3.5)
            xx=x+(np.roll(x,-1)-x)*(-3.5-cz-z)/(np.roll(z,-1)-z)
            x*=1+(2.75/abs(xx[select][0])-1)*ramp((-z-3)/3)
        ringids=deposit(flat(side*(x+cx),z+cz,y),name if side==1 else None)
        if prev:link(prev,ringids,side<0)
        else:cap(ringids,side>0)
        prev=ringids
    outer=[seat[(side*i)%64] for i in range(33)]
    link(prev,outer+bridge,side<0)
    # Individual toe pads. The big toe determines the full heel-to-tip span.
    for j,(offset,length,radius) in enumerate([(-2.99,3.8,1.1),(-1.07,3.68,.88),(.55,3.34,.79),(2.01,2.94,.71),(3.23,2.37,.61)]):
        prev=None
        for a in np.linspace(-1.53,1.53,11):
            x,z=contour(2*radius,2.26*radius,12).T*np.cos(a)
            ix=deposit(flat(side*(x+6.3+offset),z+1.16*radius,length*np.sin(a)/2+13.2+length/2)[:,[0,2,1]])
            if prev:link(prev,ix,side>0)
            else:cap(ix,side<0)
            prev=ix
        if not j and side==1:trace("Dedo gordo",range(ix[0]-120,ix[-1]+1))
        cap(prev,side>0)
    start_arm=len(V)
    # Shoulder, elbow and wrist distances are along the A-pose axes.
    upper=np.array([.30,-np.sqrt(.91),0])
    lower=np.array([.36,-np.sqrt(1-.36**2),0])
    shoulder=np.array([14.5,141.,0.])
    def axispoint(t):return shoulder+upper*min(29,t)+lower*max(0,t-29)
    def frame(t,twist):
        dx=mix(.30,.36,ramp((t-26)/6))
        axis=np.array([np.sqrt(1-dx*dx),dx,0])
        return axis*np.cos(twist)+[0,0,np.sin(twist)],np.array([0,0,np.cos(twist)])-axis*np.sin(twist)
    def armrow(center,w,d,c,t,twist,name='',n=32):
        v1,v2=frame(t,twist)
        a,b=(section(w,d,c,n) if c else oval(w,d,c,n)).T
        ring=center+a[:,None]*v1+b[:,None]*v2
        ring[:,0]*=side
        return deposit(ring,name if side==1 else None)
    prev=None
    for t,w,d,c,name in [
    (-1.33,.3,.4,0,''),(-1.05,3.52,4.38,0,''),(-.15,6.3,7.36,0,''),(1.3,8.3,9.2,0,''),
    (3.8,10,11,33,'Deltoides'),(6.4,9.58,10.68,0,''),(9,8.62,9.43,0,''),(12,7.88,8.59,0,''),
    (15,7.5,8,24.4,'Bíceps'),(18,7.42,7.92,0,''),(22,7.03,7.54,0,''),(26,6.56,6.92,0,''),
    (29,6.5,6.5,20.4,'Codo'),(32,6.8,7.03,0,''),(36,7,7.5,22.8,'Antebrazo superior'),
    (40,6.77,7.12,0,''),(44,6.21,6.56,0,''),(48,5.5,6,18.1,'Antebrazo inferior'),
    (53,4.93,4.72,0,''),(57,5,4,14.2,'Muñeca'),(58,5.26,3.7,0,''),(60,6.18,3.21,0,''),
    (63,6.8,2.4,15.3,'Palma'),(64.7,6.6,2.29,0,''),(65.5,6.46,2.12,0,''),(66.1,6.15,.88,0,'')]:
        twist=-.82*ramp((t-40)/16)
        row=armrow(axispoint(t),w,d,c,t,twist,name)
        if prev:link(prev,row,side>0)
        else:cap(row,side<0)
        prev=row
    cap(prev,side>0)
    lateral,up=frame(60,-.82)
    for j,(start,delta,length,radius,name) in enumerate([
        (60,-2.63,4.8,.91,'Pulgar'),(65.5,-2.28,6,.77,'Índice'),(65.5,-.72,6.5,.78,'Medio'),
        (65.5,.83,6.2,.73,'Anular'),(65.12,2.21,4.7,.61,'Meñique')]):
        prev=None
        for f,r in [(-.09,.79),(0,1),(.16,.98),(.31,.87),(.45,.96),(.53,.86),(.68,.79),(.74,.84),(.86,.74),(.94,.61),(.98,.38),(1,.06)]:
            origin=axispoint(start)+delta*lateral
            direction=lower if j else lower*.79-lateral*.53+up*.29
            bend=up*(.56 if j else .32)*np.sin(f*np.pi)
            center=origin+direction/np.linalg.norm(direction)*length*f-bend
            ix=armrow(center,2*radius*r,2.1*radius*r,0,60,-.82,n=12)
            if side==1 and f in (0,1):trace(name+str(f),ix)
            if prev:link(prev,ix,side>0)
            else:cap(ix,side<0)
            prev=ix
        cap(prev,side>0)
    trace('Arm'+str(side),[start_arm,len(V)])
    parts[start_arm:]=[5]*(len(V)-start_arm)
    for i in range(start_arm,len(V)):
        x,y,z=V[i]
        U[i]=(.77+abs(x)*.004,(y+3)/320)
# The atlas is bottom-up. Body, hair swatch, then the cylindrical portrait.
W=2048;H=2048
atlas=np.ones((H,W,4),'f')
Y,X=np.mgrid[:1000,:W];X=X/W*96-48;Y=Y/H*320-3
A=np.abs(X)
rng=np.random.default_rng(44)
skin=np.array([.732,.591,.533])
noise=rng.standard_normal(X.shape)
cloth=(Y>75.7+.14*np.cos(X*.6))&(A<np.interp(Y,[78,98,112,126,136,142,146,155],[19.2,19,16.3,13.9,11.4,8.6,6.8,6.5]))
fabric=np.array([.205,.186,.195])
waist=99+.018*X**2
edge=np.minimum(abs(Y-waist),abs(Y-77.2))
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
        [.971,.92,55*cm_per_pixel/3.15,.90,27*cm_per_pixel/1.6,
         27*cm_per_pixel/1.6,40*cm_per_pixel/2.4,.87,.971])
# Eye landmarks in the original portrait: inner corner, pupil, outer corner.
lateral=abs(a)*cm_per_pixel
eye_pixel=np.interp(lateral,[0,1.7,3.15,4.6,6.5],[0,29,55,82,131])
pixels=mix(abs(a)*facial_scale(v),eye_pixel,g((v-367)/16))
nose_v=np.interp(v,[128,295,342,342+4.8*425/21.5,475,553],[128,295,350,434,475,553])
front=sample(284+np.sign(a)*mix(pixels,abs(a)*.971,ramp((abs(a)-68)/41)),mix(np.interp(v,[128,324,337,349,357,377,395,445,458,472,492,528,553],[128,324,335,349,357,377,395,445,469,485,504,528,553]),nose_v,g(a/22)*ramp((466-v)/20)))
ear_v=np.interp(v,[250,390-2.9*425/21.5,390+2.9*425/21.5,515],[250,340,441,515])
ear_x=np.interp(depth,[615,715-29.5,715+29.5,830],[615,677,753,830])
side=sample(np.clip(mix(depth,ear_x,g((v-390)/60)),532,849),np.clip(mix(v,ear_v,g((depth-715)/64)),162,522))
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
                F.append([a-1,a,k,k-1])
N=84;M=72
v,u=np.meshgrid(np.linspace(553,128,M+1),np.linspace(-np.pi,np.pi,N+1),indexing='ij')
a,dep=portrait(v,u)
head0=len(V)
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
 ([(141.2,7.55,6.55),(144,6.54,6.25),(145,6.41,6.14),(148.4,5.48,5.51),(148.61,5.57,5.57),(148.84,5.4,5.32),(148.85,4.41,4.43)],4)]:
    grid=[[(rx*np.sin(t),yy-.32*np.cos(t),rz*np.cos(t)-.8) for t in np.linspace(-np.pi,np.pi,41)] for yy,rx,rz in specs]
    ring(grid,lambda j,i:((.012+i*.001 if part==3 else .46+i*.002),((1004+j*10)/2048 if part==3 else (130+j*.4)/320)),part)
# Low ponytail and loose temple curls.
pony_start=len(V)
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
pony_end=len(V)
locks=[]
for s in [-1,1]:
    for j in range(5):
        t=np.linspace(0,1,21)
        path=cubic([(s*(4.9+j*.28),163,5.8-j*.68),(s*8.4,158,5-j*.31),(s*4.91,155,4.2-j*.3),(s*(5.5+j*.39),150+j*1.24,4.2-j*.9)],21)
        path[:,0]+=s*.38*np.sin(t*13+j*.51)
        w=(.11+.078*np.cos(j*4))*(1-t**1.7)+.009
        path=path[0]+(path-path[0])*((15 if j<3 else 18)/np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
        locks.append((len(V),len(path),6))
        tube(path,w,w*.79,2,5)
for i in range(3):
    path=[(1.54*np.cos(t),155.3+i*.34+1.25*np.sin(t),-9.23+i*.21-.69*np.sin(t)) for t in np.linspace(0,2*np.pi,23)]
    tube(path,[.18]*23,[.18]*23,2,5)
# Hair gathered from the nape through the band into the hanging locks.
for i in range(12):
    t=i*np.pi/6
    path=cubic([(np.cos(t)*2.9,158+np.sin(t)*2,-4.1),
                (np.cos(t)*2.2,157+np.sin(t)*1.7,-7.8),
                (np.cos(t)*.91,155.7+np.sin(t)*.89,-9.78),
                (np.cos(t)*1.68,153.5+np.sin(t),-11.6)],15)
    width=.63+.39*np.cos(np.linspace(0,np.pi,15))**2
    tube(path,width,width,2,6)
V=np.asarray(V,float)
parts=np.asarray(parts)
face=V[parts==1].reshape(M+1,N+1,3)
face[:,:,0]*=14.5/np.ptp(face[:,:,0])
face[:,:,1]=172-(172-face[:,:,1])*21.5/np.ptp(face[:,:,1])
face[:,:,2]*=19/np.ptp(face[:,:,2])
for j,row in enumerate(face):
    y=row[0,1]
    for height,width,band in [(158.26389,12.8,2.9),(154.08333,9.5,2.6)]:
        strength=max(0,1-(abs(y-height)/band)**2)**2
        row[:,0]*=1+strength*(width/np.ptp(row[:,0])-1)
    if 150.7<y<152:
        row[:,0]*=np.interp(y,[150.7,151.09722,152],[1.94,3.8,6.21])/np.ptp(row[:,0])
    if 152<=y<163.64:
        target=np.interp(y,[152,153,154.08333,155.5,156.7,158.26389,160.35417,161.24,162.6,163.64],[6.21,8.14,9.5,10.93,12.02,12.8,12.5,12.88,14.12,14.43])
        row[:,0]*=target/np.ptp(row[:,0])
    # Redistribute the upper skull arc, preserving its width and depth.
    if 161.5<y<170:
        center=(row.max(0)+row.min(0))/2
        span=np.ptp(row,axis=0)/2;span[1]=1
        unit=(row-center)/span
        goal=mix(perimeter(row[:-1]),54,g((y-164.53472)/2.4))
        lo,hi=.5,1
        for _ in range(24):
            mid=(lo+hi)*.5
            trial=center+span*unit/np.maximum((abs(unit[:,0])**(2/mid)+abs(unit[:,2])**(2/mid))**(mid/2),.01)[:,None]
            for dim in [0,2]:
                trial[:,dim]=row[:,dim].min()+(trial[:,dim]-trial[:,dim].min())*np.ptp(row[:,dim])/np.ptp(trial[:,dim])
            if perimeter(trial[:-1])>goal:lo=mid
            else:hi=mid
        row[:]=trial
V[parts==1]=face.reshape(-1,3)
# Set the horizontal shoulder section while keeping the upper-arm ring unchanged.
x,y,z=V.T
indices=np.asarray(F)
first=indices.ravel();last=np.roll(indices,1,axis=1).ravel()
mask=(y[first]<=141)&(y[last]>141)
ia,ib=first[mask],last[mask]
for _ in range(4):
    w=np.ptp(x[ia]+(141-y[ia])*(x[ib]-x[ia])/(y[ib]-y[ia]))
    x*=1+(38/w-1)*g((y-141)/1.21)*ramp((abs(x)-14.6)/2.8)
for label,h in [('Mentón',151.09722),('Sienes',160.35417),('Pómulos',158.26389),('Mandíbula',154.08333)]:
    j=np.argmin(abs(face[:,0,1]-h))
    trace(label,head0+j*(N+1)+np.arange(N))
j=np.argmax([perimeter(row[:-1]) for row in face])
trace('Cabeza',head0+j*(N+1)+np.arange(N))
# Fine-tune the horizontal reach at the hands only.
x*=1+(79/np.ptp(x)-1)*ramp((90-y)/14)*(parts==5)
V[parts==2,0]*=.928
V[parts==2,2]*=.964
pony=V[pony_start:pony_end]
for axis,dimension in [(0,7),(2,5)]:
    pony[:,axis]=(pony[:,axis]-pony[:,axis].mean())*dimension/np.ptp(pony[:,axis])+(0 if axis==0 else -11.35)
pony[:,1]=157+(pony[:,1]-157)*22/np.ptp(pony[:,1])
trace('Coleta',[pony_start,pony_end])
for j,(start,num,sides) in enumerate(locks):
    strands=V[start:start+num*sides].reshape(num,sides,3)
    center=strands[:,:-1,:].mean(1)
    strands[:]=center[0]+(strands-center[0])*((15 if j%5<3 else 18)/np.linalg.norm(np.diff(center,axis=0),axis=1).sum())
    trace('Mechón'+str(j),[start,num,sides])
ids=np.flatnonzero(parts==3).reshape(-1,41)
for ix in ids:
    row=V[ix]
    row[:,1]=row[:,1].mean()
    base=ix[0]==ids[0,0]
    coord=section(12,11,36,40,-np.pi) if base else section(10,9.7,31,40,-np.pi)
    row[:,[0,2]]=np.vstack((coord,coord[:1]))-[0,.8]
    V[ix]=row
trace('Base cuello',ids[0,:-1])
trace('Cuello',ids[1,:-1])
(out/'Anillos.json').write_text(json.dumps(samples,ensure_ascii=False),encoding='utf8')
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
    cam.data.ortho_scale=.354 if close else 1.91
    for i,ang in enumerate([0,.72,math.pi/2,math.pi]):
        cam.location=(4*math.sin(ang),-4*math.cos(ang),1.575 if close else .87)
        cam.rotation_euler=(math.pi/2,0,ang)
        sc.render.filepath=str(out/'Renders'/f'{close}_{i}.png')
        bpy.ops.render.render(write_still=True)
# Compact shared morph targets in centimetres. Positive camera depth faces the viewer.
P=np.array(V)
x,y,z=P.T;A=abs(x)
head=ramp((y-147)/4);front=ramp((z-2)/3)*head
eye=g((A-3.15)/1.94)*g((y-159.75)/1.35)*front
torso=ramp((19-A)/4)
face=front*g((y-154)/2)
nose=front*g(x/1.1)*g((y-156.5)/1.46)
changes=[(.12*x*face,0,0),(.07*x*g((y-158)/1.8)*front,0,0),
 (0,-.29*nose,.49*nose),(.37*np.sign(x)*eye,0,0),
 (0,.45*g((y-161.3)/.8)*front*g((A-3)/2),0),
 (.19*x*g((y-153.68)/.79)*front*g(x/3),0,0),
 (.087*x*g((y-135)/18)*ramp((A-6)/9),0,0),
 (.15*x*g((y-109)/12)*torso,0,.11*z*g((y-112)/12)*torso),
 (.089*x*g((y-72)/31)*torso,0,.08*z*g((y-79)/31)*torso),
 (.084*x*g((y-111)/30)*torso,0,.17*z*g((y-111)/30)*torso),
 (.077*x*head,0,.077*z*head),(0,.047*y,0)]
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
obj.shape_key_add(name='Basis')
triangles=np.asarray(F)[:,[0,1,2,0,2,3]].reshape(-1,3)
assert len(triangles)<60000 and len(V)<65535 and np.isfinite(P).all()
with (out/'Umbria.bytes').open('wb') as file:
    file.write(struct.pack('<II',len(V),len(triangles)*3))
    file.write(np.column_stack([P*.01,U,parts]).astype('<f4').tobytes())
    file.write(np.array(triangles,'<u2').tobytes())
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
totals=[len(triangles)]
for i,r in enumerate([.55,.25],1):
    deps=bpy.context.evaluated_depsgraph_get()
    lod=bpy.data.objects.new('Umbria_LOD'+str(i),bpy.data.meshes.new_from_object(obj.evaluated_get(deps)))
    sc.collection.objects.link(lod)
    bpy.context.view_layer.objects.active=lod
    mod=lod.modifiers.new('Simplificar','DECIMATE');mod.ratio=r
    bpy.ops.object.modifier_apply(modifier=mod.name)
    totals.append(len(lod.data.loop_triangles))
    lod.hide_set(True);lod.hide_render=True
bpy.context.view_layer.objects.active=obj
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Blend/Umbria.blend'))
# Bisect on evaluation so the artist can work on a single side of the keyed mesh.
mirror=obj.modifiers.new('Simetría editable','MIRROR')
mirror.use_bisect_axis[0]=True
mirror.use_clip=True
mirror.use_mirror_merge=True
mirror.use_mirror_u=False
mirror.merge_threshold=.00001
bpy.context.view_layer.update()
assert all(len(p.vertices)==4 for p in mesh.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Blend/Umbria_Mirror.blend'),copy=True)
obj.modifiers.remove(mirror)
fbx=str(out/'FBX/Umbria.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,use_mesh_modifiers=False,bake_anim=False,path_mode='COPY',embed_textures=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
assert len(ob.data.uv_layers) and len(ob.data.shape_keys.key_blocks)==13 and abs(ob.dimensions.z-1.72)<.01
print('FBX VERIFIED',totals,ob.dimensions.z)
