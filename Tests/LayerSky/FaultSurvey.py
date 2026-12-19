"""Project the actual editor templates through the cliff shader equations.
Run Quarry.ps1 to refresh the binary probes. Only one sector is resident.
Every distance in this file is in metres; angles in turns, slope in radians.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import json,sys,struct
import numpy as np

OUT=Path(__file__).resolve().parents[2]/'Proof'/'LayerSky'
A,B,W,H=12,45,12,16
BOTTOM=-3072
TAU=2*np.pi
BUDGET=168000
def load():
    global mapData,strip,library
    # Reproduces the half precision texture (including the route guard).
    mapData=np.fromfile(OUT/'FaultField.bin','<f4').reshape(1441,288,4).astype('f2').astype('f4')
    strip=np.fromfile(OUT/'FaultPath.bin','<f4').reshape(-1,5)
    library=[]
    with (OUT/'FaultTemplates.bin').open('rb') as f:
        while h:=f.read(8):
            size,count=struct.unpack('<2i',h)
            p=np.frombuffer(f.read(48*size),'<f4').reshape(-1,12)
            triangles=np.frombuffer(f.read(12*count),'<i4').reshape(-1,3)
            assert np.isfinite(p).all() and len(p)==size and len(triangles)==count
            assert np.all(np.abs(np.linalg.norm(p[:,3:6],axis=1)-1)<.005)
            assert triangles.min()>=0 and triangles.max()<size
            library.append((p,triangles))
    assert len(library)==46 and len(strip)==int(strip[-1,0]*2)+1 and np.all(np.diff(strip[:,0])==.5)
    assert np.min(mapData[:,:,0]-mapData[:,:,1])>8.5
    for p,f in library:
        assert (p[:221]==library[0][0]).all() and (f[:384]==library[0][1]).all()
    return mapData,strip,library

def region(row):
    y=BOTTOM+128*row+64
    return 0 if y>=1984 else 1 if y>=-128 else 2 if y>=-1536 else 3 if y>=-2944 else 4
def first(row,arc):
    return 1+9*region(row)+3*((arc+(row*7)%11+arc//4)%3)
def fetch(u,y,c):
    x=u*288
    y=np.clip((y-BOTTOM)*.25,0,1440)
    u=np.floor(x).astype('i');v=np.floor(y).astype('i')
    l=u%288;r=(u+1)%288;t=np.minimum(1440,v+1)
    a=x-u;b=y-v
    return (1-b)*((1-a)*mapData[v,l,c]+a*mapData[v,r,c])+b*((1-a)*mapData[t,l,c]+a*mapData[t,r,c])

def backing(u,y):
    # Exact ray distance in the shell cross section. Each horizontal slice
    # meets three points per cell: the two verticals and the active diagonal.
    x=144*u
    j=np.floor(x).astype('i')
    z=np.clip((y-BOTTOM)*.125,0,719.99999)
    k=np.floor(z).astype('i')
    a=x-j;b=z-k
    r0=mapData[k*2,2*(j%144),0]
    r1=mapData[k*2,2*((j+1)%144),0]
    r2=mapData[k*2+2,2*(j%144),0]
    r3=mapData[k*2+2,2*((j+1)%144),0]
    lhs=(1-b)*r0+b*r2;rhs=(1-b)*r1+b*r3
    even=((k+j)%2)==0
    dl=np.where(even,b*r2,(1-b)*r0)
    dr=np.where(even,(1-b)*r1,b*r3)
    # Oblique basis aligned with the two vertical rays in the cell.
    q=TAU/144
    U=np.sin(q*(1-a))/np.sin(q)
    V=np.sin(q*a)/np.sin(q)
    d=U*dr-V*dl
    return np.where(d>0.,lhs*dr/np.maximum(1.e-9,d+V*lhs),
                           rhs*dl/np.maximum(1.e-9,-d+U*rhs))

def layout(i):
    row,arc=divmod(i,A)
    y=BOTTOM+(row+.5)*128
    radius=197 if y>1960 else 269 if y< -2780 else 251
    a=TAU*(arc+.5)/A
    normal=np.array([np.cos(a),0.,np.sin(a)])
    centre=normal*radius+[0.,y,0.]
    extent=abs(normal)*(124 if y>1960 else 88)+abs(normal[::-1])*(126 if y< -2900 else 108)+[0.,127.,0.]
    return centre,extent,normal

def bend(i,detail=0,time=1.62,**settings):
    row,arc=divmod(i,A)
    p,f=library[first(row,arc)+detail]
    x,y,kind,nx,ny,nz,dx,dy,dz,key,ao,v=p.T.copy()
    u=((i*1571+541)%107)/107.
    w=((i*71+311)%839)/839.
    jx=(np.mod(57.951*key+u*7.16,1)*2.-1.)
    jy=(np.mod(139.703*key+w*5.92,1)*2.-1.)
    move=(kind>.5)&(kind<12.5)
    sway=(kind>3.5)&(kind<5.5)
    hang=(kind==10)
    x[move]+=jx[move]*.051
    if row:y[move]+=jy[move]*.051
    dx[move]*=(1 if w>=.517 else -1)*(1.+jy[move]*.143)
    dy[move]*=1.+jx[move]*.147
    dz[move]*=1.+jy[move]*.133
    dy[sway]+=(v*.248*np.sin(v+time*1.26+jy*5.61))[sway]
    dx[hang]+=(v*v*.383*np.sin(time*.86+jx*4.9-.154*dy))[hang]
    if 'blend' in settings:
        q=settings['blend']
        dx*=1-q;dy*=1-q
        dz=(1-q)*dz-q*(23+13*(1-q))*(kind>.5)
    if row!=40 or arc:dx[kind==13]=dy[kind==13]=dz[kind==13]=0.
    u=(arc+x)/A
    y=BOTTOM+128*(row+y)
    r=fetch(u,y,0)
    c=np.cos(np.mod(u,1)*TAU);s=np.sin(np.mod(u,1)*TAU)
    x=c*(r-dz)-s*dx
    z=s*(r-dz)+c*dx
    y+=dy
    rad=np.hypot(x,z)
    turn=np.arctan2(z,x)/TAU
    adj=fetch(turn,y,1)-rad
    k=.5*(adj+np.sqrt(adj*adj+2.36))/rad
    k[kind==0]=0.
    pos=np.column_stack([x*(1+k),y,z*(1+k)])
    assert np.isfinite(pos).all()
    return pos,p,f,turn,rad*(1+k)

def transitions():
    # The three tiers can drop complete islands as well as remove small
    # polygons. Check that visible groups still touch during their retreat.
    travel=np.fromfile(OUT/'FaultTravel.bin','<f4').reshape(-1,2)
    retired=0
    for j,(p,t) in enumerate(library[1:]):
        fade=travel[:len(p)]
        travel=travel[len(p):]
        assert np.all(fade[:221]==0)
        mask=p[:,2]>.5
        assert np.all(fade[mask,1]>fade[mask,0])
        assert np.all(fade[t]==fade[t[:,:1]])
        keys=np.unique(p[mask,9])
        if j%3<2:
            next_verts=library[j+2][0]
            next_ids=np.unique(next_verts[next_verts[:,2]>.5,9])
        else:next_ids=[]
        gone=np.setdiff1d(keys,next_ids)
        limit=(132,255,345)[j%3]
        assert np.all(fade[np.isin(p[:,9],gone),1]<limit)
        retired+=len(gone)
    assert not len(travel)
    samples=0;floats=0;over=0.
    for blend in (.0,.11,.24,.31,.43,.58,.73,.89):
        for j in range(3):
            for i in range(A*B):
                xyz,p,f,u,r=bend(i,j,blend=blend)
                clear=backing(u,xyz[:,1])-r
                groups=np.r_[221,np.nonzero(np.diff(p[221:,9]))[0]+222]
                low=np.minimum.reduceat(clear,groups)
                high=np.maximum.reduceat(clear,groups)
                gaps=(low>.61)&(high>1.)
                floats+=int(gaps.sum())
                c,e,n=layout(i)
                over=max(over,float((abs(xyz-c)-e).max()))
                samples+=len(low)
    print('Attachment timing',retired,'retirements, sampled',samples,'unsupported',floats,'beyond bounds',over)
    assert floats==0 and over<=.005
    return dict(anchors=int(retired),samples=samples,floating=floats,overflow=over)

def assay():
    solid=np.empty((B,A,H+1,W+1,3))
    slop=np.zeros(3)
    cull=np.zeros(3)
    worst=[];probes=0;fail=[]
    for i in range(A*B):
        row,arc=divmod(i,A)
        centre,extent,normal=layout(i)
        for lod in range(3):
            xyz,p,f,u,r=bend(i,lod)
            probes+=len(p)
            limits=np.max(abs(xyz-centre),axis=0)
            slop=np.maximum(slop,limits)
            cull=np.maximum(cull,limits-extent)
            solid[row,arc]=xyz[:221].reshape(H+1,W+1,3)
            if lod:continue
            y=xyz[:,1]
            free=backing(u,y)-r
            starts=np.r_[221,np.nonzero(np.diff(p[221:,9]))[0]+222]
            value=np.minimum.reduceat(free,starts)
            visible=np.maximum.reduceat(free,starts)
            desc=np.column_stack((np.full(len(starts),i),p[starts,2],starts,value,visible))
            worst.extend(desc[visible>1].tolist())
            # A positive minimum means all sampled vertices are in open air.
            fail.extend(desc[(value>.61)&(visible>1)].tolist())
    closeX=np.linalg.norm(solid[:,:,:,-1]-np.roll(solid[:,:,:,0],-1,axis=1),axis=-1)
    closeY=np.linalg.norm(solid[:-1,:,-1]-solid[1:,:,0],axis=-1)
    seam=float(max(closeX.max(),closeY.max()))
    print('vertices',probes,'sector extent',slop.round(3),'out of bounds',cull.round(3),'seam',round(seam,6))
    worst.sort(key=lambda row:-row[3])
    print('Groups',len(worst),'unsupported',len(fail),'by type',np.bincount(np.array([x[1] for x in fail],int)))
    for v in worst[:5]:print('slot %d kind %d first %d clearance %.3f..%.3f'%tuple(v))
    return dict(points=probes,maxExtent=slop.tolist(),culling=cull.tolist(),seam=seam,
        above=len(worst),floating=fail)

def road():
    s,r,y,l,h=strip.T
    u=s/1024.
    cover=backing(u,y)
    centre=cover-r
    bank=centre-h
    print('Wall radius quartiles',np.round(np.percentile(cover,[0,5,25,50,75,95,100]),2),
          'from path',np.round(np.percentile(centre,[0,5,25,50,75,95,100]),2))
    gaps=[]
    for dy in (-4,0,3,7,11):
        near=fetch(u,y+dy,1)-r-h
        gaps.append(near)
    gap=np.min(gaps,axis=0)
    print('All platforms, backing',round(bank.min(),2),'minimum radial allowance',round(gap.min(),2))
    key={}
    for label,at,span in [('Hut',1664,65),('Acid',3136,31),('Field',5632,80),('Steam',9600,36),('Sea',s[-1]-10,10)]:
        k=abs(s-at)<=span
        key[label]=dict(bank=float(bank[k].min()),gap=float(gap[k].min()))
        print(label,'backing %.2f'%key[label]['bank'],'guard %.2f'%key[label]['gap'])
    return dict(stations=len(s),backing=float(bank.min()),guard=float(gap.min()),sites=key)

def budget():
    box,ext,normal=map(np.array,zip(*(layout(i) for i in range(A*B))))
    shell=len(library[0][1])
    facets=np.array([[len(library[first(*divmod(i,A))+lod][1]) for lod in range(3)]+[shell] for i in range(A*B)])
    draws=triangles=cameras=0
    # Include the 24 lower sectors. Their bounds are precisely those emitted
    # by the editor importer, expanded one metre on either side of each axis.
    bounds=[]
    with (OUT/'Lower.bin').open('rb') as stream:
        for j in range(24):
            n,t=struct.unpack('<ii',stream.read(8))
            v=np.fromfile(stream,'<f4',count=n*15).reshape(n,15)[:,:3]
            stream.seek(12*t,1)
            mi=v.min(axis=0);ma=v.max(axis=0)
            bounds.append(((mi+ma)/2,(ma-mi)/2+1,t))
    lo,le,lc=map(np.array,zip(*bounds))
    rootMax=rootDraws=0
    # Include long views along the bore and very wide screen frusta.
    rng=np.random.default_rng(2764)
    for station,r,y,_,_ in strip[::16]:
        a=TAU*station/1024
        eye=np.array([r*np.cos(a),y+2,r*np.sin(a)])
        v=eye-box
        along=np.maximum(0,abs(normal[:,0]*v[:,2]-normal[:,2]*v[:,0])-70)
        h=np.maximum(0,abs(v[:,1])-64)
        w=np.maximum(0,abs((normal*v).sum(1))-18)
        distance=np.sqrt(along*along+h*h+w*w)
        yaw=rng.uniform(-np.pi,np.pi)
        pitch=rng.uniform(-1.56,1.56)
        axis=np.array([np.cos(yaw),0,np.sin(yaw)])
        side=axis[::-1]*[-1,1,1]
        up=np.array([0.,1.,0.])
        f=axis*np.cos(pitch)+up*np.sin(pitch)
        n=up*np.cos(pitch)-axis*np.sin(pitch)
        vf=np.tan(rng.uniform(.31,.855));hf=vf*rng.uniform(1.,2.59)
        frustum=np.array([f,-f,f*vf+n,f*vf-n,f*hf+side,f*hf-side])
        active=((-v@frustum.T+ext@abs(frustum.T)+[-.04,520,0,0,0,0])>=0).all(1)
        slots=np.nonzero(active)[0]
        order=slots[np.argsort(distance[slots])]
        rel=lo-eye
        visible=((rel@frustum.T+le@abs(frustum.T)+[-.04,520,0,0,0,0])>=0).all(1)
        near=np.sum(np.maximum(0.,abs(rel)-le)**2,axis=1)<251**2
        visible[12:] &= near[12:]
        used=0;shown=0
        reserve=min(56000,BUDGET-len(order)*shell)
        for j in np.nonzero(visible)[0]:
            if j>=12 and used+lc[j]>reserve:continue
            used+=int(lc[j]);shown+=1
        rootMax=max(rootMax,used);rootDraws=max(rootDraws,shown)
        for i,k in enumerate(order):
            lod=int(distance[k]>=132)+int(distance[k]>=255)+int(distance[k]>=345)
            room=BUDGET-used-(len(order)-i-1)*shell
            while lod<3 and facets[k,lod]>room:lod+=1
            used+=facets[k,lod]
        triangles=max(triangles,int(used));draws=max(draws,len(order)+shown);cameras+=1
    print('Camera sample',cameras,'max draws',draws,'triangles',triangles)
    print('Of which lower',rootMax,'in',rootDraws,'draws at peak')
    return dict(views=cameras,triangles=triangles,draws=draws,roots=rootMax,rootDraws=rootDraws)
if __name__=='__main__':
    load()
    d=dict(road=road(),mesh=assay(),render=budget())
    if '--travel' in sys.argv:d['transition']=transitions()
    (OUT/'fault-check.json').write_text(json.dumps(d,indent=2),encoding='utf8')
    if '--strict' in sys.argv:
        assert d['road']['backing']>8 and d['road']['guard']>6
        assert max(d['mesh']['culling'])==0 and d['mesh']['seam']<.005
        assert d['render']['triangles']<=BUDGET
        assert not d['mesh']['floating']
