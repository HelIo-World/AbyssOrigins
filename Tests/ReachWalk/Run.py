"""Run from Tests/ReachWalk with local Unity Mono. Never launches the editor.
Copies in Proof/WalkSurvey/Isolation are ephemeral. Only native inputs/outputs
are adapted: camera transform storage, sight-mesh readback and sphere sweep.
The same editor C# scenarios also run in Unity's actual camera and PhysX.
"""
from pathlib import Path
from subprocess import run
from os import environ,pathsep
from hashlib import sha256
import argparse,re

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Assets/Moss'
EVIDENCE=ROOT/'Proof/WalkSurvey'
OUT=EVIDENCE/'Isolation'
OUT.mkdir(exist_ok=True,parents=True)
names={}

def read(src):
    raw=(SOURCE/src).read_bytes()
    names[src]=sha256(raw).hexdigest()
    return raw.decode('utf-8-sig').replace('\r','')
def write(name,value):
    (OUT/name).write_text(value,encoding='utf8')
def script(location,exchange=()):
    text=read(location)
    for old,new in exchange:
        if old not in text:raise RuntimeError("Production changed: "+old)
        text=text.replace(old,new)
    write(Path(location).name,text)
def slice_(text,left,right):
    i=text.index(left);j=text.index(right,i)
    return text[i:j]

def prepare():
    for f in ['PartyTrail.cs','TrailMotor.cs','TrailGround.cs','Reach/IFourthSoil.cs','Reach/Boughs.cs','Editor/WalkSurvey.cs']:
        script(f)
    script('Reach/Descent.cs',[('Quaternion.Euler(0,Yaw(s)+90,0)','LensBuffer.Euler(0,Yaw(s)+90,0)')])
    script('OrbitRig.cs',[('    float tilt,','    public string Trace;\n    float tilt,'),
                          ('        saved=now;',r'''        Trace=$"{range:F3}\t{free:F3}\t{future:F3}\t{middle:F3}\t{ahead:F3}\t{lift:F3}\t{target:F3}\t{clear:F3}\t{arm:F3}";
        saved=now;'''),('    Camera lens;', '    LensBuffer lens;'),('OrbitRig(Camera lens,','OrbitRig(LensBuffer lens,'),
                          ('Rebind(Camera camera)','Rebind(LensBuffer camera)'),('Quaternion.Euler(view,Yaw,0)','LensBuffer.Euler(view,Yaw,0)')])
    script('Reach/FourthGround.cs',[('Physics.SphereCast(','Sight.SphereCast(')])
    script('LayerSky/Hollow.cs')
    # Keep the exact landmark windows and mesh selection. The renderer,
    # scheduling of unused foliage and draw calls need no standalone double.
    src=read('Reach/Ornaments.cs')
    room=slice_(src,'    bool Screen(', '        Mesh mesh=Resources.Load<Mesh>("Goblet/"+name+"Sight");')
    room=room.replace('Retire(walls[i]);walls[i]=null;', 'walls[i]=false;Sight.Active[i]=false;')
    calls=slice_(src,'        bool changed=Screen(', '        CameraSurfaces=')
    write('Ornaments.cs',"""using UnityEngine;
using static Descent;
using static UnityEngine.Mathf;
public sealed class Ornaments {
    bool[] walls = Sight.Active;
"""+room+"""
        walls[i]=true;
        Sight.Install(i,name,origin,Side(at));
        return true;
    }
    public void Tick(float s){
"""+calls+"""
    }
}
""")
    # Same reader, precision grouping, material exclusions and faces as
    # GobletSight. Feed the resulting triangles into TrailGround.Sweep.
    src=read('Goblet/Editor/GobletSight.cs')
    decode=slice_(src,'        string path=','        var mesh=new Mesh')
    decode=decode.replace('        ctx.DependsOnSourceAsset(path);','')
    write('SightInput.cs',"""using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
public partial class TrailGround{
    public static TrailGround Decode(string id){
"""+decode+"""
        return BuildSight(points,index);
    }
}
""")
    party=read('PartyWalk.cs')
    scales=slice_(party,'    public const int Members','    static readonly string[] names')+slice_(party,'    public static float WorldScale','    public static string PartyPath')
    write('Proportions.cs',"""using UnityEngine;
public partial class TrailGround{
"""+slice_(party,'    public float Height(Vector3 world)', '}')+"""}
public sealed class GalleryWalk{
    public int Hero;
"""+scales+"}\n")
    script_root=Path(__file__).parent
    write('Isolation.cs',(script_root/'Isolation.cs').read_text(encoding='utf-8-sig'))
    write('Pressure.cs',(script_root/'Pressure.cs').read_text(encoding='utf-8-sig'))
    write('Runbook.cs',(script_root/'Runbook.cs').read_text(encoding='utf-8-sig'))
    for src in ['Goblet/Mesh/HideoutFar.meshbin','Goblet/Mesh/SpringFar.meshbin','../Resources/Goblet/RootCuts.bytes']:
        names[src]=sha256((SOURCE/src).read_bytes()).hexdigest()
    (EVIDENCE/'Sources.sha256').write_text(''.join(f"{v}  Assets/Moss/{k}\n" for k,v in names.items()),encoding='utf-8')
    return ('PartyTrail TrailMotor TrailGround IFourthSoil Boughs WalkSurvey Descent OrbitRig FourthGround Hollow '
            'Ornaments SightInput Proportions Isolation Runbook Pressure').split()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--editor',type=Path,default=Path('C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data'))
    ap.add_argument('test',nargs='?',default='all',choices=('all','build','quick','main','party','sites','passages','lens','press','rims','guide','swings','mini','repro'))
    ap.add_argument('--variant',default='')
    o=ap.parse_args()
    files=prepare()
    if o.variant:
        from Damping import adapt
        dest=OUT/'OrbitRig.cs'
        write('OrbitRig.cs',adapt(dest.read_text(encoding='utf8'),o.variant))
    mono=o.editor/'MonoBleedingEdge'
    runner=mono/'bin/mono.exe'
    compiler=mono/'lib/mono/4.5/csc.exe'
    engine=o.editor/'Managed/UnityEngine'
    refs=[engine/('UnityEngine.'+name+'Module.dll') for name in ('Core','Physics','ManagedKernel')]
    refs.append(mono/'lib/mono/4.5/Facades/netstandard.dll')
    env=dict(environ,MONO_PATH=str(engine))
    exe=OUT/'Walk.exe'
    run([runner,compiler,'/nologo','/langversion:preview','/define:REACH_STANDALONE',
         '/target:exe','/optimize+','/main:WalkSurvey','/out:'+str(exe)] +
        ['/reference:'+str(p) for p in refs]+[str(OUT/(s+'.cs')) for s in files],cwd=ROOT,check=True,env=env)
    if o.test!='build':
        raise SystemExit(run([runner,exe,o.test],cwd=ROOT,env=env).returncode)
if __name__=='__main__':main()
