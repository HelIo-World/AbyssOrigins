"""Sampled sections for Reg's distance meshes. All instances use the same rig.

The face has a doubled lip row and a shared seam across the back. If an artist
changes its topology, leave that surface at full resolution. The same policy
applies to other edited surfaces without parameter grids.
"""
from Bench import *
from Levels import reduced

def project(o,indices,faces):
    x=o.copy()
    for key in ('p','c','uv','ink','aux','binding','shut','smile'):
        if key in o:x[key]=o[key][indices]
    x['n']=normalise(o)[indices]
    x['f']=faces
    if 'weights' in o:
        x['weights']={k:np.asarray(a)[indices] if np.ndim(a) else a for k,a in o['weights'].items()}
    return x

def aperture(h,w,mouth,top):
    # Original order of the face sweep, including the shared rear row.
    idx=np.arange(h*w).reshape(h,w)
    idx[top+1,mouth-1:]=idx[top,mouth-1:]
    idx[top+1,0]=idx[top,0]
    used,reverse=np.unique(idx.ravel(),return_inverse=True)
    idx=reverse.reshape(idx.shape)
    f=quads(h,w,True)
    f=f[(f[:,0]//w)!=top]
    return idx,idx.ravel()[f]

def skull(o,level):
    w,mouth=128,29
    if len(o['f'])%w:return o
    h=len(o['f'])//w+2
    f=o['f']
    jump=np.where(np.diff(f[::w,1])!=w)[0]
    if len(jump)!=2 or jump[1]!=jump[0]+1:return o
    top=jump[0]+1
    grid,face=aperture(h,w,mouth,top)
    if not np.array_equal(f,face):return o
    p=o['p'][grid]
    openP=p+o['smile'][grid]
    tol=(.212,.393)[level]
    # Include the open shape in the error bound, and retain all boundary
    # vertices for the mouth's physical upper and lower loops.
    rows=reduced(np.concatenate((p,openP),axis=1),False,tol,21)
    I=np.unique(np.r_[rows,max(0,top-5):min(top+7,h)])
    cols=reduced(np.concatenate((p,openP),axis=0).swapaxes(0,1),True,tol,23)
    J=np.unique(np.r_[cols,0:mouth])
    pos=grid[I,:][:,J].ravel()
    indices=np.unique(pos)
    _,faces=aperture(len(I),len(J),mouth,int(np.flatnonzero(I==top)[0]))
    assert faces.max()==len(indices)-1
    return project(o,indices,faces)

def has_pattern(o):
    return (('Culottes' in o['name'] or 'Deep shell' in o['name']) or o['group']==TAPE)

def sections(o,p,level,tol):
    h,w,_,_=o['layout']
    if 'Culottes' in o['name']:
        # All sewn edges and welts keep every row in common. Retain enough
        # fabric to keep the dyed strips continuously above the surface.
        return np.arange(h),reduced(p.swapaxes(0,1),o['layout'][2],(.414,.792)[level],4)
    if 'Deep shell' in o['name']:
        # Measure the narrow pressed seam, chip colour and embossed depth at
        # the same time. Irregular local azimuth rings retain the cut edges.
        c=o['c'].reshape(h,w,-1).astype('d')
        combined=np.concatenate((p,c*(.033,.024)[level]),axis=2)
        e=(.573,.986)[level]
        I=reduced(combined,False,e,12)
        J=reduced(combined.swapaxes(0,1),True,e,34)
        return I,J
    if o['group']==TAPE:
        # Preserve both parallel stitch bands at game distance.
        return reduced(p,False,(.38,.82)[level],8),np.arange(w)
    return np.arange(h),np.arange(w)
