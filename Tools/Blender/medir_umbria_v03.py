"""Measure the neutral imported FBX in world coordinates, checking vertex correspondence."""
import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'Art3D/Heroina/v03'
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
hip=cut(2,95)
lines=['# Umbría v03 · comprobación del FBX neutro','', 'Todas las medidas se expresan en centímetros. Las alturas se toman desde el suelo.','', '| Medida | Referencia | FBX |','|---|---:|---:|']
def check(name,reference,actual):
    assert abs(reference-actual)<.06,(name,reference,actual)
    lines.append(f'| {name} | {reference:g} | {actual:.2f} |')
check('Altura',172,np.ptp(P[:,2]))
check('Hombros, sección a 141 cm',36,np.ptp(cut(2,141)[:,0]))
check('Cadera, sección a 95 cm sin brazos',34,np.ptp(hip[abs(hip[:,0])<22,0]))
check('Entrepierna, corte sagital',84,cut(0,0)[:,2].min())
for label,bone,value in [('Hombro','UpperArm',141),('Cadera','Thigh',95),('Rodilla','Shin',52),('Tobillo','Foot',8)]:
    for side in ['.L','.R']:check(label+side,value,joint(bone+side))
for side in [-1,1]:
    foot=P[(P[:,2]<8)&(P[:,0]*side>0)]
    check('Pie '+('izquierdo' if side>0 else 'derecho'),24,np.ptp(foot[:,1]))
for i,title,v in [(2,'Altura de cabeza',21.5),(0,'Ancho de cabeza',14.5),(1,'Profundidad de cabeza',19)]:
    check(title,v,np.ptp(head[:,i]))
import json
indices=json.loads((root/'Anillos.json').read_text(encoding='utf8'))
packed=np.fromfile(root/'Umbria.bytes',dtype='<f4',count=len(P)*6,offset=8).reshape(-1,6)
assert np.max(abs(P-packed[:,[0,2,1]]*[100,-100,100]))<.001
assert all(len(f.vertices)==4 for f in ob.data.polygons)
def ring(name):return P[indices[name]]
for name,goal in [('Cuello',31),('Pecho',84),('Bajo pecho',72),('Cintura',65),('Cadera',92),('Brazo',25),('Codo',22),('Antebrazo',23),('Muñeca',15),('Muslo superior',52),('Muslo medio',47),('Rodilla',34),('Pantorrilla',34),('Tobillo',21),('Cabeza',55)]:
    r=ring(name)
    check('Contorno '+name,goal,np.linalg.norm(np.roll(r,1,axis=0)-r,axis=1).sum())
for label,goal in [('Cintura',19),('Cadera',24)]:check('Profundidad '+label,goal,np.ptp(ring(label)[:,1]))
for label,goal in [('Pómulos',13.2),('Mandíbula',10.2),('Pie',9)]:check('Ancho '+label,goal,np.ptp(ring(label)[:,0]))
for bone,name,goal in [('UpperArm.L','Hombro a codo',30),('Forearm.L','Codo a muñeca',25)]:
    b=rig.data.bones[bone]
    check(name,goal,100*((rig.matrix_world@b.tail_local)-(rig.matrix_world@b.head_local)).length)
def center(key):return ring(key).mean(0)
for name,c in [('Pulgar',5.5),('Índice',7),('Medio',7.5),('Anular',7.2),('Meñique',5.5)]:
    check(name,c,np.linalg.norm(center(name+'1')-center(name+'0')))
# FBX does not store terminal bone lengths without leaf helpers.
check('Mano',18,np.linalg.norm(center('Medio1')-center('Muñeca')))
check('Palma, longitud',10.5,np.linalg.norm(center('Medio0')-center('Muñeca')))
check('Palma, ancho',7.5,np.linalg.norm(ring('Palma')[8]-ring('Palma')[24]))
r=ring('Pie');s=np.roll(r,-1,axis=0);k=(r[:,1]-3.5)*(s[:,1]-3.5)<0
a,b=r[k],s[k]
check('Talón',5.5,np.ptp(a[:,0]+(b[:,0]-a[:,0])*(3.5-a[:,1])/(b[:,1]-a[:,1])))
lines+=['','Los contornos son sumas de las aristas de anillos completos. Las secciones elípticas se ajustaron para priorizar el contorno. Los brazos se miden sobre su eje. El talón se mide a 3 cm del extremo posterior, a 1,42 cm de altura. Las longitudes digitales se miden entre los centros de la raíz y la punta.','',
'## Referencias de textura facial','',
'Se usaron como guías de proyección. No son mediciones independientes de órganos separados.','',
'- Distancia pupilar de 6,2 cm, ojos de 2,9 cm y separación de 3,2 cm.',
'- Nariz de 4,8 × 3,2 cm y boca de 4,8 cm.',
'- Orejas de 5,8 × 3,1 cm.']
(root/'Cotas.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('VERIFIED',len(P),len(ob.data.polygons))
