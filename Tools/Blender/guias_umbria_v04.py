"""Companion, non-rendering facial construction guides in local centimetres."""
import bpy,math
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'Art3D/Heroina/v04'
bpy.ops.wm.open_mainfile(filepath=str(root/'Blend/Umbria_Mirror.blend'))
scene=bpy.context.scene
model=bpy.data.objects['Umbria']
assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
assert model.modifiers[0].type=='MIRROR' and abs(model.dimensions.z-1.72)<.001
guides=bpy.data.collections.new('Cotas faciales · cm')
scene.collection.children.link(guides)
guides.hide_render=True
def line(name,coords,closed=False):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D'
    spline=curve.splines.new('POLY');spline.points.add(len(coords)-1)
    for point,(x,y,z) in zip(spline.points,coords):point.co=(x*.01,-z*.01,y*.01,1)
    spline.use_cyclic_u=closed
    obj=bpy.data.objects.new(name,curve)
    guides.objects.link(obj);obj.show_in_front=True;obj.hide_render=True
    obj.color=(1,.59,.08,1)
def ellipse(name,x,y,z,w,h,side=False):
    points=[]
    for j in range(64):
        t=j*math.pi/32;a=w/2*math.cos(t);b=h/2*math.sin(t)
        points.append((x if side else x+a,y+b,z+a if side else z))
    line(name,points,True)
def span(name,x,y,z,w):
    line(name,[(x-w/2,y,z),(x+w/2,y,z)])
def rise(name,x,y,z,h):
    line(name,[(x,y,z),(x,y+h,z)])
for s in (-1,1):
    k='.L' if s>0 else '.R'
    x=3.15*s
    ellipse('Globo 2,4'+k,x,159.9,6.8,2.4,2.4)
    ellipse('Globo perfil'+k,x,159.9,6.8,2.4,2.4,True)
    ellipse('Abertura 2,9 × 1'+k,x,159.9,8,2.9,1)
    for name,d in [('Iris 1,2',1.2),('Pupila 0,4',.4)]:ellipse(name+k,x,159.9,8.1,d,d)
    ellipse('Ceja 5 × 0,6'+k,3.6*s,161.42,8,5,.6)
    ellipse('Fosa nasal 0,9'+k,.86*s,156.32,9.03,.9,.33)
    ellipse('Oreja 5,8 × 3'+k,s*6.8,158.7,-1,3,5.8,True)
    ellipse('Lóbulo 1,4 × 1,2'+k,s*6.6,156.5,-.74,1.2,1.4,True)
    span('Separación auricular 1,5'+k,6.15*s,158.7,-1,1.5)
for name,w,y,z in [('Pupilas',6.3,159.9,8.1),('Lagrimales',3.4,159.9,8),('Entrecejo',2.2,161.42,8),
                   ('Puente',1.3,158.62,8.7),('Punta',1.8,156.9,9.8),('Nariz',3.2,156.32,9.04),
                   ('Boca',4.8,154.5,8.45)]:
    span(name+' · '+str(w),0,y,z,w)
line('Nariz 4,8',[(0,156.6+math.sqrt(4.8**2-4),7.83),(0,156.6,9.83)])
line('Proyección 2',[(0,156.6,7.83),(0,156.6,9.83)])
ellipse('Labio superior 0,7',0,154.85,8.32,4.8,.7)
ellipse('Labio inferior 1',0,154,8.31,4.8,1)
rise('Labios 1,7',2.55,153.5,8.3,1.7)
rise('Filtro 1,4',0,155.2,8.44,1.4)
rise('Labio a mentón 3',0,150.5,7,3)
rise('Rostro 16,5',-7.9,150.5,0,16.5)
rise('Frente 5,5',7.9,161.5,0,5.5)
rise('Volumen capilar 1,5',0,170.5,0,1.5)
line('Profundidad mandibular 9,5',[(0,154,-1.7),(0,154,7.8)])
for obj in scene.objects:obj.select_set(False)
model.select_set(True);bpy.context.view_layer.objects.active=model
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blend/Umbria_Guias.blend'))
print('Guides',len(guides.objects))
