"""Bake a small signed-distance volume for the 14 solid landmark types.

Runs in the Python shipped with Blender. No editor or Blender session needed.
Every occupied y-band is cut from both LODs. Triangle / box SAT prevents a
long, thin shard from disappearing when neither endpoint lies in the band.
Only closed cavities are filled; open root arches and side alcoves survive.
"""
from Library import ASSET, PREFABS, PROOF, header, digest
import argparse, hashlib, io, json, struct
import numpy as np

CELLS={"Crooked":.109,"Spiral":.102,"Chute":.118,"Elder":.121,
       "Vault":.119,"Crystal":.089,"Slate":.089,"Spore":.066,
       "Lichen":.085,"Marker":.036,"Resting":.069,"Tide":.143,
       "Wave":.159,"Fossil":.154}
BANDS=np.array([-4,-3,-2.2,-1.6,-1.15,-.8,-.55,-.34,-.17,
                0,.14,.28,.42,.56,.7,.86,1.02,1.2,1.4,1.6,1.8,
                2.02,2.28,2.58,2.9,3.25,3.65,4.1,4.55,5.05,5.65,6.35,
                7.1,7.9,8.75,9.65,10.6,11.6,12.6,13.7,14.8,16,17.2,18.4,
                19.65,20.95,22.3,23.7,25,26.5,28,30],np.float32)
def band_index(p,y):
    return np.searchsorted(y,p,side='right').clip(1,len(y)-1)-1

def batches(triangles,o,dx,y):
    """Bound temporary memory for long ragged sheets."""
    pos=triangles.min(1)
    end=triangles.max(1)
    lo=np.floor((pos[:,::2]-o)/dx).astype(np.int32)
    hi=np.floor((end[:,::2]-o)/dx).astype(np.int32)
    bottom=band_index(pos[:,1],y)
    top=band_index(end[:,1],y)
    xz=hi-lo+1
    total=xz[:,0]*xz[:,1]*(top-bottom+1)
    big=total>128
    if big.any():
        t=triangles[big]
        length=np.sum((t-np.roll(t,1,1))**2,2)
        a=length.argmax(axis=1)
        i=np.arange(len(t))
        u=t[i,a];v=t[i,a-1];w=t[i,a-2]
        middle=(u+v)*.5
        yield from batches(np.stack((np.concatenate((u,v)),np.tile(middle,(2,1)),np.tile(w,(2,1))),1),o,dx,y)
    part=np.flatnonzero(~big)
    for j in range(0,len(part),14000):
        ids=part[j:j+14000]
        k=total[ids]
        tx=np.repeat(ids,k)
        offsets=np.arange(len(tx))-np.repeat(k.cumsum()-k,k)
        x=offsets%xz[tx,0]+lo[tx,0]
        row=offsets//xz[tx,0]
        z=row%xz[tx,1]+lo[tx,1]
        h=row//xz[tx,1]+bottom[tx]
        yield triangles[tx],h,z,x

def voxels(t,o,dx,y,shape):
    cells=np.zeros(shape,bool)
    for tri,h,z,x in batches(t,o,dx,y):
        half=(y[h+1]-y[h])*.5
        box=np.empty((len(h),3),np.float32)
        box[:,0]=o[0]+(x+.5)*dx
        box[:,2]=o[1]+(z+.5)*dx
        box[:,1]=y[h]+half
        a,b,c=(tri-box[:,None,:]).transpose(1,0,2)
        half_step=dx*.5
        # The three box normals are covered by the AABB, leaving the
        # triangle plane and the 9 edge x box-axis separating planes.
        ac=c-a;ab=b-a
        plane=np.cross(ab,ac)
        halfbox=np.empty_like(plane)
        halfbox[:,0]=halfbox[:,2]=half_step;halfbox[:,1]=half
        def dot(a,b):return np.einsum('ij,ij->i',a,b)
        keep=np.abs(dot(plane,a))<=dot(np.abs(plane),halfbox)+.000001
        for v,w,q in ((a,b,c),(b,c,a),(c,a,b)):
            e=w-v
            for r,s in ((0,1),(1,2),(2,0)):
                u=v[:,r]*e[:,s]-v[:,s]*e[:,r]
                v2=q[:,r]*e[:,s]-q[:,s]*e[:,r]
                rad=halfbox[:,r]*np.abs(e[:,s])+halfbox[:,s]*np.abs(e[:,r])+.000001
                keep &= (np.minimum(u,v2)<=rad)&(np.maximum(u,v2)>=-rad)
        cells[h[keep],z[keep],x[keep]]=True
    return cells

