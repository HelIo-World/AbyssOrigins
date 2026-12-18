"""A matched, open shoulder socket, with one shared 36-point border per side.
The chest and soft arms stay editable as separate patches. There is no hidden
overlapping bicep under the chest. All levels use the same position, normals
and binding along the border.
"""
from Form import *

def bridge(chest,sleeve):
    h,w,_,_=chest.pop('layout')
    assert (h,w)==(81,64)
    # Map a rectangular grid opening to the proximal ring. Front, acromion,
    # back of the shoulder, then down into the axilla. Leave extra rows at
    # the neck and the belly where the colour changes.
    rows=np.r_[0:19,23,26,29,32,34,36,37,38,39:h]
    ids=np.arange(w*len(rows)).reshape(-1,w)
    at=18
    low=6
    high=16
    faces=quads(len(rows),w,True).reshape(-1,w,4)
    keep=np.ones(faces.shape[:2],bool)
    keep[at:at+8,low:high]=False
    keep[at:at+8,w-high:w-low]=False
    F=faces[keep]
    rim=np.r_[ids[at+4:at:-1,low],ids[at,low:high],
              ids[at:at+8,high],ids[at+8,high:low:-1],ids[at+8:at+4:-1,low]]
    rim=np.roll(rim,3)
    opposite=(rim//w)*w+(w-rim%w)
    keep=np.unique(F)
    remap=np.full(ids.size,-1,int)
    remap[keep]=np.arange(len(keep))
    rim,opposite=remap[rim],remap[opposite]
    assert np.min(rim)>=0 and np.min(opposite)>=0 and len(rim)==36
    old=((rows[:,None]*w+np.arange(w)[None,:]).ravel())[keep]
    for key in ('p','c','uv','aux'):chest[key]=chest[key][old].copy()
    chest['f']=remap[F]
    cp=chest['p']
    def circle(a):return spline(a,3,True)
    jacket=circle([
        (55,603,55),(69,581,57),(83,565,51),(91,556,39),
        (94,553,24),(92,556,9),(87,566,-4),(83,583,-8),
        (81,602,-4),(78.5,617,9),(72,626,27),(63,620,43)])
    hollow=circle([
        (66,624,61),(81,609,65),(98,600,62),(109,595,49),
        (113,593,34),(111,597,18),(106,607,7),(95,616,3),
        (84,626,7),(78,635,17),(71,640,33),(65.5,635,49)])
    knots=np.stack((cp[rim],jacket,hollow,sleeve[24],sleeve[32]))
    sleeve[:24]=spline(knots.reshape(5,-1),8)[:24].reshape(24,36,3)
    # Fair the sleeve and chest together, including the four corners of the
    # opening. Leave the neckline, outside of the ribcage and free arm fixed.
    size=len(cp)
    arms=np.arange(size,size+24*36)
    upper=sleeve[1:25].reshape(-1,3)
    joint=np.r_[rim,arms][quads(25,36,True)]
    mirrorjoint=np.r_[opposite,arms+len(arms)][quads(25,36,True)]
    allpoints=np.vstack([cp,upper,upper*[-1,1,1]])
    edges=np.concatenate([chest['f'],joint,mirrorjoint])
    fr,to=np.unique(np.sort(np.column_stack((edges.ravel(),np.roll(edges,1,axis=1).ravel())),axis=1),axis=0).T
    fr,to=np.r_[fr,to],np.r_[to,fr]
    power=np.full(len(allpoints),.40)
    power[:size]=0.
    for idx in (rim,opposite):
        power[np.unique(to[np.isin(fr,idx)])]=.30
        power[idx]=.58
    power[arms[-5*36:]]=0
    power[arms[-5*36:]+len(arms)]=0
    counts=np.bincount(fr)
    for j in range(12):
        average=np.array([np.bincount(fr,weights=axis[to])/counts for axis in allpoints.T]).T
        allpoints=mix(allpoints,average,power[:,None])
    cp[:]=allpoints[:size]
    cp[opposite]=cp[rim]*[-1,1,1]
    sleeve[:25]=allpoints[np.r_[rim,arms]].reshape(25,36,3)
    return rim,opposite

def fuse(chest,sleeve,borders):
    # Matched edges have the same normals and outline radius on both sides.
    r,l=borders
    sn=normalise(sleeve)
    cn=normalise(chest)
    boundary=norm(sn[:36]+cn[r])
    sn[:36]=cn[r]=boundary
    cn[l]=boundary*[-1.,1.,1.]
    chest['n']=cn
    sleeve['n']=sn
    sleeve['c'][:36]=chest['c'][r]
    shoulder=np.array(sleeve['ink'])
    chest['ink']=np.full(len(cn),float(chest['ink']))
    chest['ink'][r]=chest['ink'][l]=shoulder[:36]

