"""Ramble pose checks. Use Python + NumPy for ground contacts or run in
Blender background mode for body and arm intersections.
    python -B Tests/RambleSweep.py Ramble01 --checks ground
    blender -b --factory-startup --python-exit-code 3 -P Tests/RambleSweep.py -- Ramble01 --checks body,arms --lod 0 --step 3
All distances in the report are mm. A contact means a crossing of triangle
interiors. The sewn central seam and the tail attachment are measured separately.
A sampled pose is not a continuous collision test.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'Art'))
import ArmCheck as arm


class Ground:
    """Use the original carved meadow triangles, including their true diagonals."""
    def __init__(self, origins):
        raw=(arm.MODELS/'Vale.meshbin').read_bytes()
        tag,n,nf,stride=struct.unpack_from('<4sIII',raw)
        assert tag==b'MSH1' and stride==40
        end,_,label=json.loads((ROOT/'Art/Vale-sets.json').read_text(encoding='utf8'))[0]
        assert label=='Carved meadow'
        v=np.frombuffer(raw,'<f4',n*10,16).reshape(n,10)[:,:3]
        f=np.frombuffer(raw,'<i4',end*3,16+n*stride).reshape(-1,3)
        t=v[f].astype('d')
        p=t[:,:,[0,2]]
        scale=self.scale=32.
        lo=np.floor(p.min(1)*scale).astype(int)
        hi=np.floor(p.max(1)*scale).astype(int)
        self.low=np.floor((origins.min(0)-.6)*scale).astype(int)
        self.high=np.ceil((origins.max(0)+.6)*scale).astype(int)
        self.width=int(self.high[0]-self.low[0]+1)
        local=((lo<=self.high)&(hi>=self.low)).all(1)
        t=t[local]
        lo=lo[local]-self.low
        hi=hi[local]-self.low
        # Index all candidate triangles for each grid cell. A point is still
        # evaluated with barycentric coordinates on the original geometry.
        table=[[] for _ in range(self.width*(self.high[1]-self.low[1]+1))]
        for j,((x,z),(a,b)) in enumerate(zip(lo,hi)):
            for u in range(max(z,0),min(b+1,self.high[1]-self.low[1]+1)):
                for k in range(max(x,0),min(self.width,a+1)):
                    table[self.width*u+k].append(j)
        self.cells=np.zeros((len(table),max(map(len,table))),int)
        for i,row in enumerate(table):
            self.cells[i,:len(row)]=row
        a,b,c=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]
        d=b[:,0]*c[:,2]-b[:,2]*c[:,0]
        self.coeff=np.stack([a[:,0],a[:,2],c[:,2]/d,-c[:,0]/d,-b[:,2]/d,b[:,0]/d,
                             a[:,1],b[:,1],c[:,1]],axis=1)

    def height(self,x,z):
        ix=np.floor(x*self.scale).astype(int)-self.low[0]
        iz=np.floor(z*self.scale).astype(int)-self.low[1]
        candidates=self.cells[iz*self.width+ix]
        result=np.zeros(len(x))
        take=np.arange(len(x))
        for i in range(candidates.shape[1]):
            x0,z0,ux,uz,vx,vz,y,dy,dz=self.coeff[candidates[take,i]].T
            ax,az=x[take]-x0,z[take]-z0
            u,v=ax*ux+az*uz,ax*vx+az*vz
            keep=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
            result[take[keep]]=(y+dy*u+dz*v)[keep]
            take=take[~keep]
            if not len(take):return result
        raise ValueError('Terrain hole in capture')


class Parts:
    def __init__(self, name, master, info):
        p,_,self.faces,sha=master if name==arm.MESHES[0] else arm.read_mesh(name)
        ids=np.arange(len(p)) if name==arm.MESHES[0] else arm.source_ids(master[0],p)
        owner,_,labels,names=info
        tags=[]
        for j,k in enumerate(names):
            tag=labels[j]
            side=tag[-1]
            if k.startswith('Rose cloth'):tag='belt'
            elif k.startswith('Leg wrap'):tag='leg.'+side
            elif k.startswith(('Foot','Toe split')):tag='foot.'+side
            elif k.startswith(('Gathered ankle','Folded ankle')):tag='cuff.'+side
            elif k.startswith('Trousers'):tag='pants.'+side
            tags.append(tag)
        labels=np.asarray(tags)[owner[ids]]
        self.seams=[]
        self.groups={}
        for part in ('leg','foot','cuff','pants','lock','pendant','bag'):
            for s in ('.L','.R'):
                self.groups[part+s]=np.flatnonzero(labels==part+s)
        for k in ('tail','belt'):self.groups[k]=np.flatnonzero(labels==k)
        for part in ('leg','pants'):
            a,b=(self.groups[part+s] for s in ('.L','.R'))
            a,b=a[np.abs(p[a,0])<1.e-6],b[np.abs(p[b,0])<1.e-6]
            if len(a) and len(b) and len(a)==len(b) and np.array_equal(p[a],p[b]):self.seams.append((a,b))
        raw=(arm.MODELS/(name+'Binding.bytes')).read_bytes()
        assert raw[12:44]==sha
        skin=np.frombuffer(raw,'u1',offset=44).reshape(len(p),16)
        # The authored tail root is sewn into the rear of the trousers. Once
        # even one vertex of a tail triangle is free of Seat (bone zero), it
        # counts as a moving tail, so a passing cuff must clear it completely.
        self.tail_base=((skin[:,:4]==0)&(skin[:,4:8]>0)).any(1)
        packed,lookup=np.unique(skin[:,:8].copy().view('V8').ravel(),return_inverse=True)
        packed=packed.view('u1').reshape(-1,8)
        self.ids,self.w=packed[:,:4],packed[:,4:].astype('f')/255
        self.lookup=lookup.ravel()
        self.rest=np.column_stack((p,np.ones(len(p),'f')))
        self.points=np.empty_like(p)
        self.tris={}
        self.indices={}
        self.pairs=[(k+'.L',k+'.R') for k in ('leg','foot','cuff','lock','pendant')]
        for s in ('.L','.R'):
            self.pairs += [(a+s,b+s if b not in ('belt','tail') else b)
                for a,b in [('lock','bag'),('lock','belt'),('pendant','bag'),('pendant','belt'),
                            ('leg','tail'),('foot','tail')]]
        for key,v in self.groups.items():
            selected=self.faces[labels[self.faces[:,0]]==key]
            self.indices[key]=selected
            self.tris[key]=np.searchsorted(v,selected).tolist()

    def setup(self,body):
        keys=list(self.groups) if body else ('foot.L','foot.R','tail')
        self.active=np.unique(np.concatenate([self.groups[k] for k in keys]))
        self.parts=self.rest[self.active]
        self.influence=self.lookup[self.active]

    def deform(self,pal):
        skin=np.einsum('nkij,nk->nij',pal[self.ids],self.w)
        self.points[self.active]=np.einsum('nij,nj->ni',skin[self.influence],self.parts)

    def intersections(self):
        from mathutils.bvhtree import BVHTree
        pts=self.points
        groups={k:pts[v] for k,v in self.groups.items()}
        bounds={k:(p.min(0),p.max(0)) for k,p in groups.items()}
        trees={}
        def tree(k):
            if k not in trees:trees[k]=BVHTree.FromPolygons(groups[k].tolist(),self.tris[k],all_triangles=True)
            return trees[k]
        result={}
        mount=0
        for a,b in self.pairs:
            lo,hi=bounds[a];l,h=bounds[b]
            if (lo>h).any() or (l>hi).any():continue
            pairs=tree(a).overlap(tree(b))
            if not pairs:continue
            ai,bi=np.asarray(pairs).T
            A,B=pts[self.indices[a][ai]],pts[self.indices[b][bi]]
            if a=='leg.L' and b=='leg.R':
                # Required shared seam. Ignore coincident edge contacts only.
                same=np.max(np.abs(A[:,:,None,:]-B[:,None,:,:]),axis=-1).min((1,2))<1.e-6
                A,B=A[~same],B[~same]
                if not len(A):continue
            da,db=arm.signed(A,B),arm.signed(B,A)
            hits=(da.min(1)<-5.e-7)&(da.max(1)>5.e-7)&(db.min(1)<-5.e-7)&(db.max(1)>5.e-7)
            if a=='leg.L' and b=='tail':
                attached=self.tail_base[self.indices[b][bi]].all(axis=1)
                mount=int((hits&attached).sum())
                hits=hits&~attached
            if hits.any():result[a+'/'+b]=int(hits.sum())
        for a,b in self.seams:
            diff=np.abs(pts[a]-pts[b]).max()
            if diff>1.e-6:result['seam']=round(float(diff*1000),4)
        for s in ('.L','.R'):
            f=self.indices['leg'+s]
            def normal(v):return np.cross(v[f[:,0]]-v[f[:,1]],v[f[:,2]]-v[f[:,1]])
            flip=(normal(pts)*normal(self.rest[:,:3])).sum(1)<0
            if flip.any():result['reverse'+s]=int(flip.sum())
        return result,mount

    def gaps(self,terrain,r):
        theta=np.deg2rad(r[6])
        a,b=np.cos(theta),np.sin(theta)
        result={}
        for k in ('foot.L','foot.R','tail'):
            pts=self.points[self.groups[k]]
            if k!='tail':pts=pts[pts[:,1]<pts[:,1].min()+.065]
            x,y,z=pts.T
            ground=0 if int(r[1])==2 else terrain.height(r[3]+a*x+b*z,r[5]+a*z-b*x)
            result[k]=round(float((r[4]+y-ground).min()*1000),4)
        return result


def main(args):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('proof')
    ap.add_argument('--checks',default='ground,body,arms')
    ap.add_argument('--lod',default='0')
    ap.add_argument('--step',type=int,default=1)
    ap.add_argument('--start',type=int,default=0)
    ap.add_argument('--end',type=int,default=0)
    ap.add_argument('--strict',action='store_true')
    o=ap.parse_args(args)
    checks=set(o.checks.split(','))
    assert checks and checks<={'body','ground','arms'}
    if checks!={'ground'}:
        import bpy
        assert bpy.app.background
    proof=ROOT/'Proof'/o.proof
    assert proof.parent==ROOT/'Proof' and proof.name.startswith('Ramble')
    assert o.step>0 and o.start>=0
    p,e,hz=arm.read_clip(proof/'ramble-poses.bin')
    rows=np.loadtxt(proof/'ramble.csv',delimiter=',',skiprows=1)
    assert len(p)==len(rows) and np.array_equal(rows[:,0],np.arange(len(p)))
    assert np.isfinite(rows).all()
    assert 0<=o.start<(o.end or len(p))<=len(p)
    assert np.isin(rows[:,8:10],[0,1]).all()
    def fingerprint(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    shared=[proof/'ramble-poses.bin',proof/'ramble.csv',ROOT/'Art/Blocks.json',Path(arm.__file__),Path(__file__)]
    if 'ground' in checks:shared+=[arm.MODELS/'Vale.meshbin',ROOT/'Art/Vale-sets.json']
    hashes={p.name:fingerprint(p) for p in shared}
    terrain=Ground(rows[:,[3,5]]) if 'ground' in checks else None
    master=arm.read_mesh(arm.MESHES[0])
    info=arm.inventory(master,0)
    frames=list(range(o.start,o.end or len(p),o.step))
    sparse=bool(np.all(rows[:,1]>=3))
    rates=sorted(set(rows[:,21].astype(int).tolist())) if sparse and rows.shape[1]>=22 else []
    print('Ramble',len(frames),'samples',('sparse '+str(rates) if sparse else str(hz)+' Hz'),
          '/ step',o.step,flush=True)
    fail=[]
    for level in map(int,o.lod.split(',')):
        name=arm.MESHES[level]
        model=Parts(name,master,info)
        model.setup('body' in checks)
        if 'arms' in checks:arms=arm.Model(level,master,info,[.20,.46,.70])
        start=time.perf_counter()
        summary={}
        traces=[]
        for i in frames:
            if 'ground' in checks or 'body' in checks:model.deform(p[i])
            hits,mount=model.intersections() if 'body' in checks else ({},0)
            if 'arms' in checks:
                arms.deform(p[i],e[i])
                _,cross=arms.trace()
                hits.update({k:v['mm'] for k,v in cross.items() if not k.startswith('paw_trim/')})
            gaps=model.gaps(terrain,rows[i]) if terrain is not None else {}
            traces.append(dict(frame=i,hits=hits,gaps=gaps,tail_mount_pairs=mount))
            for key,val in hits.items():
                entry=summary.setdefault(key,dict(count=0,first=i,worst=i,value=0))
                entry['count']+=1
                if val>entry['value']:entry.update(worst=i,value=val)
        limits={}
        if terrain is not None:
            for key in ('foot.L','foot.R','tail'):
                values=[(r['gaps'][key],r['frame']) for r in traces]
                limits[key]={'min':min(values)}
                print(name,key,'min mm / frame',min(values),flush=True)
                if min(values)[0]<-2:fail.append((name,key,'sink',min(values)))
                if key!='tail':
                    stand=[v for v in values if rows[v[1],8+(key=='foot.R')]]
                    limits[key]['max_planted']=max(stand,default=None)
                    print(name,key,'max planted gap mm / frame',max(stand,default=None),flush=True)
                    if stand and max(stand)[0]>3:fail.append((name,key,'float',max(stand)))
        print(name,'seconds',round(time.perf_counter()-start,2),'review',summary,flush=True)
        if summary:fail.append((name,summary))
        mount=sum(trace['tail_mount_pairs']>0 for trace in traces)
        print(name,'intentional sewn tail contacts in',mount,'samples',flush=True)
        sources=hashes.copy()
        for suffix in ('.meshbin','Binding.bytes'):
            sources[name+suffix]=fingerprint(arm.MODELS/(name+suffix))
        report=dict(name=name,inputs_sha256=sources,checks=sorted(checks),step=o.step,rate=None if sparse else hz,source_rates=rates,summary=summary,
                    source_frames=len(rows),limits_mm_and_frame=limits,tail_mount_samples=mount,frames=traces)
        run='' if len(frames)==len(rows) else f'-{frames[0]}-{frames[-1]}-step{o.step}'
        dest=proof/('check-'+name+'-'+'-'.join(sorted(checks))+run+'.json')
        dest.write_text(json.dumps(report,separators=(',',':'),allow_nan=False),encoding='utf8')
    if fail and o.strict:raise ValueError(str(fail))


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
