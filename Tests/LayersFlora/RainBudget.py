"""Conservative per-view geometric load, projected from the exported route.
No game data are generated. This is separate from Unity timings. Switch
bounds and triangle counts are taken from the current delivered meshes."""
from pathlib import Path
import itertools,json,re,struct,math,sys
import numpy as np

project=Path(__file__).resolve().parents[2]
art=project/'Art/LayersFlora'
proof=project/'Proof/LayersFlora'
scene=(project/'Assets/Moss/Scenes/Dawn.unity').read_text(encoding='utf8')
fov=float(re.search(r'field of view: ([\d.]+)',scene)[1])
runtime=(project/'Assets/Moss/LayersFlora/GobletForest.cs').read_text(encoding='utf8')
cap=int(re.search(r'TriangleLimit=(\d+)',runtime)[1])
reach=int(re.search(r'Range=(\d+)',runtime)[1])
packet=int(re.search(r'Packet=(\d+)',runtime)[1])
def constant(name):return float(re.search(name+r'=([\d.]+)f',runtime)[1])
projectedEdge=constant('ProjectedEdge');wideLimit=constant('WideLimit')
hold=constant('HoldRadius');keep=constant('KeepBrush')
arrangement=json.loads((art/'GroveLayout.json').read_text())
route=np.fromfile(art/'InnerShore.bin',dtype='<f4').reshape((-1,4))
stride=np.dtype([('p','<f4',3),('rest','u1',28)])
def bounds(name):
    root='Goblet' if name.endswith('Far') or name in ('Fan','Bud','Basin') else 'LayersFlora'
    file=project/'Assets/Moss'/root/'Mesh'/(name+'.meshbin')
    with file.open('rb') as f:
        tag,n,faces,size=struct.unpack('<4sIII',f.read(16))
        if size!=stride.itemsize:
            verts=np.fromfile(f,dtype=np.dtype([('p','<f4',3),('rest','u1',size-12)]),count=n)['p']
        else:verts=np.fromfile(f,dtype=stride,count=n)['p']
    return verts.min(0),verts.max(0),faces
cost=[]
bank=[];tips=[];radii=[];zones=[]
for k in ('Basin','Fan','Bud'):
    shapes=[bounds(k+x) for x in ('Far','Middle','Ridge','')]
    zones.append(shapes)
    cost.append([v[2] for v in shapes])
cost=np.array(cost)
data=[]
for cup in arrangement['crowns']:
    kind=cup['kind']
    near=cup['family']>=12
    bank.append(near)
    rim=np.asarray([cup['x'],cup['y'],cup['z']])
    tips.append(rim)
    scale=np.asarray([cup['sx'],cup['sy'],cup['sz']])
    sub=zones[kind][:4 if near else 3]
    lo=np.min([v[0] for v in sub],0)*scale
    hi=np.max([v[1] for v in sub],0)*scale
    radii.append(max((hi-lo)[[0,2]])*.5)
    turn=math.radians(cup['yaw'])
    c=math.cos(turn);s=math.sin(turn)
    p=np.vstack((np.zeros(3),np.asarray(list(itertools.product(*zip(lo,hi))))@np.asarray([[c,0,-s],[0,1,0],[s,0,c]])))+rim
    data.append((p.min(0)-1.1,p.max(0)+1.1,kind))
limit=len(data)
for name in arrangement['sections']:data.append(bounds(name))
lo=np.array([x[0] for x in data]);hi=np.array([x[1] for x in data])
extent=.5*(hi-lo);center=.5*(hi+lo)
types=np.array([x[2] for x in data],int)
radii=np.array(radii);priority=1./np.clip(.77+.016*radii,.8,1.14)
bank=np.array(bank);tips=np.array(tips)
def frustum(eye,forward,fov,ratio):
    right=np.cross(forward,(0,1,0))
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    y=math.tan(math.radians(fov*.5));x=y*ratio
    planes=np.asarray([forward,forward*y+up,forward*y-up,forward*x+right,forward*x-right]).T
    delta=center-eye
    d=np.maximum(0.,np.abs(delta)-extent)
    mask=(np.einsum('ij,ij->i',d,d)<=reach**2)
    mask&=(np.all((delta@planes+extent@np.abs(planes))>=0,1))
    return mask
