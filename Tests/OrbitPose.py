"""Project every skinned vertex through recorded OrbitRig camera poses."""
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Art'))
import ArmCheck as arm


def axes(yaw,pitch):
    a,b=np.deg2rad(yaw),np.deg2rad(pitch)
    h,v=np.sin(a),np.sin(b)
    x,y=np.cos(a),np.cos(b)
    zeros=np.zeros_like(x)
    return np.array([[x,zeros,-h],[h*v,y,x*v],[h*y,-v,x*y]],'f').transpose(2,0,1)


def project(name,rows,poses,features,shots,frames):
    points,_,_,sha=arm.read_mesh(name)
    raw=(arm.MODELS/(name+'Binding.bytes')).read_bytes()
    arm.check(raw[12:44]==sha and len(raw)==44+len(points)*16,'Mismatched '+name)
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
    result=np.empty((len(frames),shots.shape[1],5))
    for j,i in enumerate(frames):
        # The palette, morphs and skin weights match Pose.hlsl.
        rest[morph,:3]=original+delta*features[i,mode,None]
        blend=np.einsum('nkij,nk->nij',poses[i,ids],w)
        posed=np.einsum('nij,nj->ni',blend[back.ravel()],rest)
        pos=shots[j,:,2:5]
        yaw,pitch,fov,aspect=shots[j,:,5:9].T
        ground=rows[i,3:6]
        offset=np.einsum('nij,nj->ni',axes(yaw,pitch),ground-pos)
        basis=axes(yaw-rows[i,6],pitch).reshape(-1,3)
        space=(basis@posed.T).reshape(len(pos),3,-1)
        space+=offset[:,:,None]
        x,y,z=space.transpose(1,0,2)
        result[j,:,0]=z.min(1)
        z*=2*np.tan(np.deg2rad(.5*fov))[:,None]
        y/=z
        x/=z
        result[j,:,1]=.5+x.min(1)/aspect
        result[j,:,2]=.5+x.max(1)/aspect
        result[j,:,3]=.5+y.min(1)
        result[j,:,4]=.5+y.max(1)
    arm.check(np.isfinite(result).all(),'Non-finite viewport projection')
    metrics=[]
    for preset,r in enumerate(result.transpose(1,0,2)):
        d,x0,x1,y0,y1=r.T
        bad=(d<=.04)|(x0<=0)|(x1>=1)|(y0<=0)|(y1>=1)
        item=dict(mesh=name,vertices=len(points),preset=preset,frames=len(frames),
                  cropped=int(bad.sum()),first_bad=int(frames[bad][0]) if bad.any() else None,
                  near_m=round(float(d.min()),4),x=[round(float(x0.min()),5),round(float(x1.max()),5)],
                  y=[round(float(y0.min()),5),round(float(y1.max()),5)],
                  lowest_frame=int(frames[y0.argmin()]),highest_frame=int(frames[y1.argmax()]))
        metrics.append(item)
        print(item,flush=True)
    return metrics


def main(tag):
    arm.check(tag.startswith('Ramble') and Path(tag).name==tag,'Expected a Ramble proof folder')
    src=ROOT/'Proof'/tag
    dest=ROOT/'Proof'/'OrbitSurvey'
    poses,features,rate=arm.read_clip(src/'ramble-poses.bin')
    rows=np.loadtxt(src/'ramble.csv',delimiter=',',skiprows=1)
    lenses=np.loadtxt(dest/(tag+'-lens.csv'),delimiter=',',skiprows=1)
    frames=np.flatnonzero(rows[:,1]!=2)
    n=int(lenses[:,1].max())+1
    shots=lenses.reshape(n,len(frames),-1).transpose(1,0,2)
    arm.check(len(poses)==len(rows) and np.all(shots[:,:,0]==frames[:,None])
              and np.all(shots[:,:,1]==np.arange(n)),'Lens sample mismatch')
    metrics=[]
    for model in arm.MESHES:
        metrics.extend(project(model,rows,poses,features,shots,frames))
    report=dict(source=tag,hz=rate,poses=len(frames),views=len(lenses),
                nearest_face_m=round(float(lenses[:,9].min()),4),results=metrics)
    (dest/(tag+'-framing.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
    arm.check(all(r['cropped']==0 for r in metrics),'Clipped skinned silhouette')


if __name__=='__main__':
    main(sys.argv[1])
