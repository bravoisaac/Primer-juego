import bpy,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]/'Art3D/Protagonistas/v02'
for name in ('Aren','Nara'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(root/'FBX'/(name+'.fbx')))
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=3
    s.cycles.use_denoising=True
    s.render.resolution_x=300
    s.render.resolution_y=580
    s.render.resolution_percentage=100
    s.world=bpy.data.worlds.new('Estudio')
    s.world.color=(.48,.48,.48)
    s.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    cam.data.type='ORTHO';cam.data.ortho_scale=2.08
    s.camera=cam
    for x,y,z,w in [(-2,-3,4,220),(2,2,3,190)]:
        bpy.ops.object.light_add(type='AREA',location=(x,y,z))
        ob=bpy.context.object;ob.data.energy=w;ob.data.shape='DISK';ob.data.size=3
        ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
    for i,angle in enumerate([0,.75,math.pi/2,math.pi]):
        cam.location=(4*math.sin(angle),-4*math.cos(angle),.97)
        cam.rotation_euler=(math.pi/2,0,angle)
        s.render.filepath=str(root/'Renders'/(name+str(i)+'.png'))
        bpy.ops.render.render(write_still=True)