def travel(name,azimuth,pitch,fovy,edge,aspect=16/9,step=4):
    # One previous level per crown, retained whilst it is out of view.
    last=np.full(limit,2)
    former=np.full(limit,2)
    when=np.full(limit,-99)
    a=math.radians(azimuth);b=math.radians(pitch)
    projection=max(1.,min(wideLimit,math.tan(math.radians(.5*fovy))/projectedEdge))
    metrics=[];transitions=[]
    switches=0;reversals=0;miss=0;close=0;peak=0
    for i in range(0,len(route),step):
        station=i*.5
        y,r,shore=route[i,:3]
        phi=station*math.pi/512
        radial=np.asarray([math.cos(phi),0.,math.sin(phi)])
        eye=radial*(shore+1.35 if edge else r-2.)+np.asarray([0.,y+1.72,0.])
        forward=(-radial*math.cos(a)+np.asarray([-radial[2],0.,radial[0]])*math.sin(a))*math.cos(b)+[0,math.sin(b),0]
        visible=frustum(eye,forward,fovy,aspect)
        stems=visible[limit:]
        base=types[limit:][stems].sum()
        idx=np.flatnonzero(visible[:limit])
        if not len(idx):
            metrics.append((station,base,base,stems.sum(),0,0,0,0))
            continue
        delta=tips[idx]-eye
        rad=radii[idx]
        previous=last[idx]
        horizontal=np.maximum(0.,np.hypot(delta[:,0],delta[:,2])-.7*rad)
        height=np.maximum(0.,np.maximum(eye[1]-hi[idx,1],lo[idx,1]-eye[1]))
        d=np.hypot(horizontal,height)*priority[idx]*projection
        goal=np.where(d<np.where(previous<=0,106,99),0,np.where(d<np.where(previous<2,181,171),1,2))
        fullScore=np.linalg.norm(delta,axis=1)/np.clip(rad*3.88,14,46)
        wanted=(fullScore<np.where(previous<0,hold,1.))&bank[idx]
        goal[wanted]=-1
        scores=np.where(wanted,fullScore-(previous<0)*keep,d-np.choose(previous+1,[9.,4.,2.,0.]))
        order=np.argsort(scores,kind='stable')
        kind=types[idx]
        base+=cost[kind,2].sum()
        used=base
        assert used<=cap
        labels=np.full(len(idx),2)
        if wanted.any():
            close+=1
            choices=order[wanted[order]]
            for j in choices:
                more=cost[kind[j],3]-cost[kind[j],2]
                if used+more<=cap-32600:
                    used+=more
                    labels[j]=-1
                    break
            else:miss+=1
        for lod in (1,0):
            chosen=order[(goal[order]<=lod)&(labels[order]==lod+1)]
            if not len(chosen):continue
            extra=cost[kind[chosen],lod]-cost[kind[chosen],lod+1]
            if used+extra.sum()<=cap:
                used+=extra.sum()
                labels[chosen]=lod
            else:
                for j,k in zip(chosen,extra):
                    if used+k>cap:continue
                    used+=k
                    labels[j]=lod
        assert used<=cap
        keys=np.where(labels<0,9+kind,3*kind+labels)
        counts=np.bincount(keys)
        draws=stems.sum()+((counts+packet-1)//packet).sum()
        changed=(labels!=previous)&(when[idx]==i-step)
        switches+=changed.sum()
        reversals+=(changed&(labels==former[idx])).sum()
        for j in np.flatnonzero(changed&(labels==former[idx])):
            transitions.append([int(idx[j]),int(previous[j]),int(labels[j]),float(station),int(used)])
        former[idx]=previous
        last[idx]=labels
        when[idx]=i
        metrics.append((station,base,used,draws,len(idx),counts.max(),(goal<labels).sum(),((goal==0)&(labels>0)).sum()))
    rows=np.asarray(metrics)
    pos=rows[:,2].argmax()
    result=dict(view=name,frames=len(rows),p95=int(np.percentile(rows[:,2],95)),max=int(rows[pos,2]),at=float(rows[pos,0]),
                draws=int(rows[:,3].max()),visible=int(rows[:,4].max()),oneMesh=int(rows[:,5].max()),
                fullRequests=close,fullRefused=miss,nearDowngrade=int((rows[:,7]>0).sum()),
                swaps=int(switches),reverse=int(reversals))
    print(result,flush=True)
    if transitions:print('reversals',transitions[:6],flush=True)
    return result
results=[]
for case in [('centre',0,-9,fov,False),('leftBank',0,6,53,True),('before',-64,-14,fov,False),
             ('after',64,-11,fov,False),('upstream',0,39,67,True),('wide',0,-28,63,True,32/9)]:
    results.append(travel(*case))
(proof/'RainBudget.json').write_text(json.dumps(dict(limit=cap,summary=results),indent=1))
