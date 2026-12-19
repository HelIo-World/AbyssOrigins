"""Blender -b audit of the actual 12 × 2 lower meshes, stem ends and sea.
Run Quarry.ps1 first to refresh the current C# geometry streams.
"""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import struct, sys, json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Proof/LayerSky'
ends=np.array([[-53,-1084,-27],[-23,-983,51],[54,-1058,32],[31,-1026,-47]],float)

def geometry():
    meshes=[]
    with (OUT/'Lower.bin').open('rb') as src:
        for j in range(24):
            n,m=struct.unpack('<ii', src.read(8))
            a=np.fromfile(src,dtype='<f4',count=n*15).reshape(n,15)
            t=np.fromfile(src,dtype='<i4',count=m*3).reshape(m,3)
            assert np.isfinite(a).all() and t.min()>=0 and t.max()<n
            assert np.all(abs(np.linalg.norm(a[:,3:6],axis=1)-1)<.01)
            tri=a[t,:3]
            assert np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1).min()>1e-6
            assert np.all(a[t,8]==a[t[:,:1],8])
            meshes.append((a,t))
        assert not src.read(1)
    return meshes

def components(n,faces):
    links=list(range(n))
    def find(j):
        while links[j]!=j:
            links[j]=links[links[j]];j=links[j]
        return j
    for a,b,c in faces.tolist():
        x=find(a);links[find(b)]=x;links[find(c)]=x
    roots=np.array([find(j) for j in range(n)])
    groups={}
    for j,h in enumerate(roots[faces[:,0]]):groups.setdefault(h,[]).append(j)
    return list(groups.values())

def tree(p,t):
    return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)

def participants(trunk):
    hits=[[] for j in range(4)]
    dtype=np.dtype([('p','<f4',3),('n','<f4',3),('c','u1',4),('t','<f2',4),('a','<f2',2)])
    for j in range(4):
        src=ROOT/('Assets/Moss/LayersFlora/Mesh/Stems%02d.meshbin'%j)
        with src.open('rb') as raw:
            magic,n,m,stride=struct.unpack('<4sIII',raw.read(16))
            assert magic==b'MSH1' and stride==dtype.itemsize
            v=np.fromfile(raw,dtype=dtype,count=n)['p']
            t=np.fromfile(raw,dtype='<i4').reshape(m,3)
        for g in components(n,t):
            q=t[g];verts=v[np.unique(q)]
            h=verts[:,1].min()
            toe=verts[abs(verts[:,1]-h)<.01]
            if len(toe)!=14:continue
            center=toe.mean(0)
            uid=int(np.argmin(np.linalg.norm(ends-center,axis=1)))
            if np.linalg.norm(ends[uid]-center)>5:continue
            score=len(tree(v,q).overlap(trunk))
            hits[uid].append(score)
    print('12 junctions, triangle overlaps',hits)
    assert all(len(a)==3 and min(a)>0 for a in hits),hits
    return hits

def surfaces(meshes):
    p=np.concatenate([a[:,:3] for a,t in meshes])
    allfaces=[];tags=[];kind=[];c=0;g=0
    edge=None;seam=0.
    for j,(a,t) in enumerate(meshes):
        ids=np.empty(len(t),int)
        for group in components(len(a),t):
            ids[group]=g
            kind.append(int(a[t[group[0],0],8]))
            if j>=12:
                origins=a[t[group],12:]
                assert np.max(abs(origins-origins[0,0]))==0
            g+=1
        if j<12:
            rings=a[a[:,8]==0].reshape(4,-1,18,15)
            if edge is not None:seam=max(seam,float(np.max(abs(edge-rings[:,0]))))
            edge=rings[:,-1]
            assert np.max(abs(rings[:,:,0,:6]-rings[:,:,-1,:6]))<.0004
        allfaces.append(t+c);tags.append(ids);c+=len(a)
    t=np.concatenate(allfaces);tags=np.concatenate(tags);kind=np.array(kind)
    main=(kind[tags]==0)
    bvh=tree(p,t[main]);dress=tree(p,t[~main])
    pair=bvh.overlap(dress)
    connections=np.unique(tags[~main][np.array(pair)[:,1]])
    floating=np.setdiff1d(np.unique(tags[~main]),connections)
    # A brace completely buried within stone also counts as supported.
    loops=0
    for i in floating:
        verts=p[np.unique(t[tags==i])]
        if verts[:,1].max() < -3025:continue
        inside=False
        for v in verts:
            pt,normal,_,_=bvh.find_nearest(v)
            if pt is not None and (Vector(v)-pt).dot(normal)<0:
                inside=True;break
        if not inside:
            print('unmoored',i,kind[i],verts.mean(0));loops+=1
    print('surfaces',len(kind),'seam',seam,'floating',loops)
    assert seam<.005 and not loops
    return p,t,bvh,dict(seam=seam,groups=len(kind),floating=loops)