def outside(cells):
    # Paths under vaults remain connected to the border. Closed hollow
    # shafts have no playable interior; suppress false clearings inside.
    free=np.zeros_like(cells)
    free[:,:,0]=free[:,:,-1]=True
    free[:,0,:]=free[:,-1,:]=True
    while True:
        area=free.sum()
        free[:,:,1:]|=free[:,:,:-1]
        free[:,:,:-1]|=free[:,:,1:]
        free &= ~cells
        free[:,1:,:]|=free[:,:-1,:]
        free[:,:-1,:]|=free[:,1:,:]
        free &= ~cells
        if free.sum()==area:return free

def distance(marked,dx):
    # Exact squared distance on parallel horizontal rows, then min-plus
    # over the other horizontal axis. Values beyond 1.5 m saturate.
    i=np.arange(marked.shape[2],dtype=np.int16)
    l=np.maximum.accumulate(np.where(marked,i,-1000),axis=2)
    r=np.minimum.accumulate(np.where(marked,i,1000)[:,:,::-1],axis=2)[:,:,::-1]
    d=np.minimum(i-l,r-i).clip(0,140)**2
    out=d.copy()
    for k in range(1,min(d.shape[1],int(1.6/dx)+2)):
        np.minimum(out[:,k:,:],d[:,:-k,:]+k*k,out[:,k:,:])
        np.minimum(out[:,:-k,:],d[:,k:,:]+k*k,out[:,:-k,:])
    return (np.sqrt(out.astype(np.float32))-.5)*dx

def field(name,step):
    levels=[];signatures=[]
    for suffix in ('','Far'):
        path=ASSET/'Mesh'/(name+suffix+'.meshbin')
        v,f=header(path)
        levels.append(v['position'][f])
        signatures.append(digest(path))
    t=np.concatenate(levels,axis=0)
    lo=t.min((0,1));hi=t.max((0,1))
    y=np.r_[lo[1]-.0001,BANDS[(BANDS>lo[1]+.03)&(BANDS<hi[1]-.03)],hi[1]+.0001].astype(np.float32)
    # Extra margin at the perimeter supports the bilinear query. A clamped
    # outside lookup is allowed to keep growing beyond the last row.
    dx=np.float32(step);o=lo[::2]-dx*2.15
    nx,nz=np.ceil((hi[::2]-o)/dx+2.15).astype(np.int32)
    shell=voxels(t,o,dx,y,(len(y)-1,nz,nx))
    free=outside(shell)
    assert not np.any(shell[:,0,:]) and not np.any(shell[:,:,-1])
    field=np.where(free,distance(~free,dx),-distance(free,dx))
    data=(128+np.rint(80*field)).clip(0,255).astype(np.uint8)
    # Re-read the signed field at every original vertex, before the actor
    # radius or lens margin can mask a missing layer or a transposed axis.
    v=t.reshape(-1,3)
    grid=(v[:,::2]-o)/dx-.5
    ix,iz=grid.astype(np.int32).T
    fx,fz=grid[:,0]-ix,grid[:,1]-iz
    level=band_index(v[:,1],y)
    nw=(1-fx)*data[level,iz,ix]+fx*data[level,iz,ix+1]
    sw=(1-fx)*data[level,iz+1,ix]+fx*data[level,iz+1,ix+1]
    outer=float((((1-fz)*nw+fz*sw).max()-128)/80.)
    if outer>.055:
        raise RuntimeError(f"{name} surface missed by {outer:.4f} m")
    tag=name.encode('ascii')
    result=struct.pack('<B',len(tag))+tag+struct.pack('<HHHfff',nx,nz,len(y)-1,dx,*(o+dx*.5))
    result+=y.astype('<f4').tobytes()+data.tobytes()
    fact={'cells':list(data.shape),'bytes':len(result),'step':step,'occupied':int((~free).sum()),'triangles':len(t),'outer':round(outer,6),'sources':signatures}
    return result,fact

def main(check):
    out=io.BytesIO();out.write(b'GSF1'+struct.pack('<i',len(CELLS)))
    report={}
    for name,step in CELLS.items():
        raw,item=field(name,step);out.write(raw);report[name]=item
        print(name,item['cells'],item['bytes'],flush=True)
    data=out.getvalue()
    dst=PREFABS/'RootCuts.bytes'
    print('Bytes',len(data),'SHA256',hashlib.sha256(data).hexdigest())
    if check:
        if dst.read_bytes()!=data:raise RuntimeError('Changed LOD or stale RootCuts.bytes')
        return
    if not dst.exists() or dst.read_bytes()!=data:dst.write_bytes(data)
    (PROOF/'RootCuts.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf-8')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    main(ap.parse_args().check)

