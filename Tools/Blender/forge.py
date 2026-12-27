"""Utilities for static art. Run in a fresh Blender process, in metres."""
import bpy, json, math, pathlib
from mathutils import Vector
BUDGET = dict(prop=12000, weapon=18000, character=60000, creature=65000,
              vehicle=45000, module=24000, terrain=32000)

def pbr(name, rgb, metal, rough, glow=0):
    mat=bpy.data.materials.get(name)
    if mat: return mat
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF').inputs
    mat.diffuse_color=bs['Base Color'].default_value=(*rgb,1)
    mat.metallic=bs['Metallic'].default_value=metal
    mat.roughness=bs['Roughness'].default_value=rough
    if glow:
        bs['Emission Color'].default_value=(*rgb,1)
        bs['Emission Strength'].default_value=glow
    return mat

def reference(path, width):
    obj=bpy.data.objects.new('Reference',None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type='IMAGE'
    obj.data=bpy.data.images.load(str(path))
    obj.data.pack()
    obj.rotation_euler.x=math.pi/2
    obj.location=(0,2,1)
    obj.empty_display_size=width
    obj.hide_render=True
    obj.hide_set(True)
    return obj

def instance(obj, location):
    other=obj.copy()
    bpy.context.collection.objects.link(other)
    other.location=location
    return other

def unwrap(obj):
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.003,scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')

def audit(obj,kind):
    m=obj.data
    assert not m.validate() and m.uv_layers.active and len(m.materials)
    m.calc_loop_triangles()
    assert 0<len(m.loop_triangles)<=BUDGET[kind]
    uv=m.uv_layers.active.data
    for t in m.loop_triangles:
        a,b,c=[uv[i].uv for i in t.loops]
        assert t.area>1e-10 and abs((b-a).cross(c-a))>1e-12, obj.name
    return dict(name=obj.name, triangles=len(m.loop_triangles), materials=len(m.materials),
                size=list(obj.dimensions),uv=m.uv_layers.active.name)

def studio(folder):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=6
    s.cycles.use_denoising=True
    s.render.resolution_x=480
    s.render.resolution_y=600
    s.render.resolution_percentage=100
    s.world.color=(.028,.037,.06)
    def aim(obj):
        obj.rotation_euler=(Vector((0,0,1.03))-obj.location).to_track_quat('-Z','Y').to_euler()
    for loc,color,energy in [((-2,-3,4),(1,.78,.55),420),((3,-1,2),(.45,.7,1),260),((0,2,3),(1,.53,.24),320)]:
        bpy.ops.object.light_add(type='AREA',location=loc)
        light=bpy.context.object
        light.data.energy=energy
        light.data.color=color
        light.data.size=2
        aim(light)
    bpy.ops.object.camera_add()
    s.camera=cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=2.54
    for view,pos in [('Frente',(0,-5,1.4)),('Perfil',(5,0,1.4)),('Dorso',(0,5,1.4)),('TresCuartos',(3,-5,2.4))]:
        cam.location=pos
        aim(cam)
        s.render.filepath=str(folder/(view+'.png'))
        bpy.ops.render.render(write_still=True)

