"""Per-vertex shifts and influences for in-memory seam diagnostics only.
Existing game vertices and triangles are never changed on disk."""
from mathutils.kdtree import KDTree
import numpy as np,struct
from collections import defaultdict
from Direct import read,category
def write(objects,snapshots,root,proof,binding):
    bones={b['label']:i for i,b in enumerate(binding['bones'])}
    groups=defaultdict(list)
    for o in objects:
        if 10<=category(o)<=17:
            groups[(o['region'],o['key'],o.users_collection[0].name)].append(o)
    lookups={}
    for key,obs in groups.items():
        if not any(not np.array_equal(snapshots[o.name][0],read(o)) or any(g.name.startswith('Shoulder') for g in o.vertex_groups) for o in obs):continue
        xyz=[];delta=[];codes=[]
        for o in obs:
            old=snapshots[o.name][0][:,[0,2,1]]
            xyz.append(old)
            delta.append(read(o)[:,[0,2,1]]-old)
            palette=np.zeros((len(old),len(bones)))
            slots={g.index:bones[g.name] for g in o.vertex_groups}
            for i,vertex in enumerate(o.data.vertices):
                for g in vertex.groups:palette[i,slots[g.group]]=g.weight
            assert np.allclose(palette.sum(axis=1),1.,atol=.00005),o.name
            joints=np.argsort(-palette,axis=1,kind='stable')[:,:4]
            amount=np.take_along_axis(palette,joints,axis=1)
            amount=np.rint(amount/amount.sum(axis=1,keepdims=True)*255).astype('i')
            amount[:,0]+=255-amount.sum(axis=1)
            codes.append(np.concatenate((joints,amount),axis=1).astype('u1'))
        xyz=np.concatenate(xyz)
        tree=KDTree(len(xyz))
        for i,p in enumerate(xyz):tree.insert(p,i)
        tree.balance()
        lookups[key]=tree,np.concatenate(delta),np.concatenate(codes)
    for detail in ('','Walk','Hill'):
        stem='TravelerRiko'+detail
        data=(root/'Assets/Moss/Riko'/(stem+'.meshbin')).read_bytes()
        head,nv,nt,size=struct.unpack_from('<4sIII',data)
        assert size==40 and nv>0
        vertices=np.frombuffer(data,'<f',nv*10,16).reshape(-1,10)[:,:3].copy()
        faces=np.frombuffer(data,'<i',nt*3,16+40*nv).reshape(-1,3)
        sections=(proof.parent/(stem+'.slices')).read_text('utf-8-sig').splitlines()
        first=0;adjustments=[];worst=0
        for row in sections:
            end,*name=row.split('|')
            end=int(end);record=lookups.get(tuple(name))
            if record:
                tree,offsets,codes=record
                for i in np.unique(faces[first:end]):
                    p,j,d=tree.find(vertices[i])
                    if d>.000002:raise ValueError((name,i,vertices[i],list(p),float(d)))
                    worst=max(worst,d)
                    adjustments.append(struct.pack('<i3f',i,*offsets[j])+codes[j].tobytes())
            first=end
        assert first==nt and len(adjustments)>5000
        (proof/(stem+'.posefit')).write_bytes(struct.pack('<i',len(adjustments))+b''.join(adjustments))
        print('Offline proof',stem,len(adjustments),'source match max mm',1000.*worst,flush=True)
