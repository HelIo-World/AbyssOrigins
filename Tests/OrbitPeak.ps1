#requires -Version 5.1
# Exercise production mapping and collision code under Unity's offline Mono.
[CmdletBinding()]
param([ValidateSet('baseline','brake','reserve')][string]$Run='baseline',[switch]$Motion,[switch]$Arc,
    [string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
$oldPath=$env:MONO_PATH
$oldRun=$env:ORBIT_RUN
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/OrbitPeak'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+','/unsafe',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs','Tests/TrailProbe.cs','Tests/OrbitPose.cs',
        "$dest/$Run-rig.cs","$dest/$Run-resize.cs",'Tests/OrbitPeak.cs','Tests/OrbitPeakArc.cs')
    $resize=Get-Content -LiteralPath Tests/OrbitResize.cs -Raw -Encoding utf8
    $resize=$resize.Replace('public static void Main(string[] args){','public static void Main(string[] args){if(args.Length>0 && args[0]=="arc"){Arc();return;}')
    $resize.Replace('const string Out="Proof/OrbitResize/";',('const string Out="Proof/OrbitPeak/'+$Run+'-";')) | Set-Content -LiteralPath "$dest/$Run-resize.cs" -Encoding utf8
    if($resize.IndexOf('const string Out="Proof/OrbitResize/";') -lt 0){throw 'Output routing guard'}
    # Exercise the same deterministic pressure inputs and thresholds as the
    # Editor check. Substitute the offline lens and viewport arithmetic.
    $source=Get-Content -LiteralPath Assets/Moss/Editor/OrbitProof.cs -Raw -Encoding utf8
    $start=$source.IndexOf('    static string Pressure(')
    if($start -lt 0){throw 'Review the OrbitProof pressure entry before running'}
    $body=$source.Substring($start).Replace('tr.position','tr.eye').Replace('tr.forward','Forward(tr)').Replace('cam.WorldToViewportPoint(','Project(cam,')
    $body=$body.Replace('var previous=tr.eye;','var previous=tr.eye; var before=rig.Probe;').Replace('if(step>.35f)largeSteps++;','Observe(frames-1,seed,group,k,j,feet,before,rig.Probe,step); if(step>.35f)largeSteps++;').Replace('return summary;','Report(); return summary;')
    @"
using System;
using UnityEngine;
using static UnityEngine.Mathf;
public static partial class OrbitResize {
$body
"@ | Set-Content -LiteralPath "$dest/$Run-pressure.cs" -Encoding utf8
    $rig=Get-Content -LiteralPath Assets/Moss/OrbitRig.cs -Raw -Encoding utf8
    # Rebuild only the guarded inner-sweep block so both sides remain
    # reproducible if the production branch already contains the change.
    $gate='if(moving&&next>clear+.1f&&corner+.012f<radius)'
    $sweep='clear=Clear(now,Max(corner+.012f,.102f),lift);'
    $a=$rig.IndexOf($gate)
    $b=$rig.IndexOf('arm=Min(clear,next);')
    if($a -lt 0 -or $b -le $a){throw 'SetLength has changed. Review the test.'}
    $block=$rig.Substring($a,$b-$a)
    if(!$block.Contains($sweep)){throw 'Unexpected contact path'}
    $step=switch($Run){
        'brake'   {'if(urgent)next=Max(clear,arm-speed*dt);'}
        'reserve' {'if(urgent)next=Min(next,Max(arm-speed*dt,clear+speed*dt));'}
        default   {''}
    }
    $rig=$rig.Substring(0,$a)+"$gate{`n            $step`n            $sweep`n        }`n        "+$rig.Substring($b)
    $rig=$rig.Replace('public sealed class OrbitRig','public sealed partial class OrbitRig')
    $rig=$rig.Replace('float previous=lift;', 'nowFree=free;farFree=future;middleFree=middle;shortestFree=shortest;goal=target;avoidance=avoid;this.edge=0; float previous=lift;')
    $rig=$rig.Replace('if(edge>.2f)relaxed=', 'this.edge=edge;if(edge>.2f)relaxed=')
    $rig=$rig.Replace('if(moving&&next>clear', 'raw=clear;soft=next;if(moving&&next>clear')
    $rig=$rig.Replace('arm=Min(clear,next);','lim=clear;arm=Min(clear,next);')
    $rig | Set-Content -LiteralPath "$dest/$Run-rig.cs" -Encoding utf8
    $env:ORBIT_RUN=$Run
    & $mono $csc @compile /main:OrbitResize /target:exe "/out:$dest/$Run.exe" "$dest/$Run-pressure.cs"
    if($LASTEXITCODE -ne 0){throw 'Offline camera compilation failed.'}
    if($Arc){
        & $mono "$dest/$Run.exe" arc | Tee-Object -FilePath "$dest/$Run-arc.txt"
        if($LASTEXITCODE -ne 0){throw 'Bank arc regression failed.'}
        return
    }
    if($Motion) {
        & $mono "$dest/$Run.exe" motion | Tee-Object -FilePath "$dest/$Run-motion.txt"
        if($LASTEXITCODE -ne 0){throw 'Motion regression failed.'}
        return
    }
    & $mono "$dest/$Run.exe" pressure | Tee-Object -FilePath "$dest/$Run.txt"
    if($LASTEXITCODE -ne 0){throw 'OrbitProof pressure failed.'}
} finally {
    $env:MONO_PATH=$oldPath
    $env:ORBIT_RUN=$oldRun
    Pop-Location
}
