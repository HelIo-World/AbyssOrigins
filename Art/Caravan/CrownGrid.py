"""Fair square quad panels closing the open latitude at either end of a head."""
import numpy as np
from Form import quads
from functools import lru_cache
@lru_cache(None)
def disc(count):
    assert count%8==0
    k=count//4
    n=k+1
    grid=np.arange(n*n).reshape(n,n)
    # Begin at the occipital midline and trace the contour in body order.
    loop=np.r_[grid[0,k//2:0:-1],grid[:-1,0],grid[-1,:-1],grid[:0:-1,k],grid[0,k:k//2:-1]]
    v,u=np.mgrid[:n,:n]/(k*.5)-1.
    xz=np.dstack((u*np.sqrt(1.-.5*v*v),v*np.sqrt(1.-.5*u*u)))
    a=np.linspace(-np.pi,np.pi,count,endpoint=False)
    xz.reshape(-1,2)[loop]=np.c_[np.sin(a),np.cos(a)]
    for _ in range(116):
        xz[1:-1,1:-1]=(xz[1:-1,:-2]+xz[1:-1,2:]+xz[:-2,1:-1]+xz[2:,1:-1])*.25
    x,z=xz[1:-1,1:-1].reshape(-1,2).T
    radius=np.hypot(x,z)[:,None]
    index=(np.arctan2(x,z)+np.pi)*count/(2*np.pi)
    return loop,grid[1:-1,1:-1].ravel(),quads(n,n),radius,index
def panels(edge,y,ring,offset):
    loop,interior,quads0,r,ix=disc(len(edge))
    ids=np.empty(len(loop)+len(interior),np.int32)
    ids[loop]=ring
    ids[interior]=offset+np.arange(len(interior))
    center=(edge.max(0)+edge.min(0))*.5
    center[1]=y
    a=np.floor(ix).astype(int)%len(edge)
    t=(ix%1.)[:,None]
    sample=edge[a]*(1.-t)+edge[(a+1)%len(edge)]*t
    p=center+r*(sample-center)
    p[:,1]=y+(p[:,1]-y)*r[:,0]
    return p,ids[quads0]
