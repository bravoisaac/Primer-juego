import sys, pathlib, json, bpy, bmesh
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from forge import audit, unwrap, instance
from workshop import patina, from_mask, copy_for_edit, terrain, static_lods
root=pathlib.Path(__file__).resolve().parents[2]
art=root/'Art3D/Eclipse'
fbx=root/'Unity/TenFe/Assets/Resources/TenFe/Eclipse.fbx'
assert fbx.read_bytes()==(art/'Exports/Eclipse.fbx').read_bytes()
assert not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
stats=json.loads((art/'Exports/stats.json').read_text())
assert len(bpy.context.scene.objects)==3
for s in stats:
    obj=bpy.data.objects[s['name']]
    result=audit(obj,'prop')
    assert result['triangles']==s['triangles']
    coords=[obj.matrix_world@v.co for v in obj.data.vertices]
    size=[max(axis)-min(axis) for axis in zip(*coords)]
    assert max(abs(a-b) for a,b in zip(size,s['size']))<.002, size
    result['size']=size
    assert {m.name for m in obj.data.materials}=={'Auric','Basalt','Ember','Verdigris'}
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges)
    bm.free()
    print('PASS FBX',result)
assert instance(obj,(3,0,0)).data==obj.data
assert copy_for_edit(obj).data!=obj.data
ground=terrain()
ev=ground.evaluated_get(bpy.context.evaluated_depsgraph_get())
assert len(ev.data.vertices)==96**2 and ev.dimensions.z>.01
print('PASS geometry nodes',ev.dimensions)
patina(art/'Textures')
img=bpy.data.images.new('Mask',64,64)
img.pixels=[c for y in range(64) for x in range(64) for c in ([1,1,1,1] if abs(x-32)<10+y//8 else [0,0,0,1])]
img.filepath_raw=str(root/'Unity/TenFe/Logs/mask.png')
img.file_format='PNG'
img.save()
shape=from_mask(img.filepath_raw,1.2)
bpy.context.view_layer.update()
assert abs(shape.dimensions.z-1.2)<.01
print('PASS image profile, instances, edit copy, textures')
shape.data.materials.append(obj.data.materials[0])
assert len(static_lods(shape,'prop'))==3
print('PASS modifier and reduction chain')

