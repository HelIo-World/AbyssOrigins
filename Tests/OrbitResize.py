"""Reproject exported Ramble animation through the actual OrbitRig.

The only simulated defect is the "stale" projection: resize the screen
without updating the original lens. All other pitch and FOV values are
from the production camera. These are numeric comparisons of 3-D vertices.
"""
import csv
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'Proof'
OUT=PROOF/'OrbitResize'
sys.path.insert(0,str(ROOT/'Art'))
import ArmCheck as arm


def pose_points(model,poses,features,samples):
    points,_,_,sha=arm.read_mesh(model)
    raw=(arm.MODELS/(model+'Binding.bytes')).read_bytes()
    arm.check(raw[12:44]==sha and len(raw)==44+len(points)*16,'Check '+model)
    skin=np.frombuffer(raw,'u1',offset=44).reshape(-1,16)
    packed,back=np.unique(skin[:,:8].copy().view('V8').ravel(),return_inverse=True)
    packed=packed.view('u1').reshape(-1,8)
    ids,w=packed[:,:4],packed[:,4:].astype('f')/255
    target=skin[:,8:].copy().view('<f2').astype('f')
    rest=np.column_stack((points,np.ones(len(points),'f')))
    morph=target[:,3]>.5
    mode=(target[morph,3]>=1.5).astype('i')
    delta=target[morph,:3]
    original=points[morph]
    for i in samples:
        rest[morph,:3]=original+delta*features[i,mode,None]
        blend=np.einsum('nkij,nk->nij',poses[i,ids],w)
        yield np.einsum('nij,nj->ni',blend[back.ravel()],rest)

def projections(xyz,rows,shots,idx):
    # Every lens in the group has the same eye and yaw. Transform into
    # level camera coordinates once, then apply each actual pitch.
    yaw=np.deg2rad(shots[:,5])
    rad=yaw-np.deg2rad(rows[idx,6])
    h,s=np.cos(rad),np.sin(rad)
    world=rows[idx,3:6]-shots[:,2:5]
    u=np.cos(yaw)*world[:,0]-np.sin(yaw)*world[:,2]
    v=np.sin(yaw)*world[:,0]+np.cos(yaw)*world[:,2]
    horizontal=(np.column_stack((h,-s)).astype('f')@xyz[:,::2].T)
    horizontal+=u[:,None]
    front=(np.column_stack((s,h)).astype('f')@xyz[:,::2].T)
    front+=v[:,None]
    vertical=xyz[:,1]+world[:,1,None].astype('f')
    for i in (6,8,10):
        angle=np.deg2rad(shots[:,i,None]).astype('f')
        c,d=np.cos(angle),np.sin(angle)
        depth=front*c-vertical*d
        near=depth.min(1)
        factor=.5/(depth*np.tan(np.deg2rad(shots[:,i+1,None]*.5)).astype('f'))
        y=(front*d+vertical*c)*factor
        yield np.column_stack((near,np.abs(horizontal*factor).max(1),y.min(1),y.max(1)))


def measure(label,model):
    source=PROOF/label
    poses,features,_=arm.read_clip(source/'ramble-poses.bin')
    rows=np.loadtxt(source/'ramble.csv',delimiter=',',skiprows=1)
    frames=np.flatnonzero(rows[:,1]!=2)
    lens=np.loadtxt(OUT/(label+'-lens.csv'),delimiter=',',skiprows=1)
    shots=lens.reshape(len(frames),-1,12)
    arm.check(len(rows)==len(poses) and np.all(shots[:,:,0]==frames[:,None]),'Bad frame numbers')
    result=np.empty((3,len(frames),shots.shape[1],4))
    studio=np.empty((len(frames),4))
    for i,xyz in enumerate(pose_points(model,poses,features,frames)):
        for j,current in enumerate(projections(xyz,rows,shots[i],frames[i])):
            result[j,i]=current
        horizontal=xyz[:,0]**2+xyz[:,2]**2
        vertical=xyz[:,1]-.606
        studio[i]=(np.abs(xyz[:,0]).max(),np.sqrt(horizontal.max()),
                   np.abs(vertical).max(),np.sqrt((horizontal+vertical**2).max()))
    arm.check(np.isfinite(result).all() and np.isfinite(studio).all(),'Bad vertex')
    for key,index,aspect in [('landscape',0,16/9),('stale',0,9/16),('portrait',1,9/16),('tall',2,9/21)]:
        p=result[index]
        low=.5+p[:,:,2]
        high=.5+p[:,:,3]
        half=p[:,:,1]/aspect
        margin=.5-half
        bad=(margin<=0)|(low<=0)|(high>=1)|(p[:,:,0]<=.04)
        ii,jj=np.unravel_index(margin.argmin(),margin.shape)
        yield [label,model,key,bad.size,int(bad.sum()),round(float(margin.min()),6),round(float(low.min()),6),
               round(float(high.max()),6),round(float(p[:,:,0].min()),6),int(frames[ii]),int(jj)]
    # Study's six level full-body presets have the same pivot and
    # half-height. The radial bound covers every horizontal rotation.
    for key,aspect in [('front9x16',9/16),('front9x21',9/21),('orbit9x16',9/16),('orbit9x21',9/21)]:
        width=studio[:,0 if key.startswith('front') else 1]
        half=.6735 if key.startswith('front') else max(.6735,.49/aspect)
        margin=.5-.5*width/(half*aspect)
        low=.5-.5*studio[:,2]/half
        bad=(margin<=0)|(low<=0)
        yield [label,model,key,len(width),int(bad.sum()),round(float(margin.min()),6),round(float(low.min()),6),
               round(float(1-low.min()),6),'',int(frames[margin.argmin()]),'']
    print(f'{label} {model}, {len(frames)} poses, max front/radial/Y/sphere (m) {studio.max(0).round(5)}',flush=True)


def main():
    tags=['RamblePressure4','RambleGreeting2','Ramble07','RambleCliff4']
    failures=[]
    with (OUT/'silhouette.csv').open('w',newline='') as f:
        csvout=csv.writer(f)
        csvout.writerow(('capture','lod','case','frames','clipped','min_x_margin','min_y','max_y',
                         'near_m','worst_x_frame','worst_x_preset'))
        for model in arm.MESHES:
            for tag in tags:
                for row in measure(tag,model):
                    csvout.writerow(row)
                    if row[2] not in ('stale','front9x16','front9x21') and row[4]:
                        failures.append(row)
                f.flush()
    arm.check(not failures,str(failures))


if __name__=='__main__':
    main()
