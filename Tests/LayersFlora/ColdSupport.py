from pathlib import Path
from math import *
import struct,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
project=Path(__file__).resolve().parents[2]
art=project/'Art/LayersFlora'
arrangement=json.loads((art/'GroveLayout.json').read_text())
output=project/'Proof/LayersFlora/BankCheck.json'
cache={}
dtype=np.dtype([('p','<f4',3),('n','<f4',3),('c','u1',4),('t','<f2',4),('a','<f2',2)])
def load(q):
    if q in cache:return cache[q]
    file=project/'Assets/Moss/Goblet/Mesh'/(q+'.meshbin')
    if not file.is_file():
        file=project/'Assets/Moss/LayersFlora/Mesh'/(q+'.meshbin')
    with open(file,'rb') as f:
        tag,n,count,stride=struct.unpack('<4sIII',f.read(16))
        assert tag==b'MSH1' and stride==dtype.itemsize
        raw=np.fromfile(f,dtype=dtype,count=n)
        p=raw['p'].astype(np.float32)
        faces=np.fromfile(f,dtype='<i4').reshape((-1,3))
        cache[q]=p,faces,np.stack((p.min(axis=0),p.max(axis=0)))
        return cache[q]
def turn(a):
    s=sin(a);c=cos(a)
    return np.asarray([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)


# Every accepted socket, every installed parent crown and child resolution.
# Use local transforms independently of the placement pre-pass.
proof=project/'Proof/LayersFlora'
source='Live' if '--live-banks' in sys.argv else 'Cold'
packed=(proof/(source+'Layout.bin')).read_bytes()
data=[]
k=4
while k<len(packed):
    cell,count=struct.unpack_from('<HH',packed,k);k+=4
    for _ in range(count):
        tag,*components=struct.unpack_from('<B10f',packed,k)
        k+=41
        p,x,y,z=np.array(components[:3]),np.array(components[3:6]),components[6],np.array(components[7:])
        data.append((cell,tag,p,np.stack([x,[0.,y,0.],z])))
print('Records',len(data),flush=True)
shell={}
fail=[]
counts={}
for row in (proof/(source+'Hosts.tsv')).read_text().splitlines():
    i,host,*q=row.split()
    index=int(i)
    cell,role,center,U=data[index]
    if host not in shell:
        shell[host]=[tree(*load(host+suffix)[:2]) for suffix in ('','Far')]
    M=np.array(q,dtype=float).reshape(3,4)
    inv=np.linalg.inv(M[:,:3]).T
    p=(center-M[:,3])@inv
    T=U@inv
    hits=0
    loss=[]
    for j in range(2):
        verts,faces,_=load(['Pearl','Tiers','Hoar'][role]+str(j))
        addon=tree(verts@T+p,faces)
        for lod,target in enumerate(shell[host]):
            if addon.overlap(target):hits+=1
            else:loss.append(f'{j}-{lod}')
    counts[host]=counts.get(host,0)+1
    if hits<4:fail.append([index,host,loss])
    if (len(fail)+sum(counts.values()))%300==0:print(counts,len(fail),'misses',flush=True)
print(counts,len(fail),'misses',fail[:3],flush=True)
(proof/(source+'Contacts.json')).write_text(json.dumps(dict(total=counts,misses=fail),indent=1))
assert not fail
