"""Surface overlap only. Uses cut planes instead of proximity to a joint."""
from Kit import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def make_group(src,tags,y=None,match=None):
    names=[];where=[];P=[];T=[];off=0
    for o in src:
        if o['bind'] not in tags or match and not match(o):continue
        pts=o['p'];f=triangles(o['f'])
        if y is not None:f=f[(pts[f,1].mean(1)>=y[0])&(pts[f,1].mean(1)<y[1])]
        if not len(f):continue
        ids,f=np.unique(f,return_inverse=True)
        labels=len(names)
        f=f.reshape(-1,3)
        P.append(pts[ids]);T.append(f+off)
        off+=len(ids)
        names.append(o['name'])
        where.append(np.full(len(f),labels,dtype='i'))
    if not P:return None
    P=np.concatenate(P);T=np.concatenate(T);where=np.concatenate(where)
    return (BVHTree.FromPolygons(P.tolist(),T.tolist(),all_triangles=True),where,names,T,P)
def check_groups(a,b,details=3):
    if not a or not b:return []
    m=a[0].overlap(b[0])
    if not m:return []
    pairs=np.array(m)
    names={}
    for aa,bb in pairs:
        key=a[2][a[1][aa]]+' x '+b[2][b[1][bb]]
        if key not in names:names[key]=[]
        names[key].append(aa)
    out=[]
    for key,indices in sorted(names.items(),key=lambda pair:-len(pair[1]))[:details]:
        q=a[4][a[3][indices]].mean(1)
        out.append([key,len(indices),q.mean(0).round(2).tolist()])
    return out
def arm_tags(s):
    return tuple(arm_side(s,n) for n in ('Forearm','Palm','Fingers','Thumb'))
def leg_tags(s):
    return tuple(arm_side(s,n) for n in ('Boot','Shin','Thigh','Stocking'))
def static(src):
    items={}
    def register(name,tags,y=None,match=None):items[name]=make_group(src,tags,y,match)
    for s in [-1,1]:
        key=str(s)
        register('leg'+key,leg_tags(s))
        register('load'+key,arm_tags(s))
        register('tail'+key,[arm_side(s,'Tail')],(355.,900.))
    register('upper',('Jacket','Torso','Whistle','Pouch','Keeper','Belt'))
    register('coat',('Jacket',))
    register('belongings',('Pouch','Keeper'))
    for x,y in [('leg-1','leg1')]+[(s+key,t) for key in ('1','-1') for s in ('tail','load') for t in ('upper','leg'+key)]+[('tail'+k,'load'+k) for k in ('1','-1')]+[('leg'+k,'coat') for k in ('1','-1')]:
        print('Check',x,y,check_groups(items[x],items[y]))
    for s in [-1,1]:
        key=str(s)
        tag=[arm_side(s,'Forearm')]
        items0=make_group(src,tag,match=lambda o:'rivet' not in o['name'])
        for o in src:
            if o['bind'] in tag and 'rivet' in o['name']:
                pos=o['p'].mean(0)
                print('Rivet base',o['name'],pos.round(1),round(items0[0].find_nearest(Vector(pos))[3],2))
