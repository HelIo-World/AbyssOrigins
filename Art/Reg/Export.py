"""Build and export the one editable master. Re-export hand edits with --reuse.

Blender 4.5 in a background process, from the project root:
    blender -b -t 3 --python-exit-code 2 -P Art/Reg/Export.py
    blender -b -t 3 --python-exit-code 2 -P Art/Reg/Export.py -- --reuse
All three MSH1 meshes and their BND1 bindings are read from the saved scene.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Bench import *
from Dimensions import bones
from InspectReg import gather,arg
from Levels import reduced
import Distance
import Bake
from mathutils import Vector,Matrix
STAGE=HERE/'cache'
MASTER=HERE/'Reg.blend'
LOCK=HERE/'Reg.sha256'
INDEX=HERE/'Bind.json'
BIND=np.dtype([('j','u1',4),('w','u1',4),('target','<f2',4)])
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def quantize(o,joints):
    num=len(o['p']);b=np.zeros(num,BIND)
    J={e['label']:i for i,e in enumerate(joints)}
    if 'weights' in o:
        idx=np.array([J[k] for k in o['weights']])
        arr=np.stack([np.broadcast_to(w,(num,)) for w in o['weights'].values()],1)
        assert np.isfinite(arr).all() and arr.min()>-1.e-5,o['name']
        col=np.argsort(-arr,axis=1,kind='stable')[:,:4]
        v=np.take_along_axis(arr,col,1)
        assert np.all(v.sum(1)>1.e-6),o['name']
        v=np.clip(v,0.,1.)
        v/=v.sum(1)[:,None]
        quant=np.rint(v*255).astype('i');quant[:,0]+=255-quant.sum(1)
        b['w'][:,:len(col.T)]=quant
        b['j'][:,:len(col.T)]=np.where(quant>0,idx[col],0)
    else:
        b['j'][:,0]=J[o['joint']]
        b['w'][:,0]=255
    assert 'shut' not in o or 'smile' not in o
    for name,kind in (('shut',1),('smile',2)):
        if name in o:
            b['target'][:,:3]=o[name]*[.001,-.001,-.001]
            b['target'][:,3]=kind
    assert np.all(b['w'].sum(1)==255)
    return b
def build_arm(joints):
    rig=bpy.data.armatures.new('Reg • socket pivots')
    root=bpy.data.objects.new('Reg',rig)
    bpy.context.scene.collection.objects.link(root);bpy.context.view_layer.objects.active=root
    root.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    made=[]
    for j in joints:
        pivot=rig.edit_bones.new(j['label'])
        pivot.head=Vector(j['at'][[0,2,1]])
        pivot.tail=Vector(j['end'][[0,2,1]])
        if j['parent']!=-1:pivot.parent=made[j['parent']]
        made.append(pivot)
    bpy.ops.object.mode_set(mode='OBJECT')
    for i,j in enumerate(joints):
        b=rig.bones[j['label']]
        b['slot']=i
        group='Balance' if i<5 else ('Foot' if i<13 else ('Fingers and arm' if i<25 else 'Cloth'))
        if group not in rig.collections:rig.collections.new(group)
        rig.collections[group].assign(b)
    root['id']='Reg • fourth stratum / both prostheses intact'
    root.show_in_front=False;rig.display_type='STICK'
    root.select_set(False)
    return root
def build_source():
    if MASTER.exists() and (not LOCK.exists() or sha(MASTER)!=LOCK.read_text().strip()):
        raise RuntimeError('Reg.blend has artist edits. Use --reuse to keep and export them.')
    gather();configure()
    rig=bones()
    arm=build_arm(rig)
    for o in data:
        b=quantize(o,rig)
        obj=source(o)
        obj['serial']=o['code']
        obj['region']=o['group']
        if 'layout' in o:obj['stations']=tuple(int(v) for v in o['layout'])
        if o.get('keep'):obj['lock']=True
        obj.parent=arm
        # Weight batches are exact multiples of 1/255, including the
        # largest influence's quantisation correction.
        v,slot=np.where(b['w']>0)
        j=b['j'][v,slot].astype('i');w=b['w'][v,slot].astype('i')
        bins=256*j+w;indices=bins.argsort()
        key,start,count=np.unique(bins[indices],return_index=True,return_counts=True)
        layers={}
        for key_,l,n in zip(key,start,count):
            k,c=divmod(int(key_),256)
            if k not in layers:layers[k]=obj.vertex_groups.new(name=rig[k]['label'])
            layers[k].add(v[indices[l:l+n]].tolist(),c/255.,'REPLACE')
        for field,name in (('shut','Blink'),('smile','Smile')):
            if field in o:
                obj.shape_key_add(name='Basis',from_mix=False)
                k=obj.shape_key_add(name=name,from_mix=False)
                coords=world(o['p']+o[field])[:,[0,2,1]]
                k.data.foreach_set('co',np.ascontiguousarray(coords,'f').ravel())
        skin=obj.modifiers.new('41 • Reg','ARMATURE')
        skin.object=arm;skin.use_deform_preserve_volume=False
        if o['kind']==34:
            shader=obj.data.materials[0].node_tree.nodes.get('Principled BSDF')
            shader.inputs['Roughness'].default_value=.30;shader.inputs['Metallic'].default_value=.48
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.display.shading.color_type='VERTEX'
    scene.view_settings.view_transform='Standard'
    scene['orientation']='Front -Y, vertical +Z. One Blender unit = one metre.'
    scene['expression']='Blink / Smile. Iris shape is painted in real time by SunEye.hlsl.'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.color_type='VERTEX'
                space.shading.show_cavity=True
                space.shading.show_specular_highlight=False
                space.region_3d.view_rotation=Vector([0.,1.,0.]).to_track_quat('-Z','Y')
                space.region_3d.view_location=(0,0,.68)
                space.region_3d.view_distance=2.24
                space.region_3d.view_perspective='ORTHO'
    result=bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True)
    assert 'FINISHED' in result and MASTER.is_file()
    LOCK.write_text(sha(MASTER)+'\n',encoding='ascii')
def get(array,n,key,dtype='f'):
    out=np.empty((len(array),n),dtype)
    array.foreach_get(key,out.ravel())
    return out
def read_source():
    data.clear()
    bpy.ops.wm.open_mainfile(filepath=str(MASTER),load_ui=False)
    arm=bpy.data.objects['Reg']
    assert np.allclose(np.asarray(arm.matrix_world),np.eye(4)), 'Apply transforms on Reg armature'
    rig=[]
    for i,b in enumerate(sorted(arm.data.bones,key=lambda x:x['slot'])):
        assert b['slot']==i,b.name
        rig.append(dict(label=b.name,parent=-1 if not b.parent else b.parent['slot'],
           at=np.asarray(b.head_local)[[0,2,1]],end=np.asarray(b.tail_local)[[0,2,1]]))
    assert len(rig)==41 and all(j['parent']<i for i,j in enumerate(rig))
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for obj in sorted(objects,key=lambda o:o['serial']):
        m=obj.data;w=np.asarray(obj.matrix_world)
        assert np.linalg.det(w[:3,:3])>0,obj.name
        def points(vertices):
            p=get(vertices,3,'co')@w[:3,:3].T+w[:3,3]
            return p[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,HEIGHT,0]
        p=points(m.vertices)
        indices=get(m.loops,1,'vertex_index','i').ravel()
        if (len(indices)%len(m.polygons)==0 and len(indices)//len(m.polygons) in (3,4) and
                np.all(get(m.polygons,1,'loop_start','i').ravel()==np.arange(len(m.polygons))*(len(indices)//len(m.polygons)))):
            f=indices.reshape(len(m.polygons),-1)[:,::-1].copy()
        else:f=get(m.loop_triangles,3,'vertices','i')[:,::-1].copy()
        c=get(m.color_attributes['Palette'].data,4,'color_srgb')[:,:3]*255.
        a=get(m.attributes['PaintData'].data,3,'vector')
        uv=np.zeros((len(p),2),'f')
        uv[indices]=get(m.uv_layers['Brush'].data,2,'uv')
        o=dict(name=obj.name,code=obj['serial'],group=obj['region'],p=p,f=f,c=c,ink=a[:,2],
            kind=obj['finish'],uv=uv,aux=a[:,:2],keep=obj.get('lock',False),n=None)
        if m.has_custom_normals:
            N=np.zeros((len(p),3),'f')
            np.add.at(N,indices,get(m.corner_normals,3,'vector'))
            o['n']=norm((N@np.linalg.inv(w[:3,:3]))[:,[0,2,1]]*[1,-1,-1])
        if 'stations' in obj:o['layout']=tuple(obj['stations'])
        groups={g.name:np.zeros(len(p)) for g in obj.vertex_groups}
        names=[g.name for g in obj.vertex_groups]
        for i,v in enumerate(m.vertices):
            for g in v.groups:groups[names[g.group]][i]=g.weight
        o['weights']=groups
        if m.shape_keys:
            for key,label in (('Blink','shut'),('Smile','smile')):
                if key in m.shape_keys.key_blocks:
                    o[label]=points(m.shape_keys.key_blocks[key].data)-p
        o['binding']=quantize(o,rig)
        data.append(o)
    return rig
def reduce_lod(src,level):
    # Samples are a subset of the master, including the exact authored
    # normal, contact values, vertex palette and the four bone weights.
    out=[]
    for o in src:
        h,w,loop,wrap=o.get('layout',(0,0,0,0))
        pattern=Distance.has_pattern(o)
        if 'Cranium •' in o['name'] and 'smile' in o:
            out.append(Distance.skull(o,level));continue
        # The thin terminal rings close over the last cornea samples even
        # in profile. Keep those rings on the distant silhouette.
        if o['group']==EYE and o['kind']==12 and 'shut' in o and level>0:
            out.append(o);continue
        if not w or h*w!=len(o['p']) or (o.get('keep') and not pattern) or o['group']==LIP or 'Cheek plate' in o['name']:
            out.append(o);continue
        f=quads(h,w,loop,wrap)
        rev=np.array_equal(f[:,::-1],o['f'])
        if not rev and not np.array_equal(f,o['f']):
            out.append(o);continue
        p=o['p'].reshape(h,w,3)
        tol=(.61,1.38)[level]
        if o['group'] in (EYE,HEAD,GLASS):tol*=.682
        if pattern:
            I,J=Distance.sections(o,p,level,tol)
        elif o['group']==CAPE:
            # All sewn edges have identical indices on both layers,
            # including on the irregular last two rows.
            I=np.unique(np.r_[0:h:(2+level),max(0,h-2),h-1])
            if h==50:I=np.union1d(I,np.arange(16,27))
            J=np.arange(w)
        elif o['kind']==31:
            I=np.unique(np.r_[0:h:(2+level),h-1]);J=np.unique(np.r_[0:w:(2+level),w-1])
        else:
            I=reduced(p,wrap,tol,4 if wrap else 2)
            J=reduced(p.swapaxes(0,1),loop,tol,3 if level==1 and loop else 4)
        idx=np.arange(h*w).reshape(h,w)[I,:][:,J].ravel()
        f=quads(len(I),len(J),loop,wrap)
        x=Distance.project(o,idx,f[:,::-1].copy() if rev else f)
        x['layout']=(len(I),len(J),loop,wrap)
        out.append(x)
    return out
def publish(meshes):
    for stem,src in meshes:
        meta=export(stem,src);payload=np.concatenate([p['binding'] for p in src])
        size=len(payload)
        assert meta['vertices']==size
        packet=(STAGE/(stem+'.meshbin')).read_bytes()
        sig=hashlib.sha256(packet[16:16+size*40]).digest()
        sidecar=struct.pack('<4sII',b'BND1',size,41)+sig+payload.tobytes()
        (STAGE/(stem+'Binding.bytes')).write_bytes(sidecar)
        yield dict(**meta,binding=sig.hex())
def main():
    STAGE.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    F.OUT=STAGE
    if '--reuse' not in sys.argv:build_source()
    rig=read_source()
    from Penumbra import tint
    mask=tint(data,STAGE)
    steps=int(arg('--ao','14'))
    if steps:Bake.occlusion([o for o in data if o['kind'] not in (31,33)],steps)
    detail=[('TravelerReg',list(data)),('TravelerRegWalk',reduce_lod(data,0)),('TravelerRegHill',reduce_lod(data,1))]
    records=list(publish(detail))
    assert records[0]['triangles']>records[1]['triangles']>records[2]['triangles']
    for stem,src in detail:
        for postfix in ('Binding.bytes','.meshbin'):
            f=stem+postfix
            if not (OUT/f).exists() or sha(OUT/f)!=sha(STAGE/f):(STAGE/f).replace(OUT/f)
    spit(INDEX,dict(joints=rig,meshes=records))
    spit(PROOF/'source.json',dict(sha256=sha(MASTER),sections=report(),mesh=records,contact=steps,
        pieces=len(data),face_field=mask,smile=sum('smile' in o for o in data),blink=sum('shut' in o for o in data)))
if __name__=='__main__':main()