def sight(p,t):
    # Distance to the closest point on the actual triangle (not just corners)
    # of the cylinder cut by the rising curtain.
    cut=t[p[t,1].min(axis=1)<-2630]
    xz=p[cut][:,:,[0,2]]-[57.,-3.]
    u=np.roll(xz,1,axis=1)-xz
    d=np.clip(-np.sum(xz*u,axis=2)/(np.sum(u*u,axis=2)+1e-12),0.,1.)
    aperture=np.linalg.norm(xz+d[:,:,None]*u,axis=2).min()
    r=np.linalg.norm(p[:,[0,2]],axis=1)
    path=np.fromfile(OUT/'FaultPath.bin','<f4').reshape(-1,5)
    s,radial,y,l,h=path[path[:,2]<-800].T
    margin=float(np.min(radial-l)-r.max())
    bvh=tree(p,t)
    blocked=0;count=0
    for at,k,e in zip(s,radial,y):
        if at<path[-1,0]-186:continue
        a=2*np.pi*at/1024
        origin=Vector((k*np.cos(a),e+1.47,k*np.sin(a)))
        for target in ((57,-3024,-3),(67,-3023,1),(57,-3003,-3),(49,-3013,-9)):
            d=Vector(target)-origin
            if bvh.ray_cast(origin,d.normalized(),d.length)[0] is not None:blocked+=1
            count+=1
    print('route band',margin,'opening',aperture,'blocked',blocked,'of',count)
    assert margin>15 and aperture>45 and blocked==0
    return dict(margin=margin,aperture=float(aperture),blocked=blocked,views=count)
def coast():
    # The six moving-stream pages share the same terminal placement table.
    # The close and distant drawings must both stand through sea level and
    # leave the actual final lookout unobstructed. Earlier glimpses may pass
    # behind individual towers as intended.
    support=np.fromfile(OUT/'Coast.bin','<f4').reshape(-1,5)
    assert len(support)==5  # Boughs.Coast has two groups of two and three ribs.
    path=np.fromfile(OUT/'FaultPath.bin','<f4').reshape(-1,5)
    end=float(path[-1,0])
    path=path[path[:,0]>=end-186]
    logs={}
    for label in ('Support','SupportFar'):
        with (ROOT/f'Assets/Moss/Goblet/Mesh/{label}.meshbin').open('rb') as src:
            magic,n,m,stride=struct.unpack('<4sIII',src.read(16))
            assert magic==b'MSH1' and stride==40
            p=np.fromfile(src,dtype='<f4',count=n*10).reshape(n,10)[:,:3]
            t=np.fromfile(src,dtype='<i4').reshape(m,3)
        scene=tree(p,t)
        eyeList=[]
        clearance=1e5
        for x,y,z,yaw,size in support:
            a=np.deg2rad(yaw)
            m=np.array([[np.cos(a),0.,np.sin(a)],[0.,1.,0.],[-np.sin(a),0.,np.cos(a)]])
            world=np.array([x,y,z])+size*p@m.T
            assert world[:,1].min()<-3025 and world[:,1].max()>-3021
            above=world[world[:,1]>-3024.2]
            clearance=min(clearance,float(np.linalg.norm(above[:,[0,2]]-[57,-3],axis=1).min()))
            eyeList.append((np.array([x,y,z]),m/size))
        obstructed=[];hits=0;shots=0
        for s,k,y,l,h in path:
            a=2*np.pi*s/1024
            eye=np.array([k*np.cos(a),y+1.47,k*np.sin(a)])
            blocked=0
            for target in ((57,-3024,-3),(67,-3023,1),(57,-3003,-3),(49,-3013,-9)):
                for o,m in eyeList:
                    d=Vector((target-eye)@m)
                    if scene.ray_cast(Vector((eye-o)@m),d.normalized(),d.length)[0] is not None:
                        blocked+=1;break
                shots+=1
            if blocked:obstructed.append(float(s));hits+=blocked
        last=max(obstructed,default=end-186.5)
        logs[label]=dict(clearance=clearance,shots=shots,hidden=hits,lastBehindPillar=last,openTail=end-last)
        print(label,logs[label])
        # Preserve both the original five-rib aperture and the final full view.
        baseline={'Support':52.310, 'SupportFar':52.288}
        assert clearance>=baseline[label]-.001 and last<=end-70
    return logs

if __name__=='__main__':
    meshes=geometry()
    p,t,bvh,s=surfaces(meshes)
    s.update(participants=participants(bvh),sight=sight(p,t))
    s.update(triangles=len(t),vertices=len(p))
    if '--coast' in sys.argv:s['terminal']=coast()
    (OUT/'Lower.json').write_text(json.dumps(s,indent=2),'utf8')
