"""Independent checks against the original Unity-space .meshbin triangles.
Run Tests/TrailProbe.ps1 first. No game collision data is used to obtain expected
heights or hit distances. Only the signatures of the inputs are checked here.
"""
from pathlib import Path
import hashlib
import json
import struct
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Proof/TrailGround'


def mesh(name):
    src=ROOT/'Assets/Moss/Models'/(name+'.meshbin')
    ledger=json.loads((ROOT/'Art'/(name+'-sets.json')).read_text('utf8'))
    with src.open('rb') as f:
        tag,v,n,stride=struct.unpack('<4s3I',f.read(16))
        assert (tag,stride)==(b'MSH1',40)
        p=np.fromfile(f,'<f4',10*v).reshape(-1,10)[:,:3]
        t=np.fromfile(f,'<i4',3*n).reshape(-1,3)
    return p[t],ledger[0][0]


def dot(a,b):
    return np.einsum('ij,ij->i',a,b)


def pairs(tri,points,extra):
    # Enclosing spheres binned by size. A long edge never falls out of this
    # independent broad phase just because its centroid is far from a sample.
    center=tri.mean(1)
    bound=np.sqrt(np.max(np.sum((tri-center[:,None])**2,axis=2),axis=1))
    bins=np.ceil(np.log2(np.maximum(bound,.0625)))
    for key in np.unique(bins):
        ids=np.nonzero(bins==key)[0]
        hits=cKDTree(center[ids]).query_ball_point(points,extra+2.**key+1e-7)
        n=np.fromiter(map(len,hits),int,len(hits))
        if n.sum():
            i=np.arange(len(hits)).repeat(n)
            j=ids[np.concatenate(hits).astype(int)]
            delta=points[i]-center[j]
            keep=dot(delta,delta)<=(bound[j]+extra[i]+1e-7)**2
            yield i[keep],j[keep]


def heights(tri,positions):
    highest=np.full(len(positions),-np.inf)
    worst=np.zeros(len(positions))
    q=positions[:,[0,2]]
    for i,j in pairs(tri[:,:,[0,2]],q,np.zeros(len(positions))):
        a,b,c=tri[j].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        test=positions[i].copy()
        test[:,1]=a[:,1]-((test[:,0]-a[:,0])*n[:,0]+(test[:,2]-a[:,2])*n[:,2])/n[:,1]
        inside=np.ones(len(i),bool)
        for v,w in ((a,b),(b,c),(c,a)):
            inside&=dot(np.cross(w-v,test-v),n)>=-1e-14
        np.maximum.at(highest,i[inside],test[inside,1])
        slope=np.rad2deg(np.arccos(np.abs(n[:,1])/np.linalg.norm(n,axis=1)))
        np.maximum.at(worst,i[inside],slope[inside])
    assert np.isfinite(highest).all()
    return np.abs(highest-positions[:,1]),worst


def offset(tri,p):
    # Euclidean closest point to each triangle. Use a plane projection for
    # interior points and three clamped segment projections for the remainder.
    a,b,c=tri.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    offset=n*(dot(n,p-a)/np.maximum(1e-35,dot(n,n)))[:,None]
    inside=dot(n,n)>1e-25
    best=np.full(len(a),np.inf)
    edge=np.empty_like(p)
    for v,w in ((a,b),(b,c),(c,a)):
        d=w-v
        inside&=dot(np.cross(d,p-v),n)>=0
        t=np.clip(dot(p-v,d)/np.maximum(1e-35,dot(d,d)),0,1)
        delta=p-v-t[:,None]*d
        distance=dot(delta,delta)
        improve=distance<best
        best[improve]=distance[improve]
        edge[improve]=delta[improve]
    return np.where(inside[:,None],offset,edge)


def strikes(tri,o,d,r,arm=5.):
    # Contrary to the game's analytic plane/edge tests, advance a sphere
    # conservatively by the closest separating plane at each iteration.
    # Convex distance along a segment gives a lower bound on first contact.
    advance=np.zeros(len(o))
    t=np.full(len(o),arm)
    active=np.arange(len(o))
    for k in range(40):
        if not len(active):
            return t
        i=active
        v=offset(tri[i],o[i]+d[i]*advance[i,None])
        length=np.sqrt(dot(v,v))
        gap=length-r[i]
        rate=-dot(v,d[i])/np.maximum(length,1e-32)
        hit=gap<=1e-9
        t[i[hit]]=advance[i[hit]]
        active=i[(~hit)&(rate>0)]
        advance[active]+=(gap/np.maximum(rate,1e-20))[(~hit)&(rate>0)]
        active=active[advance[active]<=arm]
    raise AssertionError('Separation iteration did not converge')


