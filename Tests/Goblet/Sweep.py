"""Offline geometric cost sweep using production positions and LOD decisions.
It is not a GPU measurement. The adapter replaces native Unity entry points
in a temporary copy. The production source and project settings stay intact.
"""
import argparse,json,os,re,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
moss=root/'Assets/Moss'
src=moss/'Reach'
assets=root/'Assets/Resources/Goblet'

def adapt(source):
    def cut(a,b,text):
        nonlocal source
        i=source.index(a);j=source.index(b,i+len(a))
        source=source[:i]+text+source[j:]
    def swap(a,b):
        nonlocal source
        assert a in source,a
        source=source.replace(a,b)
    swap('sealed class Ornaments','sealed partial class Ornaments')
    cut('        public void Open(){','        public void Release(){','        public void Open(){if(high==0)Register(this);}\n')
    swap('source=null;request=null;','high=0;source=null;request=null;')
    cut('        if(!parent||!lens','    Form Species','        for(int i=0;i<pages.Length;i++)pages[i]=new Page();\n    }\n')
    cut('        if(Application.isPlaying){','        Residents=0;','')
    swap('if(!f.source)f.Open();','if(f.high==0)f.Open();')
    swap('if(f.source)Residents++;','if(f.high!=0)Residents++;')
    cut('        var rp=new RenderParams','        batch.count=0;','        LastDraws++;\n')
    cut('    void Fixtures(float s){','    static float FloorAt','    void Fixtures(float s){}\n')
    swap('Plane[]','Clip[]')
    swap('new Plane[6]','new Clip[6]')
    swap('GeometryUtility.TestPlanesAABB','InFrame')
    cut('    void Draw(ScriptableRenderContext','        LastDraws=LastVisible','    void Observe(Vector3 eye,Vector3 look,float fov,float aspect){\n')
    cut('        var eye=camera.transform.position;', '        int count=0,desire', '''        Frustum(eye,look,fov,aspect);
        float angle=.5f/Tan(fov*Deg2Rad*.5f);
        var beam=new Vector3(.39f,-.84f,.37f);
''')
    swap('page.box.SqrDistance(eye)','Distance(page.box,eye)')
    swap('it.box.SqrDistance(eye)','Distance(it.box,eye)')
    swap('camera.orthographic?1:Max','Max')
    swap('var forward=camera.transform.forward;','var forward=look.normalized;')
    swap('RenderPipelineManager.beginCameraRendering-=Draw;','')
    return source

def run(options):
    folder=options.out.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    tools=options.editor
    managed=tools/'Managed/UnityEngine'
    mono=tools/'MonoBleedingEdge'
    runner=mono/'bin/mono.exe'
    compiler=mono/'lib/mono/4.5/csc.exe'
    refs=[managed/(s+'.dll') for s in ('UnityEngine.CoreModule','UnityEngine.PhysicsModule','UnityEngine.ManagedKernelModule')]
    refs+=[mono/'lib/mono/4.5/Facades/netstandard.dll',root/'Library/ScriptAssemblies/Assembly-CSharp.dll']
    env=dict(os.environ,MONO_PATH=os.pathsep.join([str(managed),str(refs[-1].parent)]))
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        meta=d/'figures.txt'
        with meta.open('w',encoding='utf-8') as f:
            totals=json.loads((root/'Proof/Goblet/library.json').read_text('utf-8-sig'))['entries']
            for name,entry in totals.items():
                actor=(assets/(name+'.prefab')).read_text('utf-8-sig')
                x,y,z=map(float,re.search(r'm_LocalReferencePoint: \{x: ([^,]+), y: ([^,]+), z: ([^}]+)',actor).groups())
                size=float(re.search(r'm_Size: (\S+)',actor)[1])
                lod=float(re.search(r'screenRelativeHeight: (\S+)',actor)[1])
                fb=entry['full']; lb=entry['low']
                lo=[min(a,b) for a,b in zip(fb['bounds'][0],lb['bounds'][0])]
                hi=[max(a,b) for a,b in zip(fb['bounds'][1],lb['bounds'][1])]
                print(name,size/lod,fb['triangles'],lb['triangles'],x,y,z,*lo,*hi,file=f)
        (d/'Planner.cs').write_text(adapt((src/'Ornaments.cs').read_text('utf-8-sig')),encoding='utf-8')
        boughs=(src/'Boughs.cs').read_text('utf-8-sig')
        m='Matrix4x4.TRS(p,Quaternion.Euler(0,yaw,0),Vector3.one*size)'
        assert m in boughs
        (d/'Trees.cs').write_text(boughs.replace(m,'Ornaments.Pose(p,yaw,size)'),encoding='utf-8')
        files=[src/'DetailBlend.cs',d/'Planner.cs',d/'Trees.cs',src/'Descent.cs',src/'FourthGround.cs',src/'IFourthSoil.cs',Path(__file__).with_name('Sweep.cs')]
        exe=d/'Sweep.exe'
        args=[runner,compiler,'/nologo','/nowarn:0436,0219,0169,0414,0649','/langversion:preview','/target:exe','/optimize+','/out:'+str(exe)]
        subprocess.run(args+['/reference:'+str(p) for p in refs]+files,check=True,env=env)
        subprocess.run([runner,exe,meta,folder/'views.dat',folder/'seed.dat',folder/'line.bin'],check=True,env=env)
    views=[tuple(map(int,s.split())) for s in (folder/'views.dat').read_text('utf-8-sig').splitlines()]
    def quantile(i,v=views):
        vals=sorted(t[i] for t in v)
        return {str(p):vals[int((len(v)-1)*p/100)] for p in [0,50,90,95,99,100]}
    entries={label:quantile(i+2) for i,label in enumerate(('colour','sun','batches','visible','near','loaded'))}
    entries['count']=len(views)
    entries['peaks']=[max(views,key=lambda t:t[i]) for i in (2,3,4)]
    excess=[a for a in views if a[2]>(650000 if abs(a[0]-1664)<52 else 458000)]
    entries['over']=len(excess)
    print(entries)
    for x in [0,376,570,1504,1664,2256,2720,3952,4384,4976,5632,6432,7392,11080,11224]:
        group=[a for a in views if abs(a[0]-x)<=2]
        print(x,'max',max(a[2] for a in group),'visible',max(a[5] for a in group))
    (folder/'summary.json').write_text(json.dumps(entries,indent=1),encoding='utf-8')
    if options.strict:assert not excess,excess[:2]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--editor',type=Path,default=Path('C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data'))
    p.add_argument('--out',type=Path,default=root/'Proof/Goblet/Sweep')
    p.add_argument('--strict',action='store_true')
    run(p.parse_args())

