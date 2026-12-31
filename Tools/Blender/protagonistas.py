"""Run only in a separate Blender background process with --factory-startup."""
import bpy, numpy as np, subprocess, json, pathlib, shutil
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'Art3D/Protagonistas/v02'
for folder in ('Blend','FBX','Texturas','Perfiles','Renders'):
    (out/folder).mkdir(parents=True,exist_ok=True)
# Share the editor's pure mesh builder. Read only project source, never profile code.
src=Path(__file__).with_name('creator.html').read_text(encoding='utf8')
js=src[src.index('let bytes='):src.index('let data=')].replace("atob('__DATA__')","require('fs').readFileSync('Unity/TenFe/Assets/Resources/TenFe/Pilgrim.bytes','latin1')")
js+=src[src.index('function sculpt('):src.index('function rebuild(')]
js+="""
const fs=require('fs'),dst='Art3D/Protagonistas/v02/Perfiles/';
for(let body of [5,6]){
 let name=body===5?'Aren':'Nara',values=bodyValues(body)
 fs.writeFileSync(dst+name+'.json',JSON.stringify({version:1,body,name,values}))
 let raw=[base,sculpt({body,values})]
 for(let i=0;i<12;i++){let v=values.slice();v[i]=100;raw.push(sculpt({body,values:v}))}
 fs.writeFileSync('Unity/TenFe/Logs/'+name+'.bin',Buffer.concat(raw.map(r=>Buffer.from(r.buffer))))
}
"""
subprocess.run([shutil.which('node')],input=js.encode(),cwd=root,check=True)
raw=(root/'Unity/TenFe/Assets/Resources/TenFe/Pilgrim.bytes').read_bytes()
n,m,k=map(int,np.frombuffer(raw,'<u4',3))
zones,parts=np.frombuffer(raw,'u1',2*n,12+n*6).reshape(2,n)
faces=np.frombuffer(raw,'<u2',m,12+n*8).reshape(-1,3)
def atlas(name,sun):
    y,x=np.mgrid[0:192:1536j,-64:64:1024j].astype('f')
    a=abs(x)
    dye='235958' if sun else '635070'
    skin='b57b55' if sun else 'f1c8a6'
    dark='211d2b'; gold='f7bc61'
    tex=np.ones((*x.shape,4),'f')
    def paint(mask,c):tex[mask,:3]=np.array(list(bytes.fromhex(c)))/255
    paint(y>=0,skin)
    paint(y<155,dye)
    paint(y<87,dark)
    boot=y+.48*abs(a-12)
    paint((abs(boot-38)<1)|(abs(boot-34)<.5)|(abs(y-8)<.65),gold)
    neck=y-a*(.55 if sun else .39)
    paint((y>=101)&(y<155)&((abs(a-1.8)<.34)|(abs(a-.46*(y-106))<.34)),gold)
    paint((neck>134)&(y<155),'9c3021' if sun else 'f7ead1')
    paint((abs(neck-134)<.83)|(abs(neck-131)<.32)|(abs(y-153)<.63),gold)
    belt=abs(y+(-.16 if sun else .17)*x-102.5)
    paint(abs(y-90-.34*a)<.66,gold)
    paint(belt<3.5,dark)
    paint(((belt<3.5)&(belt>2.65))|(a+belt<2.8),gold)
    hand=y-.57*(a-38)
    arm=(a>30)&(y<122)&(y>58)
    paint(arm,dye);paint(arm&(hand<115),dark);paint(arm&(hand<90),skin)
    paint(arm&((abs(hand-112)<1.2)|(abs(hand-93)<.8)|(abs(hand-101)<.49)),gold)
    r=np.hypot(x,y-131)
    paint(r<5.2,dark)
    paint(((r<1.85)|(abs(r-3.8)<.53)) if sun else ((np.hypot(x+1.4,y-132)>3.45)&(r<4.6)),gold if sun else 'faeadb')
    image=bpy.data.images.new(name,width=1024,height=1536)
    image.pixels.foreach_set(tex.ravel())
    image.filepath_raw=str(out/'Texturas'/(name+'.png'))
    image.file_format='PNG';image.save();image.pack()
    return image
for name,sun in [('Aren',True),('Nara',False)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    points=np.fromfile(root/('Unity/TenFe/Logs/'+name+'.bin'),'<f4').reshape(14,n,3)
    assert np.isfinite(points).all()
    profile=json.loads((out/'Perfiles'/(name+'.json')).read_text())
    f=faces[np.isin(parts[faces[:,0]],[0,profile['values'][12],7,9 if sun else 8])]
    f=f[~((parts[f[:,0]]==7)&(points[0,f[:,0],1]<.1))]
    ids,idx=np.unique(f.ravel(),return_inverse=True)
    coords=points[:,ids,:][:,:,[0,2,1]].copy()
    coords[:,:,1]*=-1
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(coords[1].tolist(),[],idx.reshape(-1,3).tolist())
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    img=atlas(name,sun)
    colors=['b57b55' if sun else 'f1c8a6','221b1b' if sun else '8d4439','fffafa','df982c' if sun else '25c9bd','231927','aa5956','635070','332634','f7bc61','211d2b','fec967','ffffff','ffffff']
    for i,c in enumerate(colors):
        mat=bpy.data.materials.new(name+'_'+str(i))
        mat.use_nodes=True
        tree=mat.node_tree
        shader=next(t for t in tree.nodes if t.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=[(v/255)**2.2 for v in bytes.fromhex(c)]+[1]
        shader.inputs['Roughness'].default_value=.38 if i in (1,3) else .64
        if i==12:
            node=tree.nodes.new('ShaderNodeTexImage');node.image=img
            tree.links.new(node.outputs[0],shader.inputs['Base Color'])
        mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name='Traje')
    for poly in mesh.polygons:
        j=ids[poly.vertices[0]]
        poly.use_smooth=True
        poly.material_index=12 if zones[j]<128 or points[0,j,1]<.1 else int(zones[j]&127)
        for l in poly.loop_indices:
            x,y,z=points[0,ids[mesh.loops[l].vertex_index]]
            uv.data[l].uv=((x+.64)/1.28,y/1.92)
    obj.shape_key_add(name='Basis')
    for i,title in enumerate('Mandibula Pomulos Nariz Ojos Cejas Boca Hombros Cintura Piernas Masa Cabeza Altura'.split()):
        key=obj.shape_key_add(name=title,from_mix=False)
        key.slider_min=-1
        key.data.foreach_set('co',coords[i+2].ravel())
    totals=[len(mesh.polygons)]
    for level,ratio in enumerate([.55,.25],1):
        lod=bpy.data.objects.new(name+'_LOD'+str(level),bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get())))
        bpy.context.collection.objects.link(lod)
        bpy.context.view_layer.objects.active=lod
        mod=lod.modifiers.new('Presupuesto','DECIMATE');mod.ratio=ratio
        bpy.ops.object.modifier_apply(modifier=mod.name)
        totals.append(len(lod.data.polygons));lod.hide_set(True);lod.hide_render=True
    assert 60000>=totals[0]>totals[1]>totals[2]
    bpy.context.view_layer.objects.active=obj
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Blend'/(name+'.blend')))
    path=str(out/'FBX'/(name+'.fbx'))
    bpy.ops.export_scene.fbx(filepath=path,use_selection=True,use_mesh_modifiers=False,bake_anim=False,path_mode='COPY',embed_textures=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    model=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    assert len(model.data.shape_keys.key_blocks)==13 and len(model.data.uv_layers) and 1.55<model.dimensions.z<2.1
    print('VALIDATED',name,totals,model.dimensions.z,flush=True)
