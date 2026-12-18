"""Exercise every single-frame cancellation time on the actual greeting clock.

This isolates gesture timing and supplies the two contact flags. Run
Plate.RambleGreeting separately for the Unity skeleton, camera and terrain.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
HARNESS=r"""
class Wayfarer {
    @@DURATION@@
    public bool LeftPlanted,RightPlanted;
}
public sealed partial class GalleryWalk {
    class Cue {public float greet,blend;}
    Cue outing=new Cue();
    Wayfarer actor=new Wayfarer();
    static void Require(bool ok,string reason){if(!ok)throw new Exception(reason);}
    static void Main(){
        foreach(int hz in new[]{20,24,30,60,72,90,120,144,240}){
            float dt=1f/hz;
            int samples=0;
            float delay=0,step=0;
            var a=new GalleryWalk();
            var q=a.outing;
            a.AdvanceGreeting(dt,true,false);
            Require(q.greet<0&&q.blend==0,"held movement");
            q.greet=0;
            a.AdvanceGreeting(dt,false,false);
            Require(q.greet==0&&q.blend==0,"braking");
            a.actor.LeftPlanted=true;
            a.AdvanceGreeting(dt,false,true);
            Require(q.greet==0&&q.blend==0,"one support");
            a.actor.RightPlanted=true;
            int steps=(int)Math.Ceiling(Wayfarer.GestureDuration*hz)+1;
            for(int n=1;n<steps;n++){
                q.greet=0;q.blend=0;
                for(int i=0;i<n&&q.greet>=0;i++)a.AdvanceGreeting(dt,false,true);
                if(q.greet<0)continue;
                samples++;
                int j=0;
                for(;j<hz&&q.greet>=0;j++){
                    float t=q.greet;
                    a.AdvanceGreeting(dt,j==0,false);
                    if(q.greet<0)break;
                    step=Max(step,Abs(q.greet-t));
                    Require(q.blend<0,"return direction");
                    Require(Abs(q.blend)>=.9999f||Min(q.greet,Wayfarer.GestureDuration-q.greet)<.191f,"blending through locks");
                }
                Require(q.greet<0&&q.blend==0,"incomplete release");
                delay=Max(delay,(j+1)*dt);
            }
            Require(delay<.72f&&step<=dt*6.21f,"frame-dependent overshoot");
            Console.WriteLine(hz+"Hz "+samples+" interruptions, max time "+delay+" s, max source speed "+step*hz);
        }
    }
}
"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--editor-data',type=Path,default=Path('C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data'))
    data=parser.parse_args().editor_data
    engine=data/'Managed/UnityEngine'
    mono=data/'MonoBleedingEdge/bin/mono.exe'
    lib=data/'MonoBleedingEdge/lib/mono/4.5'
    src=ROOT/'Assets/Moss'
    out=ROOT/'Proof/RambleClock'
    out.mkdir(parents=True,exist_ok=True)
    code=(src/'RambleGreeting.cs').read_text(encoding='utf8')
    duration=re.search(r'public const float GestureDuration\s*=\s*[^;]+;',
                       (src/'QuietPaws.cs').read_text(encoding='utf8'))
    if duration is None:raise ValueError('Missing GestureDuration')
    cut=code.index('public sealed partial class Wayfarer')
    if 'void AdvanceGreeting(' not in code[:cut]:raise ValueError('Missing greeting clock')
    text='using System;\n'+code[:cut]+HARNESS.replace('@@DURATION@@',duration.group())
    test=out/'GreetingClock.cs'
    binary=out/'GreetingClock.exe'
    test.write_text(text,encoding='utf8')
    env={**os.environ,'MONO_PATH':str(engine)}
    refs=[engine/'UnityEngine.CoreModule.dll',engine/'UnityEngine.ManagedKernelModule.dll',
          lib/'Facades/netstandard.dll']
    subprocess.run([mono,lib/'csc.exe','/nologo','/langversion:latest','/optimize+',
                    '/target:exe','/out:'+str(binary),*('/reference:'+str(x) for x in refs),test],
                   env=env,check=True)
    stats=subprocess.check_output([mono,binary],env=env,encoding='utf8')
    checksum=hashlib.sha256((src/'RambleGreeting.cs').read_bytes()).hexdigest()
    (out/'summary.txt').write_text('RambleGreeting.cs SHA256 '+checksum+'\n'+stats,encoding='utf8')
    print(stats,end='')


if __name__=='__main__':main()
