"""Offline straight-gait transfer onto the existing 41-joint traveler.

Use RambleRead.py first. This script emits matrix streams under Proof/, never
Unity assets. Base = measured current gait, Direct = segment-direction FK,
Fit = source motion plus the traveler's limits and contact/secondary tracks.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import struct

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'Proof'
BIND=ROOT/'Art/Bind.json'
BONES=json.loads(BIND.read_text(encoding='utf8'))['bones']
P=np.array([b['parent'] for b in BONES])
B=np.array([b['at'] for b in BONES])
SIDES=((-1,9,37,'Right'),(1,23,39,'Left'))
D=np.pi/180
CSV='frame,course,t,x,y,z,yaw,speed,left,right,liftL,liftR,ankleLx,ankleLy,ankleLz,ankleRx,ankleRy,ankleRz,ik,slip'
assert B.shape==(41,3) and all(P<np.arange(41))
assert BONES[9]['label']=='Hip.L' and BONES[23]['label']=='Hip.R'


def proof(tag):
    if not re.fullmatch(r'Ramble[A-Za-z0-9]+',tag):raise ValueError('Bad proof folder')
    path=(PROOF/tag).resolve()
    if path.parent!=PROOF:raise ValueError('Expected a local proof folder')
    return path


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,data):path.write_text(json.dumps(data,indent=2,allow_nan=False,ensure_ascii=False),encoding='utf8')
def length(q):return np.linalg.norm(q,axis=-1)
def unit(q):return q/np.maximum(length(q)[...,None],1e-12)
def dot(a,b):return np.sum(a*b,axis=-1)
def mul(a,b):return np.einsum('...ij,...j->...i',a,b)
def inv(a):return a.swapaxes(-2,-1)
def log(a):return Rotation.from_matrix(a.reshape(-1,3,3)).as_rotvec().reshape(*a.shape[:-2],3)
def exp(v):return Rotation.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(*v.shape[:-1],3,3)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)


def aim(a,b):
    x,y=unit(a),unit(b)
    v=np.cross(x,y)
    angle=np.arctan2(length(v),np.clip(dot(x,y),-1,1))
    if np.max(angle)>np.pi-.0001:raise ValueError('Inverted limb direction')
    return exp(unit(v)*angle[...,None])


def frame(x,y):
    x=unit(x)
    z=unit(np.cross(x,y))
    return np.stack((x,np.cross(z,x),z),axis=-1)


def blend(a,b,w,limit=180):
    delta=log(inv(a)@b)
    return a@exp(delta*np.minimum(w,limit*D/np.maximum(1e-12,length(delta)))[...,None])


def sway(signal,amount,floor):
    v=signal-signal.mean(axis=0)
    return v*amount/np.maximum(np.max(abs(v),axis=0),floor)


def locate(labels,overrides):
    def clean(x):
        x=x.rsplit(':',1)[-1].casefold()
        return re.sub('^(mixamorig[0-9]*|bip00[0-9]|def)','',re.sub('[^a-z0-9]','',x))
    names=[clean(n) for n in labels]
    out={}
    def find(index,aliases,s='',optional=False):
        key=BONES[index]['label']
        if key in overrides:
            out[index]=labels.index(overrides[key])
            return
        for word in aliases:
            variants=[word]
            if s:
                c=s[0].lower()
                variants=[s.lower()+word,word+s.lower(),word+c,c+word]
            matches=[j for j,name in enumerate(names) if name in variants]
            if len(matches)==1:
                out[index]=matches[0]
                return
        if not optional:raise ValueError('Map '+key+' explicitly with --map')
    find(0,['hips','pelvis','hip','rootpelvis'])
    find(1,['spine','spine01','spine1','lowerback','abdomen'])
    find(2,['chest','upperchest','spine03','spine3','spine02','spine2','spine1','thorax','spine'],optional=True)
    find(3,['neck','neck01','neck1'])
    find(4,['head'])
    for s,k,_,word in SIDES:
        find(k,['upleg','thigh','upperleg','hip','femur'],word)
        find(k+1,['leg','shin','calf','lowerleg','knee'],word)
        find(k+2,['foot','ankle'],word)
        find(k+3,['shoulder','clavicle','collar'],word,True)
        find(k+4,['arm','upperarm','uparm','shoulder'],word)
        find(k+5,['forearm','lowerarm','loarm','elbow'],word)
        find(k+6,['hand','wrist'],word)
        toes=word+'Toe'
        if toes in overrides:out[toes]=labels.index(overrides[toes])
        else:
            variants=[a for n in ('toe','toebase','toes','ball','foottoe','toe1')
                      for a in (word.lower()+n,n+word[0].lower(),word[0].lower()+n)]
            candidates=[i for i,name in enumerate(names) if name in variants]
            if candidates:out[toes]=candidates[0]
    for _,k,_,_ in SIDES:
        if out.get(k+3)==out[k+4]:out.pop(k+3)
    return out


def read(tag,overrides,first,last):
    folder=proof(tag)
    take=json.loads((folder/'take.json').read_text(encoding='utf8'))
    if sha(folder/'take.npz')!=take['sample_sha256']:raise ValueError('Changed take data')
    src=(ROOT/take['source']).resolve()
    src.relative_to(ROOT)
    if sha(src)!=take['file_sha256']:raise ValueError('Changed source file')
    arr=np.load(folder/'take.npz',allow_pickle=False)
    labels=arr['label'].tolist()
    ids=locate(labels,overrides)
    names={BONES[j]['label'] if type(j)==int else j:labels[v] for j,v in ids.items()}
    a=arr['poses'].astype(float)
    last=last if last is not None else len(a)-1
    if not (0<=first<last-5 and last<len(a)):raise ValueError('Check cycle frame range')
    a=a[first:last+1]
    times=arr['times'][first:last+1]
    dt=float(times[-1]-times[0])
    # Global Blender Z is up. Determine the source facing from the shoulder
    # line and toe direction independently, accounting for handedness.
    y=np.array([0.,0.,1.])
    x=np.mean(a[:,ids[27]]-a[:,ids[13]],axis=0)
    x=unit(x-y*dot(x,y))
    z=np.cross(y,x)
    toes=[]
    for _,k,_,word in SIDES:
        t=word+'Toe'
        if t in ids:toe=a[:,ids[t]]
        else:toe=arr['ends'][first:last+1,ids[k+2]]
        toes.append(toe-a[:,ids[k+2]])
    if dot(np.mean(toes,axis=(0,1)),z)>0:z=-z
    basis=np.stack((x,y,z))
    if np.max(abs(basis@basis.T-np.eye(3)))>1.e-4:raise ValueError('Bad source facing')
    path=a[:,ids[0]]@basis.T
    travel=(path[-1]-path[0])*[1,0,1]
    u=(times-times[0])/dt
    v=a@basis.T-path[:1]-u[:,None,None]*travel
    # Close the selected cycle on all three axes, retaining raw seam errors.
    seam=length(v[-1]-v[0])
    v-=u[:,None,None]*(v[-1]-v[0])
    v-=v[:,ids[0]].mean(axis=0)
    body={j:v[:,b] for j,b in ids.items()}
    rest={j:arr['rest'][b]@basis.T for j,b in ids.items()}
    for pose in [body,rest]:
        if 2 not in pose:pose[2]=(pose[1]+pose[3])*.5
    for l,(_,k,_,word) in enumerate(SIDES):
        if word+'Toe' not in body:
            rest[word+'Toe']=arr['tips'][ids[k+2]]@basis.T
            tip=toes[l]@basis.T
            body[word+'Toe']=body[k+2]+tip-u[:,None]*(tip[-1]-tip[0])
    def size(chain,b):
        return sum(float(length(b[i]-b[j]).mean()) for i,j in zip(chain,chain[1:]))
    scales={}
    for key,chain in [('leg',(9,10,11)),('arm',(13,14,15)),('torso',(0,3)),('head_joint',(0,4))]:
        scales[key]=size(chain,B)/size(chain,body)
    scale=scales['leg']
    if seam[list(ids.values())].max()*scale>.09:raise ValueError('Select one closed gait cycle (--first/--last)')
    h=body[25][:-1,2]-body[11][:-1,2]
    if np.ptp(h)*scale<.125:raise ValueError('No full alternating stride')
    harmonic=np.sum((h-h.mean())*np.exp(-2j*np.pi*u[:-1]))
    if abs(harmonic)*scale/len(h)<.012:raise ValueError('Select one stride')
    offset=float(-np.angle(harmonic)/(2*np.pi))
    def sample(phase):
        w=np.mod(phase+offset,1.)
        return {i:CubicSpline(u,np.vstack((p[:-1],p[0])),bc_type='periodic')(w) for i,p in body.items()}
    details=dict(source=take['source'],source_sha256=take['file_sha256'],extract_sha256=take['sample_sha256'],
                 action=take['take'],bones_source=len(labels),bones_target=len(B),mapping=names,
                 fps=take['fps'],cycle_frames_inclusive=[first,last],seconds=dt,
                 axis_world_to_traveler=basis.tolist(),meters_per_source_unit=scales,
                 leg_scaled_cycle_root_m=(travel*scale).tolist(),
                 leg_scaled_speed_m_s=float(-travel[2]*scale/dt),
                 seam_max_m=float(seam[list(ids.values())].max()*scale),
                 source_phase_offset=offset,root_mode='in-place' if length(travel)*scale<.04 else 'travel')
    return sample,rest,details


def reference(run):
    folder=proof('Ramble07')
    path=folder/'ramble-poses.bin'
    data=np.fromfile(path,dtype='<f4',offset=12).reshape(-1,496)
    csv=np.loadtxt(folder/'ramble.csv',delimiter=',',skiprows=1)
    speed=1.55 if run else .82
    starts=np.flatnonzero((csv[:,1]==2)&(csv[:,8]>0)&(np.roll(csv[:,8],1)==0)&
                          (abs(csv[:,7]-speed)<.0001)&(abs(csv[:,6])<.01))
    triples=zip(starts,starts[1:],starts[2:])
    a,b,c=next((a,b,c) for a,b,c in triples if b-a==c-b and np.max(abs(csv[a:c,7]-speed))<.0001)
    if (b-a!=c-b or np.max(abs(csv[a:c,7]-speed))>.0001 or np.min(csv[a:c,1])!=2):
        raise ValueError('Expected two stable 60 Hz level strides')
    r=csv[a:c].copy()
    r[:,0]=np.arange(len(r))
    r[:,2]=r[:,0]/60
    r[:,3:6]-=r[:1,3:6].copy()
    stride=int(b-a)
    phase=np.arange(len(r))/stride
    h=r[:,17]-r[:,14]
    shift=float(-np.angle(np.dot(h-h.mean(),np.exp(-2j*np.pi*phase)))/(2*np.pi))
    return data[a:c].copy(),r,phase-shift,stride,dict(reference=path.relative_to(ROOT).as_posix(),
            reference_sha256=sha(path),frames_inclusive=[int(a),int(c-1)],stride_frames=stride,
            stride_m=float(speed*stride/60),speed_m_s=speed,phase_offset=shift)

def orient(h):
    # Pelvis and shoulder lines measure roll and yaw without copying rest-axis
    # conventions. Use the vertical spine, neck and head centers for pitch.
    pelvis=h[23]-h[9]
    shoulders=h[27]-h[13]
    z=frame(pelvis,np.array([0.,1.,0.]))
    h1=frame((unit(pelvis)+unit(shoulders)),h[2]-h[0])
    h2=frame(shoulders,h[3]-h[1])
    h3=frame(shoulders,h[4]-h[3])
    return [z,h1,h2,h3,h3]


def world(data):
    m=data[:,:492].astype(float).reshape(-1,41,3,4)
    r=m[:,:,:,:3]
    q=mul(r,B)+m[:,:,:,3]
    return r,q


def retarget(base,rows,h,rest,scale,run,fit):
    count=len(rows)
    rb,qb=world(base)
    local=inv(rb[:,P])@rb
    shift=mul(inv(rb[:,P]),qb-qb[:,P])
    r=np.zeros_like(rb)
    p=np.zeros_like(qb)
    up=np.array([0.,1.,0.])
    def fk(j,rotation=None):
        ancestor=P[j]
        p[:,j]=p[:,ancestor]+mul(r[:,ancestor],shift[:,j])
        r[:,j]=r[:,ancestor]@(local[:,j] if rotation is None else rotation)
    def limb(j):
        x=h[j+1]-h[j]
        r[:,j]=aim(B[j+1]-B[j],x)
        p[:,j+1]=p[:,j]+length(B[j+1]-B[j])*unit(x)
    def ankle(j,word):
        def pitch(pose):
            v=pose[word+'Toe']-pose[j]
            return np.arctan2(v[...,1],-v[...,2])
        return pitch(h)-pitch(rest)
    def rotate_x(q):return exp(q[:,None]*[1,0,0])
    def close_to(a,b,part):
        return a+part*(b-a)
    # Fore/aft and vertical pelvic oscillation are retained, with the actor
    # step path separated from the residuals. In-place sources supply no speed.
    attitudes=orient(h)
    out=[a@inv(b) for a,b in zip(attitudes,orient(rest))]
    raw=h[0]*scale
    pelvis=qb[:,0].mean(axis=0)+raw
    if fit:
        pelvis=close_to(qb[:,0],qb[:,0].mean(axis=0)+sway(raw,[.010-.004*run,.005,.003],[.010,.005,.003]),.57)
        # Bound the source's torso recoil relative to this character's resting
        # silhouette. Limits are in degrees about model X/Y/Z, in world space.
        peaks=[[.8,3.4,1.25],[1.15,1.8,.89],[1.98,3.7,1.1],[1.8,2.6,1.08],[1.57,1.7,.98]]
        for j in range(5):
            baseline=log(rb[:,j])
            source=log(out[j])
            peak=np.array(peaks[j])*D*(1+.26*run)
            out[j]=blend(rb[:,j],exp(baseline.mean(axis=0)+sway(source,peak,peak)),.67)
    r[:,0]=out[0]
    # Footfall schedule and ground anchors come from the matched level-floor
    # capture. Swing height, timing within swing and toe roll follow the take.
    feet={}
    for s,k,vol,word in SIDES:
        i=k+2
        side=int(s>0)
        support=rows[:,8+side]>.5
        toe=ankle(i,word)
        if not fit:
            r[:,i]=rotate_x(toe)
            continue
        a=qb[:,i]
        lift=rows[:,10+side]
        wave=(~support)*smooth(lift/max(.001,lift.max()))
        goal=h[i]*scale
        goal[:,0]=s*.089+sway(goal[:,0],.0035,.005)
        floor=np.median(goal[support,1])
        level=np.median(a[support,1])
        amplitude=.030+.009*run
        goal[:,1]=level+amplitude*np.clip((goal[:,1]-floor)/max(.005,goal[:,1].max()-floor),0,1)
        goal[:,2]=sway(goal[:,2],.108+.012*run,.094)
        feet[k]=a+wave[:,None]*np.clip(goal-a,[-.004,-.006,-.028],[.004,.005,.028])*.79
        r[:,i]=blend(rb[:,i],rotate_x(np.clip(toe*.16,-.148,.102)),.65*wave)
    p[:,0]=pelvis
    if fit:
        # Spend vertical travel before solving the chain. Never stretch either
        # bone, rotate a planted paw or shift the ground contact to mask a miss.
        down=np.zeros(count)
        for s,k,vol,word in SIDES:
            delta=pelvis+mul(r[:,0],shift[:,k])-feet[k]
            span=length(B[k+1]-B[k])+length(B[k+2]-B[k+1])-.0004
            room=span**2-delta[:,0]**2-delta[:,2]**2
            if np.any(room<0):raise ValueError('Horizontal overreach')
            down=np.maximum(down,delta[:,1]-np.sqrt(room))
        p[:,0,1]-=down
    for s,k,vol,word in SIDES:
        fk(k)
        if not fit:
            limb(k);limb(k+1)
            continue
        end=feet[k]
        along=end-p[:,k]
        t=unit(along)
        d=length(along)
        a,b=length(B[k+1]-B[k]),length(B[k+2]-B[k+1])
        x=(a*a-b*b+d*d)/(2*d)
        # Use the human knee's lateral travel for the pole vector only.
        knee=h[k+1]-.5*(h[k]+h[k+2])
        pole=np.zeros_like(knee)
        pole[:,0]=s*.079+np.clip(knee[:,0]*1.3,-.055,.055)
        pole[:,2]=-1
        pole=unit(pole-dot(pole,t)[:,None]*t)
        p[:,k+1]=p[:,k]+t*x[:,None]+pole*np.sqrt(np.maximum(a*a-x*x,0))[:,None]
        p[:,k+2]=end
        for j in [k,k+1]:r[:,j]=aim(B[j+1]-B[j],p[:,j+1]-p[:,j])
    if not fit:
        # Give uncorrected FK its best constant vertical registration too.
        soles=np.concatenate([p[rows[:,8+i]>.5,k,1] for i,k in enumerate([11,25])])
        p[:,[0,9,10,11,23,24,25],1]+=.06055-np.median(soles)
    for j in [1,2,3,4]:fk(j);r[:,j]=out[j]
    for j in [5,6,7,8]:fk(j)
    def arm_angle(j):
        v=mul(inv(attitudes[2]),h[j+1]-h[j])
        return np.unwrap(np.arctan2(-v[:,2],-v[:,1]))
    for s,k,vol,word in SIDES:
        # Acromion, upper arm and forearm. Preserve the character's elbow
        # opening and wrist-to-claw geometry, with no humanoid finger remap.
        clav=k+3
        fk(clav)
        if clav in h:
            delta=aim(rest[k+4]-rest[clav],h[k+4]-h[clav])
            if fit:
                relative=inv(out[2])@delta
                j=log(relative)
                change=sway(j,np.array([1.0,1.45,.79])*D,2*D)
                r[:,clav]=r[:,2]@exp(log(local[:,clav])*.55+change*.65)
            else:r[:,clav]=delta
        if not fit:
            fk(k+4);limb(k+4);limb(k+5)
        else:
            upper=arm_angle(k+4)
            flex=np.unwrap(arm_angle(k+5)-upper)
            for j,w,amount in [(k+4,upper,5.0+2.2*run),(k+5,flex,2.4+1.1*run)]:
                v=log(local[:,j])
                pitch=v[:,0].mean()+sway(w,amount*D,amount*D)
                v[:,0]=close_to(v[:,0],pitch,.8)
                fk(j,exp(v))
        for j in range(k+6,k+14):fk(j)
        # Leading/trailing pant sections interpolate driver matrices, as in
        # RoamFold for a level floor, to retain volume over the bent knee.
        open_=smooth((p[:,k+2,1]-p[:,k,1]+.281-.025)/.04)
        for j,part in [(vol,.394),(vol+1,.785)]:
            def at(b):return p[:,b]+mul(r[:,b],B[j]-B[b])
            p[:,j]=close_to(at(0),at(k+2),part)
            r[:,j]=blend(r[:,0],r[:,k+2],part)
            if j==vol:
                p[:,j,1]+=.009*open_
                r[:,j]=exp(open_[:,None]*[0,0,-s*1.8*D])@r[:,j]
            else:
                p[:,j,0]+=s*(.009*open_+np.maximum(0,.083-s*p[:,k+2,0])*.35)
                p[:,j,1]-=.001*open_
    m=np.concatenate([r,(p-mul(r,B))[...,None]],axis=-1)
    result=base.copy()
    result[:,:492]=m.reshape(count,492)
    return result


def explain(data,base,h,rows,stride,name):
    rb,pb=world(base)
    r,p=world(data)
    info={}
    result=rows.copy()
    result[:,12:18]=p[:,[11,25]].reshape(len(rows),6)
    result[:,18:]=0
    horizontal=0.
    result[:,10:12]=np.maximum(0,p[:,[11,25],1]-.06055)
    # Measure the same ankle + leading toe proxy as the live editor test.
    for s,k,vol,word in SIDES:
        i=k+2
        lock=rows[:,8+int(s>0)].astype(bool)
        tip=p[:,i]+mul(r[:,i],[0,-.060,-.081])
        both=np.stack([p[:,i],tip],axis=1)+rows[:,None,3:6]
        for j,b in enumerate(lock):
            if not b:continue
            if j==0 or not lock[j-1]:target=both[j]
            result[j,19]=max(result[j,19],length(both[j]-target).max())
            horizontal=max(horizontal,length((both[j]-target)[:,[0,2]]).max())
    info['max_horizontal_support_drift_mm']=float(horizontal*1000)
    info['max_support_drift_mm']=float(result[:,19].max()*1000)
    info['max_support_drift_frame']=int(result[:,19].argmax())
    info['max_root_excursion_mm']=(1000*np.ptp(p[:,0],axis=0)).tolist()
    info['min_ankle_distance_mm']=float(length(p[:,11]-p[:,25]).min()*1000)
    info['determinant_max_error']=float(abs(np.linalg.det(r)-1).max())
    info['max_foot_delta_mm']=float(length(np.diff(p[:,[11,25]],axis=0)).max()*1000)
    info['rms_vs_base_mm']={}
    for part,ids in [('pelvis',[0]),('head',[4]),('paw',[15,29]),('knee',[10,24]),('ankle',[11,25])]:
        info['rms_vs_base_mm'][part]=float(np.sqrt(np.mean(length(p[:,ids]-pb[:,ids])**2))*1000)
    info['swing_only_ankle_rms_mm']=float(np.sqrt(np.mean(length(p[:,[11,25]]-pb[:,[11,25]])[rows[:,8:10]==0]**2))*1000)
    # The local upper-arm flexion curve, excluding torso rotation, is a
    # measurable signal from the take independent of the planted-paw track.
    shoulders=orient(h)[2]
    info['shoulder_correlation']=[]
    info['shoulder_swing_deg']=[]
    for s,k,vol,word in SIDES:
        v=mul(inv(shoulders),h[k+5]-h[k+4])
        angle=np.unwrap(np.arctan2(-v[:,2],-v[:,1]))
        out=log(inv(r[:,k+3])@r[:,k+4])[:,0]
        info['shoulder_correlation'].append(float(np.corrcoef(angle,out)[0,1]))
        info['shoulder_swing_deg'].append(float(np.ptp(out)/D))
    legs=[10,11,24,25]
    changed=length(p[:,legs]-p[:,P[legs]])-length(B[legs]-B[P[legs]])
    info['leg_length_max_error_mm']=float(np.max(abs(changed))*1000)
    secondary=[5,6,7,8,15,16,17,18,19,20,21,22,29,30,31,32,33,34,35,36]
    def rel(a):return inv(a[:,P[secondary]])@a[:,secondary]
    error=length(log(inv(rel(rb))@rel(r)))
    info['secondary_local_error_deg']=float(error.max()/D)
    info['max_cycle_boundary_delta_mm']=float(length(p[stride]-p[stride-1]).max()*1000)
    if not np.isfinite(data).all() or info['determinant_max_error']>.00005:raise ValueError('Non-rigid matrices')
    if info['leg_length_max_error_mm']>.001:raise ValueError('Stretched leg')
    if info['secondary_local_error_deg']>.001:raise ValueError('Secondary phase mismatch')
    if name!='Direct' and info['max_support_drift_mm']>.25:raise ValueError('Lost foot contact')
    return result,info


def evaluate(tag,pace,overrides,first,last):
    fn,rest,source=read(tag,overrides,first,last)
    run=pace=='Run'
    base,rows,phase,stride,target=reference(run)
    h=fn(phase)
    scale=source['meters_per_source_unit']['leg']
    source['playback_rate']=source['seconds']*60/stride
    target['bind_sha256']=sha(BIND)
    target['solver_sha256']=sha(Path(__file__))
    for variant in ['Base','Direct','Fit']:
        data=base if variant=='Base' else retarget(base,rows,h,rest,scale,run,variant=='Fit')
        table,metrics=explain(data,base,h,rows,stride,variant)
        stem='Ramble'+pace if tag=='RambleSource'+pace else tag
        d=proof(stem+variant)
        d.mkdir(exist_ok=True)
        f=d/'ramble-poses.bin'
        payload=struct.pack('<IIf',len(data),41,60.)+data.astype('<f4').tobytes()
        if not f.exists() or payload!=f.read_bytes():f.write_bytes(payload)
        s=io.StringIO()
        np.savetxt(s,table,delimiter=',',header=CSV,comments='',fmt='%.10g')
        for out,text in [('ramble.csv',s.getvalue()),('stride.txt',str(stride)+'\n')]:
            path=d/out
            if not path.exists() or text!=path.read_text(encoding='ascii'):path.write_text(text,encoding='ascii')
        write(d/'mapping.json',dict(variant=variant,pace=pace,source=source,target=target,metrics=metrics,
                                     matrices_sha256=sha(f),rows_sha256=sha(d/'ramble.csv')))
        print(d.name,'drift mm',round(metrics['max_support_drift_mm'],5),'paw rms mm',
              round(metrics['rms_vs_base_mm']['paw'],3),'shoulder correlation',np.round(metrics['shoulder_correlation'],3))


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--pace',choices=['Walk','Run'])
    cli.add_argument('--take',help='RambleRead output folder under Proof; requires --pace')
    cli.add_argument('--map',type=Path,help='Optional JSON of target joint label to exact source name')
    cli.add_argument('--first',type=int,default=0)
    cli.add_argument('--last',type=int)
    args=cli.parse_args()
    if args.take and not args.pace:cli.error('--take requires --pace')
    names=json.loads(args.map.read_text(encoding='utf8')) if args.map else {}
    for pace in [args.pace] if args.pace else ['Walk','Run']:
        evaluate(args.take or 'RambleSource'+pace,pace,names,args.first,args.last)


if __name__=='__main__':main()
