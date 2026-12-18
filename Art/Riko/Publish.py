"""Unity MSH1/BND1 export. Derived levels retain original knots and colours."""
from Kit import *
import hashlib
import Rigging as rig
from Levels import reduced
import Bake

def baked(src,steps=14):
    # Use the same Blender BVH lit-distance basis as the other traveller.
    # Enamel, glass, eye windows and interior lips don't cast large black spots.
    Bake.D=HERE
    parts=[o for o in src if o['kind'] not in (11,12,21,29)]
    Bake.occlusion(parts,steps)
    for o in parts:
        if o['kind']==22:o['aux']=.34+.66*o['aux']
        elif o['kind'] in (8,23):o['aux']=.166+.834*o['aux']
        elif o['kind'] in (2,3):o['aux']=.195+.805*o['aux']
        elif o['group'] in (GLOVE,FINGER):o['aux']=.12+.88*o['aux']

def lower(src,level):
    items=[]
    for o in src:
        name,kind=o['name'],o['kind']
        if level==2 and name.startswith('Fine •'):continue
        # The arm and cuff share a tight opening. Keep their support rings
        # at every distance so the last sample of an arm swing stays inside.
        if name in ('Elbow skin', 'Sleeve • upper', 'Rounded cuff with return'):
            items.append(o);continue
        if 'layout' not in o or 'channel' in o or o['kind']==29:
            items.append(o);continue
        h,w,loop,closed=o['layout']
        original=quads(h,w,loop,closed)
        rev=np.array_equal(o['f'],original[:,::-1])
        if not loop or (not rev and not np.array_equal(o['f'],original)):
            items.append(o);continue
        profile=o['p'].reshape(h,w,3)
        tol=(.668,1.42)[level-1]
        if kind in (8,23,6,13,10,2):tol*=.821
        thin=np.max(o['ink'])<.08
        if thin:tol*=1.21
        ii=reduced(profile,closed,tol,4 if closed else 2)
        jj=reduced(np.swapaxes(profile,0,1),True,tol,3 if thin or level==2 else 5)
        # A geometrically straight calf or shoulder still needs bend rings.
        if o['bind'].split('.')[0] in ('Arm','Sleeve','Stocking','Tail','Boot','Jacket'):
            ii=np.unique(np.r_[ii,0:h:(2+level),h-1])
        f=quads(len(ii),len(jj),loop,closed)
        ix=np.arange(h*w).reshape(h,w)[ii,:][:,jj].ravel()
        b=o.copy()
        for k in ('p','c','uv','aux','packed'):b[k]=o[k][ix].copy()
        if np.ndim(o['ink'])>0:b['ink']=o['ink'][ix].copy()
        b['n']=normalise(o)[ix].copy()
        b['f']=f[:,::-1] if rev else f
        b['layout']=(len(ii),len(jj),loop,closed)
        items.append(b)
    return items

def save_level(stem,src):
    # In the editable master the tails are standard combed hair. Mark only
    # their look in the Unity vertex payload. Palette, ring order, rig, LOD
    # selection and the already measured skin transition stay byte-identical.
    src=[dict(o,kind=24) if o['kind']==8 and o['group']==TAIL else o for o in src]
    rs=export(stem,src)
    # Triangle provenance for checking moving garments on every detail level.
    notes=[]
    end=0
    for o in src:
        end+=len(triangles(o['f']))
        notes.append(str(end)+'|'+o['bind']+'|'+o['name']+'|'+o['group'])
    assert end==rs['triangles']
    (PROOF/(stem+'.slices')).write_text('\n'.join(notes)+'\n',encoding='utf-8')
    mesh=APP/(stem+'.meshbin')
    with mesh.open('rb') as file:
        tag,n,tris,stride=struct.unpack('<4sIII',file.read(16))
        assert tag==b'MSH1' and stride==40 and n==rs['vertices']
        raw=file.read(n*stride)
    sig=hashlib.sha256(raw).digest()
    out=[]
    for o in src:
        w=o['packed']
        v=np.zeros((len(w),4),'<f2')
        if 'channel' in o:
            v[:,3]=o['channel']
            v[:,:3]=world(o['shape'])-world(o['p'])
        assert np.isfinite(v).all()
        out.append(np.concatenate((w,v.view('u1')),axis=1))
    allv=np.concatenate(out)
    assert allv.shape==(n,16)
    assert (allv[:,:4]<41).all() and (allv[:,4:8].sum(1)==255).all()
    bind=APP/(stem+'Binding.bytes')
    bind.write_bytes(struct.pack('<4sII',b'BND1',n,len(rig.bones))+sig+allv.tobytes())
    rs['meshHash']=rig.signature(mesh)
    rs['bindHash']=rig.signature(bind)
    return rs

def publish(src):
    opaque=[o for o in src if o['kind']!=29]
    lens=[o for o in src if o['kind']==29]
    info=[]
    for lod,suffix in enumerate(('','Walk','Hill')):
        q=opaque if not lod else lower(opaque,lod)
        info.append(save_level('TravelerRiko'+suffix,q))
    info.append(save_level('TravelerRikoLens',lens))
    summary=dict(master=rig.signature(HERE/'Riko.blend'),bones=rig.bones,meshes=info,
        blink=sum(o.get('channel')==1 for o in src),smile=sum(o.get('channel')==2 for o in src))
    (HERE/'Bind.json').write_text(json.dumps(summary,indent=2,default=lambda o:o.tolist()),encoding='utf8')
    return summary

def make(src):
    rig.check_master()
    baked(src,14)
    rig.make_master(src)
    return rig.from_master()