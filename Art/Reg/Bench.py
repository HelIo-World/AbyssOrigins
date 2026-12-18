"""Drawing space for the fourth-layer explorer. All dimensions in mm.
+X is his left. +Y goes down from the taller horn. +Z faces the viewer.
This module and Form.py only run in a new, background Blender process.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import Form as F
from Form import *
import hashlib
BASE=HERE.parent.parent
OUT=BASE/'Assets'/'Moss'/'Reg'/'Mesh'
PROOF=BASE/'Proof'/'Reg'
HEIGHT=1360.
def world(p):
    return ((np.asarray(p)-[0.,HEIGHT,0.])*[.001,-.001,-.001]).astype('f')
F.world=world;F.OUT=OUT;F.D=HERE
HEAD='01 Skull'
EYE='02 Eyes'
LIP='03 Voice'
HAIR='04 Fringe'
HAT='05 Dome'
GLASS='06 Oculus'
BODY='07 Thorax'
RING='08 Collar'
CAPE='09 Cape'
TAPE='10 Braids'
BELT='11 Knot'
PANT='12 Trouser'
SHIN='13 Boot'
SLEEVE='14 Arm'
HAND='15 Hand'
SKIN='d7ba8e'
CHEEK='ab6760'
HAZEL='513e35'
HIDE='352933'
TRIM='272b3a'
NAVY='313747'
EDGE='414957'
IRON='9aadb2'
STEEL='78858e'
ASH='b7c6ca'
def mark():return len(data)
def items(start):return data[start:] if isinstance(start,int) else [start]
def at(start,joint):
    for o in items(start):o['joint']=joint
def place(start,offset,matrix=None):
    for o in items(start):
        if matrix is not None:
            if np.linalg.det(matrix)<0:o['f']=o['f'][:,::-1].copy()
            for name in ('p','n','shut','smile'):
                if name in o and o[name] is not None:o[name]=o[name]@matrix.T
        o['p']+=offset
def axis(t,forward=(0,0,1)):
    t=unit(t);u=unit(np.cross(t,forward))
    return np.column_stack([u,t,np.cross(u,t)])
def pair(start):
    # Reflect surface samples and their *annotations* across the median plane.
    for o in list(items(start)):
        n=mirror(o,o['name']+' R')
        if 'joint' in o:n['joint']=o['joint'].replace('.L','.R')
        for key in ('shut','smile'):
            if key in o:n[key]=o[key]*[-1.,1.,1.]
        if 'weights' in o:
            n['weights']={b.replace('.L','.R'):w for b,w in o['weights'].items()}
def rotY(a):
    return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def rotZ(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def rotX(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def radial(name,rows,c,kind=34,ink=.77,group=HAT,exponent=1,seg=40,k=1,closed=False,fn=None,paint=None,**kwargs):
    # Local xy disc facing +Z. A section is (radius, depth), center outward,
    # or (radius, depth, y-radius) for elliptical parts.
    r=spline(rows,k,closed)
    a=np.arange(seg)[None,:]*(2*pi/seg)
    x=r[:,:1].clip(.02)*signed(np.sin(a),exponent)
    y=-(r[:,:1] if r.shape[1]<3 else r[:,2:3]).clip(.02)*signed(np.cos(a),exponent)
    z=r[:,1:2]+np.zeros_like(x)
    p=np.stack([x,y,z],-1)
    if fn is not None:p=fn(p,a,r)
    if paint is not None:c=paint(col(c),p,a,r)
    return grid(name,p,c,kind,ink,group,True,closed,flip=True,**kwargs)
def hoop(name,path,r,material=EDGE,kind=34,ink=.53,group=HAT,k=3,seg=8,closed=True,**kw):
    return sweep(name,[[*p,r] for p in path],material,kind,ink,group,seg=seg,k=k,closed=closed,**kw)
def disc(name,shape,c,kind=12,group=EYE,ink=0.,n=4):
    outline=np.array(shape)
    d=np.linspace(.0001,1,n)[:,None,None]
    x=outline.mean(0)
    return grid(name,x+(outline[None,:,:]-x)*d,c,kind,ink,group,loop=True,flip=True)
def griddot(name,point,r,c,group=EYE,kind=12,ink=0.,steps=7,seg=12):
    return egg(name,point,r,c,kind,ink,group,steps=steps,seg=seg)
def interp(rows,y):
    return [np.interp(y,rows[:,0],rows[:,j]) for j in range(1,rows.shape[1])]
def seal(name,p,c,kind,group,ink=.7,k=3):
    # Rounded rectangular cord with a flat face. p is a closed four-corner loop.
    return sweep(name,p,c,kind,ink,group,power=.46,k=k,seg=12,closed=True)
def strip(o,shut=None,smile=None,weights=None):
    if shut is not None:o['shut']=np.asarray(shut).reshape(-1,3)-o['p']
    if smile is not None:o['smile']=np.asarray(smile).reshape(-1,3)-o['p']
    if weights is not None:o['weights']=weights
    return o
def stroke(name,p,c,group,r=.76,k=2,seg=6,closed=False,kind=12):
    # True thin strokes, avoiding reliance on backface outlines at flat angles.
    return wire(name,p,c,r,group,k=k,seg=seg,closed=closed,kind=kind)
def paintid(axial):
    return np.rint(np.clip(axial,0.,255.)).astype('u1')
def stops(c1,c2,value):return mix(col(c1),col(c2),np.asarray(value)[...,None])
def rounded(t,p=1.):
    return signed(np.sin(t),p),signed(np.cos(t),p)
def clamp(t):return np.clip(t,0.,1.)
def parallel(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def configure():
    from Measure import transform
    for i,o in enumerate(data):
        transform(o)
        o['code']=i
        o['name']=('%03d '%i)+o['name']
        assert 'joint' in o or 'weights' in o, o['name']
        for k in ('c','uv','p','aux'):
            assert np.isfinite(o[k]).all(),(o['name'],k)
def report():
    ret={}
    for o in data:
        g=o['group']
        values=ret.setdefault(g,dict(parts=0,vertices=0,triangles=0,lo=np.ones(3)*np.inf,hi=np.ones(3)*-np.inf))
        values['parts']+=1;values['vertices']+=len(o['p']);values['triangles']+=len(triangles(o['f']))
        values['lo']=np.minimum(values['lo'],o['p'].min(0))
        values['hi']=np.maximum(values['hi'],o['p'].max(0))
    return ret
def spit(filename,info):
    Path(filename).write_text(json.dumps(info,indent=2,ensure_ascii=False,default=lambda x:np.asarray(x).tolist()),encoding='utf8')
