"""Measure the modified original mesh only. No edits."""
from Direct import read,category
import numpy as np
def run(proof,mode,objects,snapshots):
    peak=0;lo=1;hi=1;edges=0;maxweights=0
    result=[]
    for o in objects:
        if category(o)<10 or category(o)>17:continue
        src=snapshots[o.name][0]
        dst=read(o)
        if np.array_equal(src,dst):continue
        m=o.data
        triangles=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',triangles.ravel())
        def normal(p):
            a,b,c=p[triangles.T]
            return np.cross((b-a),(c-a))
        previous=normal(src);current=normal(dst)
        n0=np.linalg.norm(previous,axis=1);n1=np.linalg.norm(current,axis=1)
        active=n0>1.e-12
        if not np.any(active):continue
        d=np.sum(previous*current,axis=1)[active]/(n0[active]*n1[active])
        angle=np.rad2deg(np.arccos(np.clip(d,-1.,1.))).max()
        ratio=n1[active]/n0[active]
        peak=max(peak,angle);lo=min(lo,ratio.min());hi=max(hi,ratio.max())
        weights=max(sum(g.weight>1.e-6 for g in v.groups) for v in m.vertices)
        maxweights=max(maxweights,weights)
        result.append((float(angle),o.name,len(m.vertices),round(float(ratio.min()),3),round(float(ratio.max()),3),weights))
        if o.get('key') in ('Elbow skin','Rounded cuff with return','Sleeve • upper'):
            v=dst[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0.,1350.,0.]
            w=o['knots'][1]
            for row in v.reshape((-1,w,3)):
                t=row.mean(axis=0)
                if abs(t[1]-497.)<8.:print('Centre',o.name,t.round(2))
            if o.get('key')=='Sleeve • upper':print('Cap y',o.name,v[:,1].min())
    print('Peak rest normal delta',peak,'area ratio range',lo,hi,'nonzero influences',maxweights)
    (proof/(mode+'-quality.txt')).write_text('\n'.join(str(x) for x in sorted(result,reverse=True)),'utf-8')
