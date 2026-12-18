"""Fit the existing headwater to the 9 km flower bowl without editing Vale.
Run from the project root with the same environment as TrailBake.py.
Bake an extra vertex stream and one bank table. All samples are in metres.
"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import TrailBake as t

t.X0,t.Z0,t.X1,t.Z1=-32,-24,32,40
t.NX=t.NZ=1025
t.CELL=1/16


def fade(a,b,x):
    q=np.clip((x-a)/(b-a),0,1)
    return q*q*(3-2*q)


def margin(x,z):
    return np.minimum(24-np.abs(x),np.minimum(17+z,30-z))


def prepare():
    v,f,sets=t.source('Vale')
    land=sets[0][0]
    end=f[:land].max()+1
    x,y,z=v[:end].T
    # A low, crooked saddle at the western lip, between the two root fans.
    # The walls on either side and the original clearing stay intact.
    slot=z+4.78+.54*np.sin(x*.44)
    pass_weight=fade(-12.4,-16.5,x)*fade(7.7,2.5,np.abs(slot))
    grade=.95+.12*np.cos(.42*x+.27*z)+.04*np.sin(1.03*z-.42*x)
    change=pass_weight*(grade-y)
    # The channel runs under the southern outcrop. Hide its old tail entirely.
    change+=fade(-13.3,-16.65,z)*np.maximum(0,.83-y)
    valid=np.ones(len(f),bool)
    extra=np.zeros((len(v),2),'<f2')
    first=0
    for last,group,_ in sets:
        if group=='10 Distant reaches':
            valid[first:last]=False
            extra[f[first:last],1]=1
        first=last
    y+=change.astype('<f2').astype('f')
    h=t.grid(v,f[:land])
    assert np.isfinite(h).all()
    # Bury the perimeter under the adjoining terraces; do not bake the
    # buried skirt into foot heights. Touching vertices never get separated.
    extra[:end,0]=change-np.minimum(30,np.maximum(0,-margin(x,z))*3.6)
    assert not extra[f[valid],1].any()
    brook,w,sets=t.source('Brook')
    water=t.grid(brook,w[:sets[0][0]])
    valid[:land]=False
    return v,f[valid],h,water,extra


def columns(v,f,h):
    mask=np.zeros((3,h.size),bool)
    boom=np.zeros(h.size,np.uint16)
    for i,y in t.raster(v,f,True):
        q=y-h.ravel()[i]
        for j,(lo,hi) in enumerate(((.03,.4),(.14,.99),(.7,1.75))):
            mask[j,i[(q>=lo)&(q<=hi)]]=True
        k=(q>-.1)&(q<4)
        np.bitwise_or.at(boom,i[k],np.left_shift(1,(np.maximum(0,q[k])*4).astype(int)).astype('H'))
    blocks=np.zeros_like(h,bool)
    for band,r in zip(mask,(.25,.32,.39)):
        blocks|=nd.distance_transform_edt(~band.reshape(h.shape))*t.CELL<=r
    return blocks,boom.reshape(h.shape)


def route(field,x,z):
    # One direction per 12.5 cm square. Use broad gaps between roots, not
    # Euclidean bearings through trunks. Unreachable samples borrow a neighbour.
    q=field[::2,::2]
    open_=q>.018
    ids=np.arange(q.size).reshape(q.shape)
    edges=[]
    cost=1+.48/(.14+np.maximum(q,0))**2
    for dz,dx in [(1,0),(0,1),(1,1),(1,-1)]:
        a=(slice(dz,None),slice(max(0,dx),None if dx>=0 else -1))
        b=(slice(None,-dz or None),slice(max(-dx,0),None if dx<=0 else -1))
        good=open_[a]&open_[b]
        weight=(cost[a][good]+cost[b][good])*np.hypot(dz,dx)*.5
        edges.append((ids[a][good],ids[b][good],weight))
    a,b,c=map(np.concatenate,zip(*edges))
    adj=coo_matrix((c,(a,b)),(q.size,q.size)).tocsr()
    src=ids[(-5-t.Z0)*8,(-27-t.X0)*8]
    dist,p=dijkstra(adj,indices=src,directed=False,return_predecessors=True)
    start=ids[(0-t.Z0)*8,round((-1.25-t.X0)*8)]
    assert np.isfinite(dist[start]),'Isolated west shelf'
    p[src]=src
    walk=[]
    here=start
    while here!=src:
        j,i=divmod(here,q.shape[1])
        walk.append((i/8+t.X0,j/8+t.Z0,q[j,i]))
        here=p[here]
    print('BANK from spawn to terrace, min gap %.3f'%min(m for _,_,m in walk))
    print('via',' '.join('%.2f,%.2f'%(a,b) for a,b,_ in walk[::10]))
    ok=np.isfinite(dist).reshape(q.shape)
    p[~ok.ravel()]=src
    ahead=ids.copy()
    for _ in range(7):ahead=p[ahead]
    j,i=np.divmod(ahead,q.shape[1])
    indices=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True)
    # Pack a point 7 steps ahead, in signed 1/16 metre offsets.
    j=np.repeat(np.repeat(j[tuple(indices)],2,0),2,1)[:len(z),:len(x[0])]
    i=np.repeat(np.repeat(i[tuple(indices)],2,0),2,1)[:len(z),:len(x[0])]
    offset=lambda a:np.clip(a,-127,127).astype('h') & 255
    return offset(i*2-(x-t.X0)*16) | (offset(j*2-(z-t.Z0)*16)<<8)


def main():
    v,f,h,water,extra=prepare()
    blocked,beam=columns(v,f,h)
    z,x=np.ogrid[t.Z0:t.Z1+t.CELL/2:t.CELL,t.X0:t.X1+t.CELL/2:t.CELL]
    edge=margin(x,z)
    wet=(h<=water+.046)&(edge>-.5)
    slope=np.hypot(*np.gradient(nd.gaussian_filter(h,1.8),t.CELL))
    forbidden=(slope>.64)&(edge>-.25)
    forbidden|=nd.distance_transform_edt(~wet)*t.CELL<=.28
    good=~(blocked|forbidden)
    sdf=(nd.distance_transform_edt(good)-nd.distance_transform_edt(~good))*t.CELL
    sdf=np.minimum(sdf,nd.gaussian_filter(sdf,1.12))-.019
    steer=route(sdf,x,z)
    # Heights, contact distance, 16 vertical occupancy bands, downhill hints.
    pack=np.stack([np.rint(h*1000),np.rint(sdf.clip(-16,16)*1000),beam,steer],axis=-1)
    folder=t.OUT/'Reach'
    folder.mkdir(exist_ok=True,parents=True)
    pack.astype('<i2').tofile(folder/'BrookFloor.bytes')
    extra.tofile(t.SRC/'CreekFit.bytes')
    print('BANK',extra.shape,pack.shape,'range',h.min(),h.max())


if __name__=='__main__':
    main()
