"""Measure the neutral imported FBX in world coordinates, checking vertex correspondence."""
import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'Art3D/Heroina/v04'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'FBX/Umbria_Rig.fbx'))
ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==22 and len(ob.data.shape_keys.key_blocks)==13
assert all(abs(k.value)<.0001 for k in list(ob.data.shape_keys.key_blocks)[1:])
P=np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])*100
E=np.array([tuple(e.vertices) for e in ob.data.edges])
def cut(axis,level):
    a,b=P[E[:,0]],P[E[:,1]]
    i=((a[:,axis]<=level)&(b[:,axis]>level))|((a[:,axis]>level)&(b[:,axis]<=level))
    a,b=a[i],b[i]
    return a+(b-a)*((level-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]
def joint(name):
    return (rig.matrix_world@rig.data.bones[name].head_local).z*100
uv=ob.data.uv_layers.active.data
head=P[np.unique([loop.vertex_index for loop in ob.data.loops if uv[loop.index].uv.y>.5079])]
hip=cut(2,88)
lines=['# Umbría v04 · comprobación del FBX neutro','', 'Todas las medidas se expresan en centímetros. Las alturas se toman desde el suelo.','', '| Medida | Referencia | FBX |','|---|---:|---:|']
def check(name,reference,actual):
    assert abs(reference-actual)<.06,(name,reference,actual)
    lines.append(f'| {name} | {reference:g} | {actual:.2f} |')
check('Altura',172,np.ptp(P[:,2]))
check('Hombros, sección a 141 cm',38,np.ptp(cut(2,141)[:,0]))
check('Cadera, sección a 88 cm sin brazos',35,np.ptp(hip[abs(hip[:,0])<22,0]))
check('Entrepierna, corte sagital',80,cut(0,0)[:,2].min())
for label,bone,value in [('Hombro','UpperArm',141),('Cadera','Thigh',88),('Rodilla','Shin',46),('Tobillo','Foot',7)]:
    for side in ['.L','.R']:check(label+side,value,joint(bone+side))
for side in [-1,1]:
    foot=P[(P[:,2]<8)&(P[:,0]*side>0)]
    check('Pie '+('izquierdo' if side>0 else 'derecho'),23.5,np.ptp(foot[:,1]))
for i,title,v in [(2,'Altura de cabeza',21.5),(0,'Ancho de cabeza',14.5),(1,'Profundidad de cabeza',19)]:
    check(title,v,np.ptp(head[:,i]))
import json
indices=json.loads((root/'Anillos.json').read_text(encoding='utf8'))
packed=np.fromfile(root/'Umbria.bytes',dtype='<f4',count=len(P)*6,offset=8).reshape(-1,6)
assert np.max(abs(P-packed[:,[0,2,1]]*[100,-100,100]))<.001
assert all(len(f.vertices)==4 for f in ob.data.polygons)
def ring(name):return P[indices[name]]
check('Ancho total en A',79,np.ptp(P[:,0]))
check('Altura del mentón, ajustada por altura craneal',150.5,head[:,2].min())
def center(key):return ring(key).mean(0)
for label,w,d,c,h in [
 ('Cuello',10,9.7,31,149),('Base cuello',12,11,36,145),('Pecho',29,22,80.5,126),
 ('Bajo pecho',26,19,71,118),('Cintura',23,18,65,109),('Abdomen',27,20,74,103),
 ('Pelvis',31,22,84,97),('Cadera',35,24,93.5,88),
 ('Muslo superior',17,16,51.8,72),('Muslo medio',14,14.5,44.8,62),('Muslo inferior',11.5,12,36.9,54),
 ('Rodilla',9.5,10.5,31.4,46),('Pantorrilla superior',10.5,11,33.8,31),
 ('Pantorrilla media',9,10,29.9,23),('Pantorrilla inferior',7.5,8,24.4,17),('Tobillo',6.5,6,19.6,7),
 ('Deltoides',10,11,33,None),('Bíceps',7.5,8,24.4,None),('Codo',6.5,6.5,20.4,None),
 ('Antebrazo superior',7,7.5,22.8,None),('Antebrazo inferior',5.5,6,18.1,None),('Muñeca',5,4,14.2,None),('Palma',6.8,2.4,15.3,None)]:
    r=ring(label)
    if h:
        check(label+' · altura del anillo',h,center(label)[2])
        wx,dz=np.ptp(r[:,:2],axis=0)
    else:
        wx,dz=[np.linalg.norm(r[i]-r[i+16]) for i in (8,0)]
    check(label+' · ancho',w,wx)
    check(label+' · profundidad',d,dz)
    check(label+' · contorno',c,np.linalg.norm(r-np.roll(r,1,axis=0),axis=1).sum())
for name,value in [('Sienes',12.5),('Pómulos',12.8),('Mandíbula',9.5),('Mentón',3.8),('Pie',8.5),('Dedo gordo',2.2)]:
    check('Ancho '+name,value,np.ptp(ring(name)[:,0]))
check('Dedo gordo · longitud',3.8,np.ptp(ring('Dedo gordo')[:,1]))
check('Hombros · profundidad',16,np.ptp(ring('Hombros')[:,1]))
for label,h in [('Talón',4.5),('Empeine',6.5)]:check('Altura '+label,h,center(label)[2])
r=ring('Cabeza')
check('Contorno craneal',54,np.linalg.norm(r-np.roll(r,1,axis=0),axis=1).sum())
for bone,name,goal in [('Clavicle.L','Clavícula',14.5),('UpperArm.L','Hombro a codo',29),('Forearm.L','Codo a muñeca',28)]:
    b=rig.data.bones[bone]
    check(name,goal,100*((rig.matrix_world@b.tail_local)-(rig.matrix_world@b.head_local)).length)
for name,c in [('Pulgar',4.8),('Índice',6),('Medio',6.5),('Anular',6.2),('Meñique',4.7)]:
    check(name,c,np.linalg.norm(center(name+'1')-center(name+'0')))
check('Mano',15,np.linalg.norm(center('Medio1')-center('Muñeca')))
check('Palma, longitud',8.5,np.linalg.norm(center('Medio0')-center('Muñeca')))
r=ring('Pie');s=np.roll(r,-1,axis=0);k=(r[:,1]-3.5)*(s[:,1]-3.5)<0
a,b=r[k],s[k]
check('Talón',5.5,np.ptp(a[:,0]+(b[:,0]-a[:,0])*(3.5-a[:,1])/(b[:,1]-a[:,1])))
lo,hi=indices['Coleta']
for dim,label,goal in [(0,'ancho',7),(1,'profundidad',5),(2,'longitud vertical',22)]:
    check('Coleta · '+label,goal,np.ptp(P[lo:hi,dim]))
for j in range(5):
    start,num,sides=indices['Mechón'+str(j)]
    line=P[start:start+num*sides].reshape(num,sides,3)[:,:-1].mean(1)
    check('Mechón '+str(j+1),15 if j<3 else 18,np.linalg.norm(np.diff(line,axis=0),axis=1).sum())
lines+=['','La ficha sitúa el mentón a 150 cm. Se priorizó la cabeza de 21,5 cm dentro de 172 cm de altura. El contorno craneal incluye la superficie del peinado, sin coleta.','',
'La profundidad y el ancho de cada brazo se midieron sobre dos ejes locales de cada anillo. Los contornos son sumas de aristas. Los dedos se midieron de la raíz a la punta y el talón a 3 cm de su extremo posterior. El largo de la coleta es la extensión vertical de sus mechones, sin la unión a la nuca.','',
'Las cotas internas de ojos, cejas, nariz, labios y orejas son guías de retrato, sin verificación anatómica independiente.']
(root/'Cotas.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('VERIFIED',len(P),len(ob.data.polygons))
