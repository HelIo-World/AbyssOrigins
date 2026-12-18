"""Compile and exercise production RootCuts, Plot, Ground and transform code.
All files adapted for headless Mono are private temporary copies. Uses no
native Unity calls, assets are opened as the same bytes used by the game.
"""
import argparse,os,subprocess,tempfile
from pathlib import Path
from Sweep import adapt,root,src

def run(options):
    data=options.editor
    engine=data/'Managed/UnityEngine'
    mono=data/'MonoBleedingEdge'
    runner=mono/'bin/mono.exe'
    compiler=mono/'lib/mono/4.5/csc.exe'
    refs=[engine/(id+'.dll') for id in ('UnityEngine.CoreModule','UnityEngine.PhysicsModule','UnityEngine.ManagedKernelModule')]
    refs.extend([mono/'lib/mono/4.5/Facades/netstandard.dll',root/'Library/ScriptAssemblies/Assembly-CSharp.dll'])
    env=dict(os.environ,MONO_PATH=os.pathsep.join([str(engine),str(refs[-1].parent)]))
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        (d/'Renderer.cs').write_text(adapt((src/'Ornaments.cs').read_text('utf-8-sig')),encoding='utf-8')
        boughs=(src/'Boughs.cs').read_text('utf-8-sig')
        native='Matrix4x4.TRS(p,Quaternion.Euler(0,yaw,0),Vector3.one*size)'
        assert native in boughs
        (d/'Landmarks.cs').write_text(boughs.replace(native,'Ornaments.Pose(p,yaw,size)'),encoding='utf-8')
        entry='ShoulderScan' if options.shoulders else 'Slides' if options.motion else 'Crossings'
        driver=Path(__file__).with_name(entry+'.cs')
        if options.shoulders:
            # Keep the original cold-bank baseline intact. Only redirect
            # the path of the diagnostic table, not the sampling algorithm.
            driver=d/'ShoulderScan.cs'
            original=(root/'Tests/LayersFlora/ShoulderScan.cs').read_text('utf-8-sig')
            target='Proof/LayersFlora/ShoulderSurvey.tsv'
            if target not in original:raise RuntimeError("Update shoulder report target")
            driver.write_text(original.replace(target,'Proof/Goblet/Crossings/ShoulderSurvey.tsv'),encoding='utf-8')
        files=[src/'DetailBlend.cs',d/'Renderer.cs',d/'Landmarks.cs',src/'Descent.cs',src/'FourthGround.cs',src/'IFourthSoil.cs',
               Path(__file__).with_name('Sweep.cs'),driver]
        exe=d/'Crossings.exe'
        args=[runner,compiler,'/nologo','/nowarn:0436,0219,0169,0414,0649','/langversion:preview',
              '/target:exe','/optimize+','/main:'+entry,'/out:'+str(exe)]
        subprocess.run(args+['/reference:'+str(p) for p in refs]+files,cwd=root,check=True,env=env)
        dest=root/'Proof/Goblet'/('CrossingsBrief' if options.brief else 'Crossings')
        dest.mkdir(exist_ok=True)
        if options.shoulders:
            text=subprocess.check_output([runner,exe],cwd=root,env=env).decode('utf-8-sig').replace('\r\n','\n')
            (dest/'ShoulderScan.txt').write_text(text,encoding='utf-8')
            print(text)
            if len((dest/'ShoulderSurvey.tsv').read_text('utf-8-sig').splitlines())!=1:
                raise AssertionError('Cold shoulder geometry projects into the walking surface')
        else:
            subprocess.run([runner,exe,dest,'brief' if options.brief else 'full'],cwd=root,check=True,env=env)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--editor',type=Path,default=Path('C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data'))
    mode=ap.add_mutually_exclusive_group()
    for choice in ['--brief','--motion','--shoulders']:
        mode.add_argument(choice,action='store_true')
    run(ap.parse_args())

