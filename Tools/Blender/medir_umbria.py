"""Measure the neutral imported FBX in world coordinates, independent of vertex order."""
import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'Art3D/Heroina/v02'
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
lines=['# Umbría v02 · comprobación del FBX neutro','', 'Todas las medidas se expresan en centímetros. Las alturas se toman desde el suelo.','', '| Medida | Referencia | FBX |','|---|---:|---:|']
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
lines+=['','Las dimensiones de la cabeza incluyen el volumen del peinado principal y excluyen la coleta y los mechones sueltos.','',
'Las siguientes referencias orientan la proyección del retrato. No son mediciones independientes de la malla.','',
'- Distancia entre pupilas de 6,2 cm.','- Ancho de nariz de 3,2 cm.','- Ancho de boca de 4,8 cm.','- Altura de oreja de 5,8 cm.']
(root/'Cotas.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('VERIFIED',len(P),len(head))
