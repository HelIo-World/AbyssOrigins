"""Build and replay the live movement and greeting code without starting Unity."""
from pathlib import Path
from dataclasses import dataclass
import hashlib
import json
import os
import struct
import subprocess
import tempfile

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'Art'
TEST=ROOT/'Tests'
SRC=ROOT/'Assets/Moss'
PROOF=ROOT/'Proof'
EDITOR=Path('C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
JOINTS=json.loads((ART/'Bind.json').read_text(encoding='utf8'))['bones']
B=np.array([j['at'] for j in JOINTS])
RUNTIME=['TrailGround','TrailMotor','Wayfarer','FollowThrough','QuietPaws','RambleGreeting']
FIELDS='x y z yaw speed left right liftL liftR ik greet blend blush starts clock due next pace run elapsedL elapsedR spanL spanR heelL heelR'.split()


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def slice_code(text,a,b):
    i=text.index(a)
    return text[i:text.index(b,i)]



def pressure_probe(source):
    original=(SRC/'Editor/RamblePressure.cs').read_text(encoding='utf8')
    first=original.index('        var ground=new TrailGround();')
    extra="""
public sealed partial class GalleryWalk {
    static void PawFrame(Wayfarer rig,BinaryWriter b){
        for(int i=0;i<Wayfarer.Count;i++)for(int r=0;r<3;r++)for(int c=0;c<4;c++)b.Write(rig.Joint(i)[r,c]);
        for(int i=0;i<4;i++)b.Write(rig.expression[i]);
    }
    static bool IsFinite(float x)=>!(float.IsNaN(x)||float.IsInfinity(x));
    static void Pressure(bool cliff,string proof){
        var rig=new GalleryWalk(new TrailGround(),TrailGround.Spawn,180,0).actor;
""" + original[first:].replace('float.IsFinite','IsFinite').replace('Debug.Log','Console.WriteLine')
    header='        using var input=new BinaryReader'
    if header not in source:raise ValueError('Unknown harness')
    return source.replace(header,'        if(args.Length==2){Pressure(args[0]=="cliff",args[1]);return;}\n'+header)+extra


def regress(driver,tag):
    command,env,inputs=driver
    lines=[]
    for case in ['pressure','cliff']:
        folder=PROOF/(tag+case.title())
        folder.mkdir(exist_ok=True)
        line=subprocess.check_output([*command,case,folder],cwd=ROOT,env=env).decode('utf-8-sig').strip()
        print(line,flush=True)
        lines.append(line)
        meta=dict(inputs_sha256=inputs,trace=line,pressure_sha256=sha(SRC/'Editor/RamblePressure.cs'),
                  outputs_sha256={f.name:sha(f) for f in [folder/'ramble.csv',folder/'ramble-poses.bin']})
        (folder/'check.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    return lines


def build(tmp,editor=EDITOR,motion=None,greeting=None,pressure=False):
    tmp=Path(tmp)
    engine=editor/'Managed/UnityEngine'
    libs=editor/'MonoBleedingEdge/lib/mono/4.5'
    mono=editor/'MonoBleedingEdge/bin/mono.exe'
    files=[SRC/(k+'.cs') for k in RUNTIME]+[TEST/'TrailProbe.cs']
    if greeting is not None:files[RUNTIME.index('RambleGreeting')]=greeting
    exploration=(SRC/'Exploration.cs').read_text(encoding='utf8')
    passage=(SRC/'Passage.cs').read_text(encoding='utf8')
    outdoor=slice_code(exploration,'    void PoseOutdoor(','    static float Axis(')
    # Keep only BeginGesture's outdoor branch. The remaining path addresses
    # fixed cameras, which this process never creates.
    outdoor+=slice_code(passage,'    public void BeginGesture(){','            StopPath();')+'        }\n    }\n'
    bind='actor.parents=new int[]{'+','.join(str(j['parent']) for j in JOINTS)+'};\n'
    bind+='actor.bind=new Vector3[]{'+','.join('new Vector3('+','.join(str(v)+'f' for v in j['at'])+')' for j in JOINTS)+'};'
    harness=(TEST/'RambleCadence.cs').read_text(encoding='utf8')
    source=harness.replace('// @@OUTDOOR@@',outdoor).replace('// @@BIND@@',bind)
    if pressure:source=pressure_probe(source)
    (tmp/'Harness.cs').write_text(source,encoding='utf8')
    runtime=(motion or SRC/'RambleMotion.cs').read_text(encoding='utf8')
    if runtime.count('leg.swinging=true;')!=1:raise ValueError('Review foot-start observer')
    runtime=runtime.replace('leg.swinging=true;','MarkStart(r.next);leg.swinging=true;')
    (tmp/'Observed.cs').write_text(runtime,encoding='utf8')
    capture=tmp/'Cadence.exe'
    env={**os.environ,'MONO_PATH':str(engine)}
    refs=[engine/'UnityEngine.CoreModule.dll',engine/'UnityEngine.ManagedKernelModule.dll',libs/'Facades/netstandard.dll']
    process=subprocess.run([mono,libs/'csc.exe','/nologo','/langversion:latest','/unsafe','/optimize+',
                            '/target:exe','/main:GalleryWalk','/out:'+str(capture),*('/reference:'+str(f) for f in refs),
                            *files,tmp/'Harness.cs',tmp/'Observed.cs'],env=env,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if process.returncode:raise RuntimeError(process.stdout.decode(errors='replace'))
    sources=files+[SRC/'Exploration.cs',SRC/'Passage.cs',motion or SRC/'RambleMotion.cs',ART/'Bind.json',
                   ROOT/'Assets/Resources/Trail.bytes',TEST/'RambleCadence.cs',Path(__file__)]
    return [mono,capture],env,{f.name:sha(f) for f in sources}


@dataclass
class Route:
    name:str
    root:tuple
    segments:list
    event:int


def drive(tmp,driver,tasks):
    command,env,_=driver
    spec=Path(tmp)/'inputs.bin'
    total=0
    with spec.open('wb') as dst:
        dst.write(struct.pack('<i',len(tasks)))
        for route,schedule in tasks:
            dst.write(struct.pack('<4fi',*route.root,len(schedule)))
            total+=len(schedule)+1
            for seg,dt,first in schedule:
                _,x,z,run,cue=route.segments[seg]
                dst.write(struct.pack('<2f2i',x,z,int(run)+2*int(first and cue),dt))
    raw=subprocess.check_output([*command,spec],cwd=ROOT,env=env)
    # Windows Mono can prepend the console UTF-8 signature to a pipe.
    size=4*total*(len(FIELDS)+496)
    offset=3 if len(raw)==size+3 and raw.startswith(b'\xef\xbb\xbf') else 0
    values=np.frombuffer(raw,dtype='<f4',offset=offset).reshape(total,len(FIELDS)+496)
    if not np.isfinite(values).all():raise ValueError('Invalid matrices')
    start=0
    for route,schedule in tasks:
        end=start+len(schedule)+1
        yield values[start:end]
        start=end


class Samples:
    def __init__(self,data,schedule):
        self.samples=data
        self.dt=np.array([0]+[dt for _,dt,_ in schedule])
        self.t=self.dt.cumsum()
        self.segment=np.array([-1]+[k for k,_,_ in schedule])
        for i,k in enumerate(FIELDS):setattr(self,k,data[:,i].astype(float))
        self.root=data[:,:3].astype(float)
        self.packed=data[:,len(FIELDS):]
        self.matrices=self.packed[:,:492].reshape(-1,41,3,4).astype(float)
        self.q=(self.matrices[:,:,:,:3]@B[:,:,None])[:,:,:,0]+self.matrices[:,:,:,3]
        self.ankle=self.q[:,[11,25]]
        self.pad=self.ankle+self.matrices[:,[11,25],:,:3]@np.array([0,-.060,-.081])
        self.paw=self.q[:,[15,29]]
        self.claw=self.paw+np.einsum('nkij,kj->nki',self.matrices[:,[15,29],:,:3],
                                    np.array([[-.032,-.0791,-.03855],[.032,-.0791,-.03855]]))
        self.loaded=data[:,5:7].astype(bool)
        self.new=(self.starts.astype(int)[:,None]&np.array([1,2]))>0
        self.same=self.loaded[1:]&self.loaded[:-1]&~self.new[1:]
        self.pad_world=self.world(self.pad)
        self.ankle_world=self.world(self.ankle)

    def world(self,q):
        a=np.deg2rad(self.yaw)[:,None]
        c,s=np.cos(a),np.sin(a)
        x,y,z=q.transpose(2,0,1)
        return np.stack([c*x+s*z,y,-s*x+c*z],axis=-1)+self.root[:,None,:]

    def slip(self):
        # First loaded sample after a swing is a new anchor. Keep the full
        # contact-interval error, not just the last two observed frames.
        idx=np.arange(len(self.t))[:,None]
        anchored=np.maximum.accumulate(np.where(np.vstack(([True,True],~self.same)),idx,0),axis=0)
        def err(v):
            p=v[anchored,np.arange(2)]
            return np.linalg.norm(v-p,axis=-1)
        return np.maximum(err(self.pad_world),err(self.ankle_world))
