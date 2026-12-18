"""Compile the active Blender master for the single shared Unity mesh renderer.
Runs only on the evaluated copy. Lids and oral controls keep matching vertex order.
No simplification is applied to the editable master or to a blend shape at runtime.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
from mathutils.bvhtree import BVHTree
from collections import Counter
import hashlib,struct,time,json
import Play
args=sys.argv[sys.argv.index('--')+1:]
name=args[0];mr=name=='Reg'
master=(proof/'Caliper' if 'caliper' in args else proof/'Reed' if 'reed' in args else proof/'Gaze' if 'stage' in args else root/'Art/Caravan')/(name+'.blend')
trial=next((a[8:] for a in args if a.startswith('--proof=')),None)
if trial is not None:
    if not trial.isidentifier():raise ValueError('Expected one named proof folder')
    master=proof/trial/(name+'.blend')
src=hashlib.sha256(master.read_bytes()).hexdigest()
if src!=master.with_suffix('.sha256').read_text().strip():raise ValueError('Master was edited. Inspect changes before exporting.')
out=master.parent/('Compiled'+name) if trial or 'stage' in args or 'reed' in args or 'caliper' in args else proof/('Compiled'+name)
out.mkdir(exist_ok=True)
vertex=np.dtype([('p','<f4',3),('n','<f4',3),('rgba','u1',4),('paint','<f2',4),('data','<f2',2)])
def read(x,key,n,typ='f'):
    a=np.empty((len(x),n),typ);x.foreach_get(key,a.ravel())
    return a
def coord(o):
    p=read(o.data.vertices,'co',3)
    m=np.array(o.matrix_world)
    return (p@m[:3,:3].T+m[:3,3])[:,[0,2,1]]
def disp(o):
    if not o.data.shape_keys:return False
    return any(v.name in ('Speak','Blink') for v in o.data.shape_keys.key_blocks)
def geom(g):
    return int(g.users_collection[0].name[:2])
def kind(o):
    g=geom(o)
    if 'channel' in o:return int(o['channel'])
    if mr and g==22:return 48
    if mr and g in (4,20,50) and (g==4 or o.active_material.get('surface')=='skin'):return 58
    if mr and g==30 and o.active_material.get('surface')=='iron':return 55
    if g==1:return 41 if mr else 40
    if g in [2,3]:return 11
    if 'finish' in o:return int(o['finish'])
    if g in [6,7,8]:return 46 if mr else 45
    s=o.active_material.get('surface')
    return dict(skin=51,cotton=53,leather=54,nubuck=54,iron=13,brass=10,enamel=52,linen=53,
        ink=11,hair=46 if mr else 45,glass=10,light=12).get(s,4)
def dye(o,me,v):
    m=o.active_material;pal=me.color_attributes.get('Palette')
    co=read(pal.data,'color',4)[:,:3] if pal and pal.domain=='POINT' else np.tile(m.diffuse_color[:3],(len(v),1))
    if m.name.startswith('Expedition  /'):
        for node in m.node_tree.nodes:
            if node.type=='VALTORGB':co*=np.array(node.color_ramp.elements[-1].color[:3])
    c=np.clip(co,0,1)
    v['rgba'][:,:3]=np.rint(255*np.where(c<=.0031308,c*12.92,1.055*c**(1./2.4)-.055))
    v['rgba'][:,3]=255
    tex=v['paint']
    if me.uv_layers.get('Brush'):
        indices=read(me.loops,'vertex_index',1,'i').ravel()
        tex[indices,:2]=read(me.uv_layers['Brush'].data,'uv',2)
    else:
        x,y,z=v['p'].T
        tex[:,0]=x*4.1+z*2.7+.48;tex[:,1]=y*2.67+z*1.4
    k=kind(o);tex[:,2]=k
    tex[:,3]=min(.9,float(o.get('line',0))*(.86 if k in (40,41) else 1.08))
    if k in (45,46):tex[:,3]*=.94
def influences(o,me,joints):
    # Blender evaluates mirror, solidify and smooth weights before packing.
    n=len(me.vertices);states=np.zeros((n,16),'B')
    links=[joints[g.name] for g in o.vertex_groups]
    if len(links)==1:
        states[:,0]=links[0];states[:,4]=255
        return states
    blend=np.zeros((n,len(links)))
    for i,v in enumerate(me.vertices):
        for g in v.groups:blend[i,g.group]=g.weight
    dims=min(4,len(links))
    j=np.argsort(-blend,axis=1,kind='stable')[:,:dims]
    w=blend[np.arange(n)[:,None],j].astype(float)
    sums=w.sum(1,keepdims=True)
    if sums.min()<1.e-6:raise ValueError('Unweighted '+o.name)
    m=np.rint(w*255/sums).astype(int);m[:,0]+=255-m.sum(1)
    states[:,:dims]=np.take(links,j)
    states[:,4:4+dims]=m
    return states
def geometry(o,graph,joints):
    b=o.evaluated_get(graph);me=b.data
    me.calc_loop_triangles()
    ids=read(me.loop_triangles,'vertices',3,'i')
    v=np.empty(len(me.vertices),vertex)
    p=coord(b)
    v['p']=p
    M=np.array(b.matrix_world)[:3,:3]
    v['n']=norm(read(me.vertices,'normal',3)@np.linalg.inv(M))[:,[0,2,1]]
    a,b,c=p[ids[:,0]],p[ids[:,1]],p[ids[:,2]]
    test=np.sum(v['n'][ids].mean(1)*np.cross(b-a,c-a))
    if test<0:ids=ids[:,::-1]
    dye(o,me,v);v['data']=1.
    sk=influences(o,me,joints)
    # Grip is exclusive to rigid mechanical links. Use their pose in rest
    # space after LOD reduction, so all three distances use the same hinges.
    if 'grip_end' in o:
        m=np.asarray(o['grip_end']).reshape(4,4)
        q=p[:,[0,2,1]]
        delta=q@m[:3,:3].T+m[:3,3]-q
        target=sk[:,8:].view('<f2')
        target[:,:3]=delta[:,[0,2,1]]
        target[:,3]=3.
    elif 'grip_fold' in o:
        # Bending the fingertips before decimation changes vertex correspondence.
        # Evaluate the same curl on each retained point of the relaxed glove.
        from Scout import close_glove
        q=p[:,[0,2,1]]
        delta=close_glove(q,*o['grip_fold'])-q
        target=sk[:,8:].view('<f2')
        target[:,:3]=delta[:,[0,2,1]]
        target[:,3]=3.
    return v,ids,sk
def ambient(V,F,rays):
    # Measured once in local rest space. Keep fine occlusion in contact areas
    # and a broader ambient term, with a soft limit on the face.
    pid=V['paint'][:,2]
    occluder=(pid!=11)&(pid!=12)&(pid!=50)
    active=occluder&(V['paint'][:,3]>.045)
    idx=np.where(active)[0]
    triangles=F[active[F[:,0]]]
    p=V['p'].astype(float)*1000
    tree=BVHTree.FromPolygons(p.tolist(),triangles.tolist(),all_triangles=True)
    radiance=np.ones((len(V),2))
    for start in range(0,len(idx),32000):
        batch=idx[start:start+32000]
        n=V['n'][batch]
        org=[Vector(u) for u in (p[batch]+n*.82)]
        t=norm(np.cross(n,np.where((abs(n[:,1])>.9)[:,None],[0.,0.,1.],[0.,1.,0.])))
        bi=np.cross(n,t)
        vis=np.zeros((len(n),2))
        cast=tree.ray_cast
        for i in range(rays):
            u=(i+.37)/rays
            ang=i*2.399963
            w=n*sqrt(1.-u)+(cos(ang)*t+sin(ang)*bi)*sqrt(u)
            z=np.fromiter((cast(pt,Vector(dir),123.)[3] or 123. for pt,dir in zip(org,w)),float,len(n))
            vis[:,0]+=smooth(.17,16.,z)
            vis[:,1]+=smooth(.6,112.,z)
        radiance[batch]=vis/rays
    a,b=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])).T
    k=np.r_[a,b];t=np.r_[b,a];size=np.maximum(1,np.bincount(k,minlength=len(V)))
    for _ in range(3):
        ref=np.column_stack([np.bincount(k,weights=u[t],minlength=len(V))/size for u in radiance.T])
        radiance=radiance*.47+ref*.53
    V['data']=np.clip(.124+.876*radiance,0.,1.)
def save(part,items,rays):
    path=out/('TravelerC'+part)
    vs=[];fs=[];ws=[];count=0
    for vv,ff,ww in items:
        fs.append(ff+count);vs.append(vv);ws.append(ww)
        count+=len(vv)
    v=np.concatenate(vs);ws=np.concatenate(ws)
    f=np.ascontiguousarray(np.concatenate(fs),'<i4')
    if not np.isfinite(v['p']).all() or not np.isfinite(v['n']).all() or not np.isfinite(v['paint']).all():raise ValueError(part)
    if not np.all(ws[:,4:8].sum(1)==255):raise ValueError('Bad weights')
    if rays and part!='Lens':ambient(v,f,rays)
    hdr=struct.pack('<4sIII',b'MSH1',len(v),len(f),40)
    path.with_suffix('.meshbin').write_bytes(hdr+v.tobytes()+f.tobytes())
    hdr=struct.pack('<4sII',b'BND1',len(v),41)
    (out/(path.name+'Binding.bytes')).write_bytes(hdr+hashlib.sha256(v.tobytes()).digest()+ws.tobytes())
    low=v['p'].min(0);high=v['p'].max(0)
    print('Output',part,len(v),'vertices',len(f),'triangles',np.round(low,4),np.round(high,4),flush=True)
    return dict(file=path.name,vertices=len(v),triangles=len(f),minimum=low.tolist(),maximum=high.tolist())
def drop(o,level):
    if level==0:return False
    if level==2 and o.get('inset_fiber'):return True
    n=o.name.lower()
    if any(i in n for i in ['stitch','thread','puncture','fleck','lining dot','hole punch','pick','punch','welt nick','loop scratch']):return True
    if level==2 and any(i in n for i in ['tip shine','top stitch','side seam','crease','foredart','hinge','rivets','rivet','fluting','faint','tread block','socket head','tab pin']):return True
    return False
def trim_eye(o,v,f,w,level):
    # Preserve the painted iris rings at their exact radii. All levels keep
    # the same glints, accents and the same blink control.
    n=o.name
    shape=None
    if n.startswith('Iris ') and len(v)==80*48:
        shape=(48,80)
        y=np.array([[0,4,8,11,14,17,20,22,24,26,28,30,32,34,36,38,40,41,42,43,44,47],
           [0,4,8,12,16,21,25,29,31,34,37,40,41,42,43,44,47],
           [0,7,15,20,25,30,34,38,41,42,44,47]][level])
        every=[56,42,32][level]
    elif n.startswith('Pupil ') and len(v)==16*48:
        shape=(16,48);y=np.array([0,5,10,15]);every=[32,24,18][level]
    elif n.startswith('Window light') and len(v)==6*32:
        shape=(6,32);y=np.array([0,2,5]);every=[22,16,12][level]
    if shape is None:return v,f,w
    x=np.rint(np.arange(every)*shape[1]/every).astype(int)
    ids=(y[:,None]*shape[1]+x).ravel()
    v,w=v[ids],w[ids]
    field=np.arange(len(v),dtype=int).reshape(-1,every)
    a=field[:-1].ravel();b=np.roll(field,-1,axis=1)[:-1].ravel()
    f=np.vstack((np.c_[a,b,b+every],np.c_[a,b+every,a+every]))
    u,t,r=v['p'][f[:,0]],v['p'][f[:,1]],v['p'][f[:,2]]
    if np.sum(np.cross(t-u,r-u)*v['n'][f[:,0]])<0:f=f[:,::-1]
    return v,f,w
def reduce_weave(o,v,f,w,level):
    # Strip topology of the five sewn patches. Identical sampling along
    # shared lines at each level avoids cracks after skinning.
    rows=58
    if not o.name.startswith('Breeches  /') or len(v)%rows:return v,f,w
    m=len(v)//rows
    cut=lambda count,scale:np.unique(np.rint(np.linspace(0,count-1,max(3,round(count*scale)))).astype(int))
    a=cut(rows,[.88,.68,.42][level])
    b=cut(m,[.83,.591,.447][level])
    idx=(a[:,None]*m+b).ravel()
    v,w=v[idx],w[idx]
    field=np.arange(len(v),dtype=int).reshape(-1,len(b))
    low=field[:-1,:-1].ravel()
    right=low+1;high=low+len(b)
    F=np.vstack((np.c_[low,right,high+1],np.c_[low,high+1,high]))
    u,t,r=v['p'][F[:,0]],v['p'][F[:,1]],v['p'][F[:,2]]
    if np.sum(np.cross(t-u,r-u)*v['n'][F[:,0]])<0:F=F[:,::-1]
    return v,F,w

def prepare(level):
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    A.root=next(c for c in bpy.context.scene.collection.children if 'Expedition' in c.name)
    for c in A.root.children:
        if c.name.startswith('94'):c.hide_viewport=True
    rig=next(o for o in A.root.all_objects if o.type=='ARMATURE')
    bones=sorted(rig.data.bones,key=lambda b:int(b['index']))
    joints={b.name:int(b['index']) for b in bones}
    rigTable={'joints':[dict(x=b.head_local.x,y=b.head_local.z,z=b.head_local.y) for b in bones],
        'parent':[joints[b.parent.name] if b.parent else -1 for b in bones],
        'labels':[b.name for b in bones],'sha256':src}
    (out/(name+'Rig.json')).write_text(json.dumps(rigTable,indent=2),encoding='utf8')
    bodies=[o for o in A.root.all_objects if o.type=='MESH' and not o.name.startswith('Outline') and o.get('layer') and not o.hide_render]
    # Blender shows the artist's discrete highlights. At runtime they are
    # evaluated together with the iris in the cornea's millimetre UV field.
    if any(o.get('iris_detail') for o in bodies):
        assert sum(kind(o)==(43 if mr else 42) for o in bodies)==2
        bodies=[o for o in bodies if not o.get('iris_detail')]
    bodies=[o for o in bodies if not drop(o,level)]
    for o in bodies:
        eye=disp(o)
        # The bevel on the inside of the tongue can change its vertex count
        # as the lip opens. Use the sculpted edge and solidified back wall.
        if eye and geom(o)==3:
            for m in list(o.modifiers):
                if m.type=='BEVEL':o.modifiers.remove(m)
        sub=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
        if sub:
            if geom(o)==1:
                sub.levels=1
            elif geom(o)==2 and disp(o):sub.levels=0 if not o.name.startswith(('Brush line', 'Outer flick')) else min(1,sub.levels)
            elif geom(o)==3 or kind(o)==50:sub.levels=0
            else:sub.levels=min(1,sub.levels)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    size={o:sum((len(f.vertices)-2) for f in o.evaluated_get(graph).data.polygons) for o in bodies}
    for o in bodies:
        cost=size[o];g=geom(o)
        if disp(o) or kind(o)==50 or cost<=26:continue
        amount=[.186,.086,.036][level]
        if g<=12:amount*=1.35
        if g in (4,11):amount*=1.23
        if g==2:amount*=1.93
        if 'Gaiter' in o.name and 'knit' in o.name:amount*=1.3
        if kind(o) in [47,49]:amount*=1.22
        if kind(o)==51 and level==0:amount*=1.81
        if g==26:amount*=1.37
        if o.name.startswith(('Coat • shoulder stripe','Pocket •','Glove • digit','Sleeve • folded','Lid  /')):amount*=1.27
        if 'stitch' in o.name.lower():amount=.172
        if g==24 and 'Gaiter' in o.name:amount=[.77,.4,.31][level]
        if g==8 and level==0:amount=.356
        # Fine tapered locks rely on their final rows. Don't collapse the
        # tips or destroy their longitudinal brush coordinates in a close shot.
        if kind(o) in (45,46) and geom(o) in (6,7,8):
            if o.get('reed'):
                amount=[.74,.38,.234][level] if g==6 else [.473,.253,.128][level]
            elif g==6:
                amount=[.79,.486,.256][level] if cost<700 else [.41,.223,.096][level]
            elif g==8:amount=[.471,.253,.154][level]
        # Keep the shared cut of every trouser chart, and the perimeter of
        # the inlay. A general edge collapse can break these short seams.
        if mr:
            if g==34 and o.name.startswith('Breeches  /'):amount=1.
            if g==34 and o.name.startswith(('Knot  /','Inlay  /')):amount=[.612,.455,.314][level]
            if g==12:amount=[.59,.38,.28][level]
            if g==60:
                if o.name.startswith(('Mantle  /  outer','Mantle  /  inner')):
                    amount=[.121,.065,.031][level]
                elif o.name.startswith('Mantle  /  cut edge'):amount=[.41,.31,.28][level]
            if g in (53,51) and level==0:amount=.205
            if g==43 and level==0:amount=.273
            if g==61 and 'burnished' in o.name.lower():amount=[.436,.256,.151][level]
        amount=max(min(amount,.98),min(.99,[38.,24.,14.][level]/cost))
        if amount<.94:
            mod=o.modifiers.new('Offline reduction','DECIMATE')
            mod.ratio=amount;mod.use_collapse_triangulate=True
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    data={o:geometry(o,graph,joints) for o in bodies}
    counts=Counter()
    for o,(v,f,w) in data.items():counts[geom(o)]+=len(f)
    print('Triangle groups',level,sorted(counts.items()),flush=True)
    for i,values in enumerate([(1.,0.),(0.,1.)]):
        Play.pose(*values)
        graph=bpy.context.evaluated_depsgraph_get()
        for o,(v,f,w) in data.items():
            if not disp(o):continue
            active=coord(o.evaluated_get(graph))
            if len(active)!=len(v):raise ValueError((o.name,len(active),len(v)))
            delta=active-v['p']
            mask=np.linalg.norm(delta,axis=1)>.0000003
            target=w[:,8:].view('<f2')
            if np.any((target[:,3]>0)&mask):
                conflict=(target[:,3]>0)&mask
                print('Shared pose',o.name,np.count_nonzero(conflict),'max',np.abs(delta[conflict]).max())
                mask&=(np.linalg.norm(delta,axis=1)>np.linalg.norm(target[:,:3],axis=1))
            target[mask,:3]=delta[mask];target[mask,3]=1+i
    for o in list(data):
        if geom(o)==2:data[o]=trim_eye(o,*data[o],level)
        if mr and geom(o)==34:data[o]=reduce_weave(o,*data[o],level)
    return data
reports=[]
for level,tag in enumerate(['','Walk','Hill']):
    if 'quick' in args and level>0:break
    data=prepare(level)
    if level==0 and not mr:reports.append(save('Lens',[a for o,a in data.items() if kind(o)==50],0))
    reports.append(save(name+tag,[a for o,a in data.items() if kind(o)!=50],0 if 'dry' in args else [14,11,8][level]))
    del data
(out/'build.json').write_text(json.dumps(dict(source=src,meshes=reports),indent=2),encoding='utf8')
