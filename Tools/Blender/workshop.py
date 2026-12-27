"""Non-destructive input and procedural helpers for Ten Fe. No web services."""
import bpy, numpy as np
from forge import unwrap, instance, audit

def from_mask(path, height, rows=48, sides=24):
    """Revolve the outer silhouette of a centred, white-on-black orthographic reference."""
    img=bpy.data.images.load(str(path))
    w,h=img.size
    pixels=np.empty(w*h*4,dtype=np.float32)
    img.pixels.foreach_get(pixels)
    mask=pixels.reshape(h,w,4)[:,:,0]>.45
    valid=np.where(mask.any(axis=1))[0]
    if len(valid)<2: raise ValueError('No continuous profile')
    first,last=valid[0],valid[-1]
    verts=[]
    for y in np.unique(np.linspace(first,last,rows).astype(int)):
        xs=np.where(mask[y])[0]
        if not len(xs): raise ValueError('Disconnected profile')
        r=(xs[-1]-xs[0]+1)*.5*height/(last-first)
        for t in np.arange(sides)*2*np.pi/sides:
            verts.append((r*np.cos(t),r*np.sin(t),height*(y-first)/(last-first)))
    faces=[(i+j,i+(j+1)%sides,i+sides+(j+1)%sides,i+sides+j)
           for i in range(0,len(verts)-sides,sides) for j in range(sides)]
    faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
    m=bpy.data.meshes.new('Profile')
    m.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new('Profile',m)
    bpy.context.collection.objects.link(obj)
    bevel=obj.modifiers.new('Highlight','BEVEL')
    bevel.width=.004*height
    bevel.segments=2
    return obj

def copy_for_edit(obj):
    other=instance(obj,obj.location)
    other.data=obj.data.copy()
    return other

def static_lods(source, kind, ratios=(1,.55,.25)):
    """Evaluate modifiers on independent static copies. Keep the artist source intact."""
    if source.find_armature() or source.data.shape_keys:
        raise ValueError('Use authored deformation LODs instead')
    result=[]
    previous=float('inf')
    bpy.ops.object.select_all(action='DESELECT')
    for i,ratio in enumerate(ratios):
        assert 0<ratio<=1
        obj=copy_for_edit(source)
        obj.name=source.name+'_LOD'+str(i)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        if ratio<1:
            obj.modifiers.new('Reduction','DECIMATE').ratio=ratio
        bpy.ops.object.convert(target='MESH')
        if not obj.data.uv_layers.active: unwrap(obj)
        count=audit(obj,kind)['triangles']
        assert count<previous
        previous=count
        obj.select_set(False)
        result.append(obj)
    return result

def terrain(size=16, resolution=96, amplitude=.65):
    """Grid and noise displacement as editable Geometry Nodes, with a fixed triangle cap."""
    if not 2<=resolution<=127: raise ValueError('Terrain budget exceeded')
    obj=bpy.data.objects.new('Ground',bpy.data.meshes.new('Ground'))
    bpy.context.collection.objects.link(obj)
    group=bpy.data.node_groups.new('Basalt relief','GeometryNodeTree')
    obj.modifiers.new('Terrain','NODES').node_group=group
    group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n=group.nodes.new(kind)
        n.location=(x,y)
        return n
    grid=node('GeometryNodeMeshGrid',-400,300)
    for a in ['X','Y']:
        grid.inputs['Size '+a].default_value=size
        grid.inputs['Vertices '+a].default_value=resolution
    noise=node('ShaderNodeTexNoise',-600,0)
    noise.inputs['Scale'].default_value=.6
    pos=node('GeometryNodeInputPosition',-820,0)
    scale=node('ShaderNodeMath',-380,0)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=amplitude
    vec=node('ShaderNodeCombineXYZ',-180,0)
    setpos=node('GeometryNodeSetPosition',50,300)
    out=node('NodeGroupOutput',300,300)
    for a,b in [(pos.outputs[0],noise.inputs['Vector']),(noise.outputs['Fac'],scale.inputs[0]),
                (scale.outputs[0],vec.inputs['Z']),(vec.outputs[0],setpos.inputs['Offset']),
                (grid.outputs[0],setpos.inputs['Geometry']),(setpos.outputs[0],out.inputs[0])]:
        group.links.new(a,b)
    return obj

def patina(folder, n=512):
    """Seamless tileable maps for Standard. Import MetalSmooth as linear, not sRGB."""
    assert n in (256,512,1024,2048)
    rng=np.random.default_rng(63)
    y,x=np.indices((n,n),dtype=np.float32)*2*np.pi/n
    v=sum(np.sin(x*a+y*b+rng.random()*6.28) for a,b in [(3,4),(5,2),(8,-5),(12,7),(31,11),(61,-33)])
    pat=np.clip(.42+.15*v+.07*rng.normal(size=(n,n)),0,1)
    for name,values in [('BronzeColor',(.76-.55*pat,.48+.04*pat,.21+.24*pat,np.ones_like(pat))),
                        ('MetalSmooth',(.89-.6*pat,pat*0,pat*0,.72-.42*pat))]:
        img=bpy.data.images.new(name,n,n,alpha=True)
        img.colorspace_settings.name='Non-Color' if name=='MetalSmooth' else 'sRGB'
        img.alpha_mode='CHANNEL_PACKED'
        img.pixels.foreach_set(np.stack(values,axis=-1).astype('f').ravel())
        img.filepath_raw=str(folder/(name+'.png'))
        img.file_format='PNG'
        img.save()

