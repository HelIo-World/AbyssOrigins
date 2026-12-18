"""Bake the two rest-space face fields from the current high detail meshes.
Usage: python Art/Caravan/Expedition/ShadowFields.py [Caliper staging folder]
Each half contains two horizontal sun angles, hair distance and brim distance.
Y increases downwards in millimetres. This is linear data, not colour.
"""
from pathlib import Path
import sys
import struct
import numpy as np

project=Path(__file__).resolve().parents[3]
art=project/'Assets/Moss'
stage=Path(sys.argv[1]) if len(sys.argv)>1 else None

def mread(tag,root):
    with open(str(root)+'/TravelerC'+tag+'.meshbin','rb') as stream:
        _,n,m,s=struct.unpack('<4sIII',stream.read(16))
        vertex=np.dtype([('p','<f4',3),('n','<f4',3),('rgba','u1',4),('uv','<f2',4),('data','<f2',2)])
        v=np.fromfile(stream,vertex,n)
        f=np.fromfile(stream,'<i4',3*m).reshape(-1,3)
    return v, f

def distance(vertices,triangles,indices,kind,X,Y,layer):
    # Sample all edges of these actual projected triangles. Reject the hair
    # behind the ear and the back of the helmet. Keep the front envelope.
    t=triangles[np.all(indices[triangles]==kind,axis=1)]
    t=t[np.max(vertices[t,2],axis=1)>37]
    a=vertices[t.ravel()]
    b=vertices[t[:,[1,2,0]].ravel()]
    delta=b-a
    silhouette=np.full(256,-200.,float)
    for u in np.linspace(0.,1.,29):
        x,y,z=(a+delta*u).T
        column=np.floor(x+128).astype(int)
        ok=(z>85.-.0034*x*x)&(y<49)&(column>=0)&(column<256)
        np.maximum.at(silhouette,column[ok],y[ok])
    valid=np.nonzero(silhouette>-180)[0]
    assert len(valid)>112, (kind,len(valid))
    edge=np.interp(np.arange(256),valid,silhouette[valid])
    if layer=='brim':
        edge=np.convolve(np.pad(edge,(2,2),mode='edge'),[.11,.21,.36,.21,.11],'valid')
    # Euclidean distance to tapered tips. A clamp keeps 8-bit quantization
    # well below a quarter millimetre within the useful range.
    d=np.full_like(X,24.**2)
    pad=np.pad(edge,(24,24),mode='edge')
    for k in range(-23,24):
        d=np.minimum(d,(Y-pad[24+k:280+k])**2+k*k)
    print(layer,np.round(edge[48:210:16],1))
    return np.sign(edge-Y)*np.sqrt(d)/48.+.5

def fields(name):
    root=(stage/('Compiled'+name)) if stage else art/'Caravan/Mesh'
    v,f=mread(name,root)
    boy=name=='Reg'
    indices=np.rint(v['uv'][:,2]).astype(int)
    xyz=v['p'].astype(float)*[1000.,-1000.,-1000.]
    xyz[:,1]+=846. if boy else 862.
    X,Y=np.meshgrid(np.arange(256)-127.5,(np.arange(512)-255.5)*.5)
    fringe=distance(xyz,f,indices,46 if boy else 45,X,Y,'hair')
    brim=distance(xyz,f,indices,48 if boy else 5,X,Y,'brim')
    bend=[-128,-62,-41,-18,0,11,21,31,41,49,58,67,76,90,128]
    # Two stylised cheek profiles. The short excursion near the bridge
    # keeps the nose on the lit plane until the sun crosses the temple.
    a=([-28,-46,-54,-49,-44,-51,-58,-60,-58,-52,-46,-36,-25,-16,-16] if boy else
       [-27,-49,-57,-54,-49,-54,-63,-66,-62,-54,-47,-39,-30,-22,-22])
    b=([12,5,5,12,16,9,0,-6,3,12,14,11,6,4,4] if boy else
       [10,5,2,10,14,7,-1,-6,3,10,13,9,6,4,4])
    def level(profile):
        curve=sum(np.interp(Y+j,bend,profile)*w for j,w in [(-3,.2),(0,.6),(3,.2)])
        return .5+(X-curve)/224.
    return np.stack((level(a),level(b),fringe,brim),axis=-1)

if __name__=='__main__':
    data=np.hstack([fields(n) for n in ('Riko','Reg')])
    assert data.shape==(512,512,4) and np.isfinite(data).all()
    file=art/'Models/Companions.tint'
    payload=np.rint(np.clip(data,0.,1.)*255).astype('u1').tobytes()
    if not file.exists() or file.read_bytes()!=payload:
        file.write_bytes(payload)
    print(file,len(payload))
