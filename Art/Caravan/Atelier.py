"""Character staging. Uses the studio's general Form toolset and binary skin
contract. Does not open any earlier character files or call their authors."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ART=HERE.parent
ROOT=ART.parent
sys.path[:0]=[str(HERE),str(ART)]
import Form as F
from Form import *
import hashlib
proof=ROOT/'Proof/Caravan'
F.OUT=ROOT/'Assets/Moss/Caravan/Mesh'
F.OUT.mkdir(exist_ok=True)
def key(o,q,k):
    q=np.asarray(q).reshape(-1,3)
    assert o['p'].shape==q.shape
    o['key']=k;o['target']=q.copy()
    return o
def blink(o,q):return key(o,q,1)
def speech(o,q):return key(o,q,2)
def bind(o,b):
    o['joint']=b
    return o
def layer(start,b):
    for o in data[start:]:
        o.setdefault('joint',b)
def offset(start,amount,scale=(1,1,1),about=(0,0,0)):
    xf=lambda x:(x-about)*scale+np.asarray(about)+amount
    for o in data[start:]:
        o['p']=xf(o['p'])
        if 'target' in o:o['target']=xf(o['target'])
        if 'loose' in o:o['loose']=xf(o['loose'])
        if o['n'] is not None:o['n']=norm(o['n']/np.asarray(scale))
def parietal(g):
    # Narrow low temples and a broad crown with a shallower top plane.
    # Shape the scalp, fitted and loose hair and helmet in one common cage.
    # Front fittings remain circular across the change of radius.
    def turn(p):
        x,y,z=p.T
        h=-y
        t=soft(54.,145.,h)
        u=soft(100.,162.,h)
        near=soft(142.,78.,z)
        bow=(.58+.42*near)
        lateral=soft(22.,89.,abs(x))
        vel=t*bow*(.87+.13*lateral)
        x1=x*(1.+(.054 if g else .051)*vel)
        z1=z+(z+10)*(.035 if g else .04)*vel
        y1=y+(4.79 if g else 5.21)*u*bow-.96*soft(58.,104.,h)*(1.-u)
        return np.column_stack([x1,y1,z1])
    for ob in data:
        if ob['p'][:,1].min()>-54:continue
        for field in ('p','target','loose'):
            if field in ob:ob[field]=turn(ob[field])
def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def scope():
    return [name for name in ['Riko','Reg'] if '--reg' not in sys.argv and '--riko' not in sys.argv or '--'+name.lower() in sys.argv]
def skinpack(o):
    n=len(o['p'])
    buf=np.zeros((n,16),dtype='uint8')
    buf[:,0]=o.get('joint',4);buf[:,4]=255
    if 'rig' in o:buf[:,:8]=o['rig']
    if 'target' in o:
        v=np.zeros((n,4),dtype='<f2')
        v[:,:3]=(o['target']-o['p'])*[.001,-.001,-.001]
        v[:,3]=o['key']
        buf[:,8:]=v.view('uint8')
    return buf
def send(name,parts):
    fname='TravelerC'+name
    r=F.export(fname,parts)
    raw=(F.OUT/(fname+'.meshbin')).read_bytes()
    n=r['vertices']
    digest=hashlib.sha256(raw[16:16+n*40]).digest()
    binding=np.vstack(list(map(skinpack,parts)))
    assert len(binding)==n and (binding[:,4:8].sum(1)==255).all()
    (F.OUT/(fname+'Binding.bytes')).write_bytes(struct.pack('<4sII',b'BND1',n,41)+digest+binding.tobytes())
    return r
def blenderObjects(src,arm=None):
    for serial,o in enumerate(src):
        obj=F.source(o)
        obj['index']=serial
        obj['joint']=int(o.get('joint',4))
        obj['source_name']=o['name']
        if 'layout' in o:obj['matrix']=list(map(int,o['layout']))
        if 'target' in o:
            obj.shape_key_add(name='Basis',from_mix=False)
            k=obj.shape_key_add(name='Blink' if o['key']==1 else 'Speak',from_mix=False)
            q=world(o['target'])[:,[0,2,1]].copy(order='C')
            k.data.foreach_set('co',q.ravel())
            k.value=0
        if 'loose' in o:
            if not obj.data.shape_keys:obj.shape_key_add(name='Basis',from_mix=False)
            k=obj.shape_key_add(name='Free hair',from_mix=False)
            q=world(o['loose'])[:,[0,2,1]].copy(order='C')
            k.data.foreach_set('co',q.ravel())
            k.value=0
        if arm is not None:arm.attach(obj,o)
        yield obj
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    F.data.clear();F.groups.clear();F.mats.clear()
def stage(name,out,obj):
    objects=list(blenderObjects(obj))
    bpy.context.view_layer.update()
    if '--look' in sys.argv:
        import Preview
        Preview.attach(objects,obj,name)
    bpy.context.scene['asset_version']=2
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.shading.color_type='TEXTURE' if '--look' in sys.argv else 'VERTEX'
            sp.shading.type='SOLID'
            sp.shading.show_specular_highlight=False
            if any(item.name=='paint.sl' for item in bpy.context.preferences.studio_lights):
                sp.shading.studio_light='paint.sl'
            sp.clip_start=.001
            sp.region_3d.view_perspective='ORTHO'
            sp.shading.light='STUDIO'
            sp.overlay.show_overlays=False
            sp.region_3d.view_distance=.475
            sp.region_3d.view_location=(0,0,.885 if name=="Reg" else .905)
            sp.region_3d.view_rotation=(.707107,.707107,0.,0.)
    path=out/(name+('-draft' if out==proof else '')+'.blend')
    if out!=proof and path.exists():
        record=path.with_suffix('.sha256')
        if not record.exists() or fingerprint(path)!=record.read_text().strip():
            raise RuntimeError('Master was edited in Blender; use --from-master without replacing it: '+str(path))
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise IOError(str(path))
    if out!=proof:path.with_suffix('.sha256').write_text(fingerprint(path),encoding='ascii')
def read_blend(name,path):
    # Source of truth for packing manually edited quads. Read the named layers,
    # never the display atlas. Ignore scene props, visibility and preview cameras.
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    if scene.get('model')!=name or scene.get('asset_version') not in (1,2):raise ValueError(path)
    def attr(layer,key,count,width,dtype='f'):
        q=np.empty((count,width),dtype)
        layer.foreach_get(key,q.ravel())
        return q
    objects=sorted((ob for ob in scene.objects if ob.type=='MESH' and 'index' in ob),key=lambda ob:ob['index'])
    assert objects and len(set(o['index'] for o in objects))==len(objects)
    for obj in objects:
        m=obj.data
        n=len(m.vertices)
        poly=len(m.polygons)
        if not all(p.loop_total==4 for p in m.polygons):raise ValueError(obj.name+' needs quad topology')
        ids=attr(m.loops,'vertex_index',poly,4,'i')
        f=np.ascontiguousarray(ids[:,::-1])
        def positions(key=None):
            pt=attr(m.vertices if not key else key.data,'co',n,3)
            mat=np.array(obj.matrix_world)
            pt=pt@mat[:3,:3].T+mat[:3,3]
            return pt[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,1218,0]
        sk=m.shape_keys
        p=positions(None if sk is None else sk.reference_key)
        col=attr(m.color_attributes['Palette'].data,'color_srgb',n,4)[:,:3]*255.
        layer=m.uv_layers['Brush']
        uv=np.zeros((n,2))
        corners=attr(layer.data,'uv',ids.size,2)
        uv[ids.ravel()]=corners
        if not np.allclose(uv[ids.ravel()],corners,atol=1e-6):raise ValueError('Split the vertices at UV seams on '+obj.name)
        aux=attr(m.attributes["PaintData"].data,'vector',n,3)
        o=F.patch(obj.get('source_name',obj.name),p,f,col,int(obj['finish']),float(obj['contour']),obj.users_collection[0].name,uv,aux=aux[:,:2])
        if 'matrix' in obj:o['layout']=tuple(obj['matrix'])
        o['joint']=int(obj['joint'])
        if sk:
            for k in sk.key_blocks:
                if k.name=='Free hair':o['loose']=positions(k)
                elif k.name=='Blink':blink(o,positions(k))
                elif k.name=='Speak':speech(o,positions(k))
    if '--uncovered' in sys.argv or '--bare' in sys.argv:
        for o in data:
            if 'loose' in o:o['p']=o['loose']
        cutoff=6 if '--bare' in sys.argv else 9
        data[:]=[o for o in data if int(o['group'][:2])<cutoff or ('--glasses' in sys.argv and o['group'][:2]=='11')]
    if '--bare' in sys.argv or '--uncovered' in sys.argv:
        for o in data:o['aux'][:]=1.
    print('RELOADED',name,path,len(data),flush=True)
def finish(name):
    if '--ao' in sys.argv:
        import Bake
        Bake.occlusion([o for o in data if not o['group'].startswith("11")],int(sys.argv[sys.argv.index('--ao')+1]))
    if '--draft' in sys.argv:stage(name,proof,data)
    if '--master' in sys.argv:
        assert '--look' in sys.argv and '--hat' in sys.argv and '--costume' in sys.argv
        stage(name,HERE,data)
        # Export from the re-opened source, so the exact image the reviewer
        # sees is the actual editable file and not a parallel alternative.
        fresh()
        read_blend(name,HERE/(name+'.blend'))
    pieces=[o for o in data if o['kind']!=50]
    lenses=[o for o in data if o['kind']==50]
    send(name,pieces)
    if lenses:send('Lens',lenses)
    print('CARAVAN',name,len(data),'objects',np.array([o['p'].min(0) for o in data]).min(0),flush=True)
def preview():
    # This older study can still be run for archival purposes.  A portrait
    # export must never replace a full rig or its files in Assets.
    F.OUT=proof/'PortraitOutput'
    F.OUT.mkdir(exist_ok=True,parents=True)
    if '--master' in sys.argv or '--from-master' in sys.argv:
        raise RuntimeError('Full bodies now live in Art/Caravan. Use Expedition/Export.py for the active master.')
    import Faces
    for name in scope():
        g=name=='Reg'
        fresh()
        if '--from-master' in sys.argv or '--from-draft' in sys.argv:
            assert '--master' not in sys.argv and '--draft' not in sys.argv
            src=proof/(name+'-draft.blend') if '--from-draft' in sys.argv else HERE/(name+'.blend')
            read_blend(name,src)
            finish(name)
            continue
        head=Faces.Skull(g)
        head.build()
        # Temper the broad flat planes of the graphic front sheet. 
        # Give the forehead and occiput a little more air in three dimensions.
        layer(0,4)
        j=len(data)
        # The sternomastoid plane fans out under the pinna, with a short
        # transition from the submental region into the anterior throat.
        def stem(p,a,v):
            yy=p[:,:,1]
            p[:,:,2]+=(6.9*soft(94.,54.,yy)+3.8*soft(82.,55.,yy))*soft(.22,.99,np.cos(a))
            p[:,:,0]*=(1. if g else .927)
            ridge=np.exp(-((np.abs(np.sin(a))-.93+.19*soft(63.,115.,yy))/.183)**2)
            p[:,:,0]*=1.+.028*ridge*soft(36.,77.,yy)*soft(127.,97.,yy)
            return p
        loft('Throat',[(-5,41,-3,46),(25,41,-3,44),(44,39.5,-.7,42),
            (56,37.22,3.2,40.1),(69,32.51,5.18,37.51),(80.83,29.76,4.15,34.12),
            (93.25,28.57,1.9,32.2),(107.,30.17,-2.32,32.51),(114.,32.28,-3,34),
            (115.,32.32,-3,34.13),(115.3,31.,-3.,33.),(115.5,22.,-3,24.),
            (115.6,.01,-3,.01)],head.skin,2,.69,'05 Neck',seg=54,k=4,fn=stem)
        layer(j,3)
        if '--costume' in sys.argv:
            import Headdress
            Headdress.make(head)
        parietal(g)
        offset(0,[0.,head.y0,0.],[.94 if g else .932,1.,1.026])
        for o in data:
            if o['kind'] in [42,43]:o['uv'][:]=o['p'][:,:2]-[0,head.y0]
        finish(name)
if __name__=='__main__':preview()