def cast(tri,data):
    o,d,r=data[:,:3],data[:,3:6],data[:,6]
    d=d/np.linalg.norm(d,axis=1)[:,None]
    step=np.linspace(.125,4.875,20)
    points=(o[:,None]+d[:,None]*step[None,:,None]).reshape(-1,3)
    extra=np.sqrt(r*r+.125**2).repeat(len(step))+.000001
    # Radius bound at interval endpoints needs a full triangle radius but
    # only Pythagorean growth of r for interior projections onto the line.
    extra[::len(step)]=r+.125
    extra[len(step)-1::len(step)]=r+.125
    dist=np.full(len(o),5.)
    for i,j in pairs(tri,points,extra):
        code=np.unique((i//len(step))*len(tri)+j)
        for start in range(0,len(code),60000):
            ids,faces=np.divmod(code[start:start+60000],len(tri))
            t=strikes(tri[faces],o[ids],d[ids],r[ids])
            np.minimum.at(dist,ids,t)
    return dist


def body(tri,feet):
    # Probe solid obstructions at multiple anatomical heights. Grass and
    # flowers are intentionally permeable, the static Vale geometry is not.
    heights=np.array([.18,.36,.54,.73,.92,1.09])
    radius=np.array([.155,.228,.242,.245,.289,.229])
    p=feet[:,None,:]+heights[None,:,None]*[0.,1.,0.]
    p=p.reshape(-1,3)
    r=np.tile(radius,len(feet))
    clearance=np.full(len(p),.2)
    for i,j in pairs(tri,p,r+.2):
        for first in range(0,len(i),60000):
            sub=i[first:first+60000]
            delta=offset(tri[j[first:first+60000]],p[sub])
            np.minimum.at(clearance,sub,np.sqrt(dot(delta,delta))-r[sub])
    return clearance.reshape(len(feet),-1)


def main():
    survey=json.loads((OUT/'survey.json').read_text('utf8'))
    for name,digest in survey['hashes'].items():
        src=ROOT/('Assets/Resources' if name=='Trail.bytes' else 'Assets/Moss/Models')/name
        assert hashlib.sha256(src.read_bytes()).hexdigest()==digest, 'Rebake after changing '+name
    v,land=mesh('Vale')
    w,channel=mesh('Brook')
    data=np.loadtxt(OUT/'casts.csv',delimiter=',',skiprows=1)
    travel=np.loadtxt(OUT/'movement.csv',delimiter=',',skiprows=1)
    routes=np.loadtxt(OUT/'routes.csv',delimiter=',',skiprows=1,usecols=(2,3,4))
    feet=np.unique(np.vstack((travel[:,2:5],routes,data[:,[0,8,2]])),axis=0)
    tri=np.concatenate((v,w[:channel])).astype('d')
    relevant=((tri.max(1)>[-20.,-1.5,-15.])&(tri.min(1)<[8.,8.,12.])).all(1)
    assert (feet.min(0)>[-14.,0.,-9.]).all() and (feet.max(0)<[2.5,1.5,6.2]).all()
    err,grade=heights(tri[:land][relevant[:land]],feet)
    print('Foot samples',len(feet),'max height error',err.max(),'max grade',grade.max(),flush=True)
    clearance=body(tri[land:len(v)][relevant[land:len(v)]],feet)
    print('Body minimum by height',clearance.min(0),flush=True)
    expected=cast(tri[relevant],data)
    difference=np.abs(expected-data[:,7])
    print('Sweep max abs error',difference.max(),'P99',np.quantile(difference,.99),flush=True)
    if difference.max()>.0003:
        i=difference.argmax()
        print('Worst case',data[i],'oracle',expected[i])
    result=dict(positions=len(feet),height_max_mm=err.max()*1000,highest_degrees=grade.max(),
                body_checks=clearance.size,body_smallest_clearance_m=clearance.min(0).tolist(),
                sweeps=len(data),oracle_hits=int((expected<5).sum()),runtime_hits=int((data[:,7]<5).sum()),
                rays=int((data[:,6]==0).sum()),sweep_max_mm=difference.max()*1000,
                sweep_p99_mm=np.quantile(difference,.99)*1000,
                survey=survey['hashes']['Trail.bytes'])
    assert err.max()<.0001 and grade.max()<=27.0001
    assert clearance.min()>=0
    assert difference.max()<.0003 and ((expected<5)==(data[:,7]<5)).all()
    (OUT/'geometry.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
