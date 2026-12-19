"""Check the actual cavity, overhead headroom, throat and terrestrial joints."""
import pathlib,sys,json,struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(__file__).resolve().parents[2]
proof=root/'Proof'/'LayerSky'
def solids():
    with (proof/'Hollow.bin').open('rb') as f:
        while True:
            header=f.read(16)
            if not header:return
            piece,kind,count,faces=struct.unpack('<4i',header)
            v=np.fromfile(f,'<f',count*17).reshape(-1,17)
            ix=np.fromfile(f,'<i',faces*3).reshape(-1,3)
            yield piece,kind,v,ix
sets=list(solids())
assert len(sets)==27
p=[];indices=[];label=[];begin=0
for n,k,v,ix in sets:
    if k==2:continue
    p.append(v)
    indices.append(ix+begin)
    label.append(np.tile(np.array([n,k]),(len(ix),1)))
    begin+=len(v)
attr=np.concatenate(p)
x=attr[:,:3];face=np.concatenate(indices);lab=np.concatenate(label)
a,b,c=x[face].transpose((1,0,2))
areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
print('mesh',x.shape,len(face),'inverted or zero',np.sum(areas<1e-10),'minimum area',areas.min())
# A route shield. Sweep vertical rays from mantle to head through the whole
# usable width, and keep separate statistics for the two narrow outer berms.
path=np.fromfile(proof/'Underpass.bin','<f').reshape(-1,392)
centre_s=float(path[len(path)//2,0])
points=path[:,5:].reshape(len(path),129,3)
tree=BVHTree.FromPolygons(x.tolist(),face.tolist(),all_triangles=True)
def check():
    failures=[];camera=1000.;contact=0; minHeight=5000;closest=None; touch=[];under=np.zeros(12,int)
    for i in range(len(path)):
        s=path[i,0]
        for j in range(1,128):
            gap=min(j,128-j)*(path[i,3]+path[i,4])/128
            if gap<.49:continue
            origin=points[i,j]
            hit,n,k,d=tree.ray_cast(Vector(origin),Vector((0,1,0)),65.)
            if hit is None:
                if abs(s-centre_s)<130:under[int((s-(centre_s-132))/22)]+=1
                continue
            edge=max(0.,min(1.,(gap-4.)/3.))
            gate=max(0.,min(1.,(abs(s-centre_s)-96.)/16.))
            margin=d+(origin[1]-path[i,2])*edge*edge*(3-2*edge)-min(4.96-1.03*gate*gate*(3-2*gate),1.91+.451*gap)
            camera=min(camera,margin)
            if margin<.12:failures.append([float(s),j,round(gap,3),round(d,3),int(k),int(attr[face[k,0],6]),int(lab[k,0]),round(float(margin),3)])
            if d<minHeight:
                minHeight=d;closest=[float(s),j,int(k),int(attr[face[k,0],6]),round(gap,3)]
            if d<2.12:
                contact+=1
                if len(touch)<5:touch.append([float(s),j,int(k)])
    print('walk',contact,'hits',touch,'least clearance',minHeight,'at',closest,'zenith apertures',under)
    print('margin over clip ceiling',camera,'failed',len(failures),sorted(failures,key=lambda a:a[-1])[:8])
    return {'camera':camera,'hits':contact,'minimum':minHeight,'station':closest,'open':under.tolist()}
result=check()
def check_shoulders():
    # Repeat the nearest-surface check at the real camera arm's clearance
    # limits, including the recovery radius and the two mouth overhangs.
    row=np.fromfile(proof/'Shoulders.bin','<f').reshape(-1,8)
    assert len(row)==1081*2*11*3
    closest=2.;sample=None;casts=0;fail=0
    for s,side,gap,radius,x,y,z,limit in row:
        centre=Vector((x,y,z))
        y0=y+radius
        for fraction in [0,.083,.197,.31,.46,.63,.768,.881,1.]:
            centre.y=y0+(limit-y0)*fraction
            q,n,k,d=tree.find_nearest(centre,.572)
            casts+=1
            if q is None:continue
            margin=float(d-radius)
            if margin<closest:
                closest=margin
                sample=[s,side,round(float(gap),3),round(float(radius),3),round(float(centre.y-y),3),int(k),int(attr[face[k,0],6])]
            if margin<0:fail+=1
    print('shoulder sweep',casts,'minimum margin',closest,sample,'failed',fail)
    result.update(shoulder=dict(samples=casts,reserve=closest,example=sample,blocked=fail))
    if '--strict' in sys.argv:assert closest>=0
if '--camera' in sys.argv:check_shoulders()
def verify_openings():
    # Weld the baked, overlapping ring knots by position only. Each edge
    # needs exactly two cells traversed in opposite directions.
    skins=[];surfaces=[];base=0
    for k,t,v,f in sets:
        if t==2:
            poly=v[f,:3]
            n=np.cross(poly[:,1]-poly[:,0],poly[:,2]-poly[:,0])
            outward=poly.mean(axis=1)-v[:,:3].mean(axis=0)
            assert np.all(np.einsum('ij,ij->i',outward,n)>0)
            continue
        if t!=0:continue
        n=22*2*32*2+22*2*5*2
        if k in [0,11]:n+=32*5*2
        if k in [2,6,9]:n+=({2:14,6:18,9:12}[k])*(12-8)+4*6
        skins.append(v[:,:3]);surfaces.append(base+f[:n]);base+=len(v)
    q,key=np.unique(np.concatenate(skins),axis=0,return_inverse=True)
    f=key.flatten()[np.concatenate(surfaces)]
    e=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
    _,ne=np.unique(e,axis=0,return_counts=True)
    _,width=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    print('shell',len(f),'edges',len(width),'open',sum(width!=2),'winding',sum(ne!=1))
    assert np.all(ne==1) and np.all(width==2)
    assert np.count_nonzero(result['open'])==3
    result.update(shell=len(f),boundary=int(sum(width!=2)))
verify_openings()
def embedded():
    cache={}
    def loaded(name,folder='Goblet'):
        if name not in cache:
            p=root/'Assets'/'Moss'/folder/'Mesh'/(name+'.meshbin')
            with p.open('rb') as stream:
                tag,n,m,stride=struct.unpack('<4sIII',stream.read(16))
                assert tag==b'MSH1'
                raw=np.fromfile(stream,'<u1',n*stride).reshape(-1,stride)
                at=raw[:,:12].copy().view('<f4')
                f=np.fromfile(stream,'<i',m*3).reshape(-1,3)
            cache[name]=at,f
        return cache[name]
    def overlap(name,q,f):
        box=np.array([[q[:,i].min(),q[:,i].max()] for i in range(3)])
        if box[1,0]>653 or box[1,1]<500:return 0
        return len(tree.overlap(BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)))
    def yaw(d):
        u=np.sin(np.deg2rad(d));v=np.cos(np.deg2rad(d))
        return np.array([[v,0,u],[0,1,0],[-u,0,v]])
    bank=[];central=[];clipped=[]
    for item in (proof/'CaveBank.tsv').read_text('ascii').splitlines():
        line=item.split()
        name=line[0]
        a,b,c,d,e=map(float,line[1:])
        ds=(np.arctan2(c,a)*512/np.pi-centre_s+512)%1024-512;u=np.hypot(a,c)-179
        hero=abs(ds)<27.2 and abs(u)<7.05 and name=='Crystal'
        if hero:central.append(round(ds,2))
        for suffix in ['','Far']:
            p,f=loaded(name+suffix)
            q=(p*e)@yaw(d).T+[a,b,c]
            n=overlap(name,q,f)
            if n>0 and hero:clipped.append((name,round(ds,2)))
            if n>0:bank.append([name,suffix,n,round(ds,2),round(np.hypot(a,c)-179,2)])
    print('side embed',len(bank),'hero',len(central),'occluded hero',clipped)
    result.update(center=central,heroOverlap=clipped)
    if '--strict' in sys.argv:assert len(central)>=16 and not clipped
    layout=json.loads((root/'Art/LayersFlora/GroveLayout.json').read_text('utf8'))
    forest=[]
    for name in layout['sections']:
        p,f=loaded(name,'LayersFlora')
        n=overlap(name,p,f)
        if n>0:forest.append([name,n])
    for j,calyx in enumerate(layout['crowns']):
        if not 460<calyx['y']<738:continue
        name=('Basin','Fan','Bud')[calyx['kind']]
        center=np.array([calyx[a] for a in ('x','y','z')])
        scale=np.array([calyx[a] for a in ('sx','sy','sz')])
        if np.hypot(*center[[0,2]])<79:continue
        for suffix in ['Far','Middle','Ridge','']:
            which='LayersFlora' if suffix not in ['Far',''] else 'Goblet'
            p,f=loaded(name+suffix,which)
            q=p*scale@yaw(calyx['yaw']).T+center
            n=overlap(name,q,f)
            if n>0:forest.append([j,name+suffix,n])
    print('forest contacts',forest[:12])
    result.update(contacts=bank,forest=forest)
    if '--strict' in sys.argv:assert len(forest)==0
if '--flora' in sys.argv:embedded()
def cliff():
    sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
    sys.dont_write_bytecode=True
    import FaultSurvey as wall
    field,trail,library=wall.load()
    firm=set();bumps=[];counts=[0]*3;closest=500.
    for row in range(26,31):
        for arc in range(12):
            for detail in range(3):
                pos,p,f,turn,radial=wall.bend(row*12+arc,detail=detail)
                contact=tree.overlap(BVHTree.FromPolygons(pos.tolist(),f.tolist(),all_triangles=True))
                counts[detail]+=len(contact)
                for index,adj in contact:
                    label=int(attr[face[index,0],6])
                    if label!=1:
                        if len(bumps)<8:bumps.append([row,arc,detail,label,int(index)])
                    if adj<384 and label==1:firm.add(int(lab[index,0]))
    # Check the radius at all exposed inner vertices against the polygonal
    # backing itself. The bound deliberately excludes outer buttresses.
    keep=(attr[:,6]!=1)
    q=x[keep]
    u=np.arctan2(q[:,2],q[:,0])/(np.pi*2)
    closest=float(np.min(wall.backing(u,q[:,1])-np.hypot(q[:,0],q[:,2])))
    print('anchor sectors',len(firm),'contacts',counts,'inner crossings',bumps,'inner clearance to shell',round(closest,3))
    result.update(fault=dict(attachments=sorted(firm),intersection=bumps,count=counts,gap=closest))
    if '--strict' in sys.argv:assert len(firm)==12 and closest>1 and not bumps
if '--wall' in sys.argv:cliff()
def budgets(solids,path):
    blocks=[];ranges=[520.,84.,136.]
    for n,kind,v,f in solids:
        p=v[:,:3];x=p.min(axis=0);y=p.max(axis=0)
        blocks.append(((x+y)*.5,(y-x)*.5+.185,ranges[kind],len(f),kind))
    o,a,d,z,k=map(np.array,zip(*blocks))
    s,r,y,l,h=path[:,:5].T
    phi=s*2*np.pi/1024
    rng=np.random.default_rng(71133)
    rows=[]
    for run in range(72):
        u=rng.uniform(.01,.99,len(s))*(l+h)-l
        if run<7:u=0
        rad=r+u
        eye=np.stack([rad*np.cos(phi),y+rng.uniform(.19,3.7,len(s)),rad*np.sin(phi)],1)
        yaw=phi+((run-2)*np.pi*.5 if run<7 else rng.uniform(-np.pi,np.pi,len(s)))
        pitch=np.zeros(len(s)) if run<7 else rng.uniform(-1.42,1.42,len(s))
        axis=np.stack([np.cos(yaw),np.zeros(len(s)),np.sin(yaw)],1)
        side=axis[:,::-1]*[-1,1,1]
        up=np.array([0.,1.,0.])
        f=axis*np.cos(pitch)[:,None]+up*np.sin(pitch)[:,None]
        v=up*np.cos(pitch)[:,None]-axis*np.sin(pitch)[:,None]
        vf=.597 if run<7 else np.tan(rng.uniform(.296,.87,len(s)))[:,None]
        hf=vf*1.78 if run<7 else vf*rng.uniform(1.,2.59,len(s))[:,None]
        planes=np.stack((f,-f,f*vf+v,f*vf-v,f*hf+side,f*hf-side),1)
        rel=o[None,:,:]-eye[:,None,:]
        visible=np.all(np.einsum('jik,jmk->jmi',planes,rel)+np.einsum('jik,mk->jmi',np.abs(planes),a)+[-.04,520,0,0,0,0]>=0,2)
        delta=np.maximum(0.,np.abs(rel)-a)
        visible&=(k==0)|(np.sum(delta*delta,axis=2)<d*d)
        rows.append(np.stack([visible@z,np.sum(visible,axis=1),s,yaw,pitch],axis=1))
    rows=np.concatenate(rows)
    tris=rows[:,0];peak=rows[tris.argmax()]
    print('views',len(rows),'peak',peak.round(2),'tris',np.round(np.percentile(tris,[25,50,75,95,99,100])))
    return dict(views=len(rows),maximum=int(peak[0]),samples=np.percentile(tris,[25,50,75,95,99,100]).tolist())
if '--budget' in sys.argv:result.update(budget=budgets(sets,path))
def unsupported():
    parent=list(range(len(x)))
    def get(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def link(i,j):
        a,b=get(i),get(j)
        if a!=b:parent[max(a,b)]=min(a,b)
    for a,b,c in face.tolist():
        link(a,b);link(a,c)
    # All crust sheets share their rims within floating-point precision.
    _,locations,inverse=np.unique(x.round(4),axis=0,return_index=True,return_inverse=True)
    for i,j in enumerate(locations[inverse]):link(i,int(j))
    parts=np.array([get(i) for i in range(len(x))])
    count=len(set(parts))
    byFace=parts[face[:,0]]
    # BVH against itself finds supports even in the interior where two very
    # different minerals pierce one another; null pairs are ignored.
    for i,j in tree.overlap(tree):
        a,b=byFace[i],byFace[j]
        if a!=b:link(a,b)
    parts=np.array([get(i) for i in range(len(x))])
    groups,size=np.unique(parts,return_counts=True)
    main=int(groups[np.argmax(size)])
    trouble=[int(i) for i in groups if i!=main]
    print('distinct pieces',count,'floating',len(trouble),'types',np.unique(attr[trouble,6],return_counts=True))
    for i in trouble[:10]:print('free',i,x[i],attr[i,6:10])
    return {'clusters':count,'disconnected':len(trouble),'first':trouble[:20]}
if '--quick' not in sys.argv:result.update(unsupported())
(proof/'Hollow.json').write_text(json.dumps(result,default=float,indent=2))
if '--strict' in sys.argv:
    assert result['camera']>.01
    assert result['hits']==0 and result['minimum']>2.42
    assert result.get('disconnected',0)==0
