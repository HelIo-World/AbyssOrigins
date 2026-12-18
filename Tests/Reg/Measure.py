"""Verify final packed skin against the real soles, not just the IK markers.
Run after Track.ps1. No editor or rendering process is needed.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import struct, hashlib, json, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Proof'/'Reg'
MESH=ROOT/'Assets'/'Moss'/'Reg'/'Mesh'
V=np.dtype([('p','<f4',3),('n','<f4',3),('c','u1',4),('uv','<f2',4),('aux','<f2',2)])
B=np.dtype([('j','u1',4),('w','u1',4),('morph','<f2',4)])
def read(stem):
    main=(MESH/(stem+'.meshbin')).read_bytes()
    extra=(MESH/(stem+'Binding.bytes')).read_bytes()
    code,num,nfaces,stride=struct.unpack_from('<4sIII',main)
    assert code==b'MSH1' and stride==V.itemsize and len(main)==16+num*stride+nfaces*12
    assert struct.unpack_from('<4sII',extra)==(b'BND1',num,41)
    assert hashlib.sha256(main[16:16+num*stride]).digest()==extra[12:44]
    v=np.frombuffer(main,V,num,16)
    f=np.frombuffer(main,'<i4',nfaces*3,16+num*stride).reshape(-1,3)
    b=np.frombuffer(extra,B,num,44)
    assert len(extra)==44+B.itemsize*num and b['j'].max()<41 and np.all(b['w'].sum(1)==255)
    assert f.min()>=0 and f.max()<num
    for vals in (v['p'],v['n'],v['uv'],v['aux'],b['morph']):assert np.isfinite(vals).all()
    assert np.all(np.abs(np.linalg.norm(v['n'],axis=1)-1.)<.002)
    return v,b,f
def readtrack(name):
    p=np.fromfile(OUT/(name+'.track'),'<f4').reshape(-1,504)
    meta=np.fromfile(OUT/(name+'.path'),'<f4').reshape(-1,12)
    assert len(p)==len(meta) and np.all(np.isfinite(p)) and np.all(np.isfinite(meta))
    return p,meta
def deform(P,B,p):
    # Apply packed linear blending with the same palette as Pose.hlsl.
    A=p[:,12:].reshape(-1,41,3,4)
    U=np.concatenate((P,np.ones((len(P),1),'f')),1)
    xyz=np.zeros((len(p),len(P),3),'f')
    for col in range(4):
        J=B['j'][:,col];W=B['w'][:,col]/np.float32(255.)
        if W.max()==0:continue
        for k in np.unique(J[W>0]):
            ids=np.where((J==k)&(W>0))[0]
            r=np.einsum('ijk,nk->inj',A[:,k],U[ids])
            xyz[:,ids]+=r*W[ids][None,:,None]
    return xyz
def report_soles(v,b,track):
    p,meta=readtrack(track)
    soles=(v['p'][:,1]<.022)&(v['uv'][:,2]==34)
    q=v['p'][soles]
    assert len(q)>16
    x,y,z=deform(q,b[soles],p).transpose(2,0,1)
    rx,ry,rz,u,w,scale,left,right,onhills,speed,turn,t=meta.T[:,:,None]
    C=1.-2.*u*u;S=2.*u*w
    X=rx+scale*(x*C+z*S);Z=rz+scale*(z*C-x*S);Y=ry+scale*y
    floor=onhills*(.12*np.sin(1.461*Z)+.12*X+.029*np.sin(7.1*Z+2.41*X))
    H=1000.*(Y-floor)
    a,b=H[:,q[:,0]<0],H[:,q[:,0]>0]
    # Small lift above the floor of a planted boot includes bevels and flex.
    e=np.stack((a.min(axis=1),b.min(axis=1)),1)-meta[:,6:8]*1000.*scale
    i=np.unravel_index(np.argmin(e),e.shape);j=np.unravel_index(np.argmax(e),e.shape)
    gap=(x[:,q[:,0]>0].min(1)-x[:,q[:,0]<0].max(1))*scale[:,0]*1000.
    drift=[]
    for side,mask in enumerate((q[:,0]<0,q[:,0]>0)):
        low=mask&(q[:,1]<.0005)
        # Horizontal, full-foot contact. Check local-to-world sliding on
        # straight level paths after acceleration and before deceleration.
        stable=(H[:,low].max(axis=1)<.24)&(meta[:,6+side]<.00001)&(meta[:,11]>1.)
        delta=np.linalg.norm(np.diff(np.stack([X[:,low].mean(1),Z[:,low].mean(1)],1),axis=0),axis=1)*1000.
        drift.extend(delta[stable[1:]&stable[:-1]].tolist())
    return dict(frames=len(p),minMM=round(float(e[i]),4),atMin=int(i[0]),maxMM=round(float(e[j]),4),atMax=int(j[0]),
        innerGapMM=round(float(gap.min()),2),fullContactDriftMM=round(max(drift),4) if drift else None)
def main():
    out={}
    for a,b in [('amble','small'),('sprint','dash')]:
        large,_=readtrack(a);tiny,_=readtrack(b)
        assert np.max(np.abs(large-tiny))<.0002,(a,b)
    for lod in ('','Walk','Hill'):
        key='TravelerReg'+lod
        v,b,f=read(key);soles={}
        for name in ('still','hello','amble','sprint','pivot','hillside','small','dash','ramp','bank','cut'):
            r=soles[name]=report_soles(v,b,name)
            print(lod or 'Master',name,'floor',r['minMM'],r['maxMM'],'gap',r['innerGapMM'],'drift',r['fullContactDriftMM'])
        out[key]=dict(vertices=len(v),triangles=len(f),soles=soles)
    (OUT/'sole_audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    if '--strict' in sys.argv:
        assert all(r['minMM']> -1.6 and r['maxMM']<1.9 and r['innerGapMM']>23 and
                   (r['fullContactDriftMM'] or 0.)<.35 for m in out.values() for r in m['soles'].values())
if __name__=='__main__':main()
