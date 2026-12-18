#requires -Version 5.1
# Exercise production mapping and collision code under Unity's offline Mono.
[CmdletBinding()]
param([switch]$Stress,[switch]$MotionOnly,
    [string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',
    [string]$Python='python')
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
$oldPath=$env:MONO_PATH
$oldThreads=$env:OPENBLAS_NUM_THREADS
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/OrbitResize'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+','/unsafe',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs','Tests/TrailProbe.cs','Tests/OrbitPose.cs',
        'Assets/Moss/OrbitRig.cs','Tests/OrbitResize.cs')
    # Exercise the same deterministic pressure inputs and thresholds as the
    # Editor check. Substitute the offline lens and viewport arithmetic.
    $source=Get-Content -LiteralPath Assets/Moss/Editor/OrbitProof.cs -Raw -Encoding utf8
    $start=$source.IndexOf('    static string Pressure(')
    if($start -lt 0){throw 'Review the OrbitProof pressure entry before running'}
    $body=$source.Substring($start).Replace('tr.position','tr.eye').Replace('tr.forward','Forward(tr)').Replace('cam.WorldToViewportPoint(','Project(cam,')
    @"
using System;
using UnityEngine;
using static UnityEngine.Mathf;
public static partial class OrbitResize {
$body
"@ | Set-Content -LiteralPath "$dest/Pressure.cs" -Encoding utf8
    & $mono $csc @compile /main:OrbitResize /target:exe "/out:$dest/Resize.exe" "$dest/Pressure.cs"
    if($LASTEXITCODE -ne 0){throw 'Offline camera compilation failed.'}
    & $mono "$dest/Resize.exe" motion | Tee-Object -FilePath "$dest/motion.txt"
    if($LASTEXITCODE -ne 0){throw 'Resize and lens replacement checks failed.'}
    if($Stress){
        & $mono "$dest/Resize.exe" pressure | Tee-Object -FilePath "$dest/pressure.txt"
        if($LASTEXITCODE -ne 0){throw 'OrbitProof pressure failed.'}
    }
    $sources=@('Assets/Moss/OrbitRig.cs','Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs',
        'Assets/Resources/Trail.bytes','Assets/Moss/Editor/OrbitProof.cs','Tests/TrailProbe.cs','Tests/OrbitPose.cs',
        'Tests/OrbitResize.cs','Tests/OrbitResize.ps1')
    if(!$MotionOnly){
        & $mono "$dest/Resize.exe" poses | Tee-Object -FilePath "$dest/poses.txt"
        if($LASTEXITCODE -ne 0){throw 'Parked lens capture failed.'}
        $env:OPENBLAS_NUM_THREADS='1'
        if(!(Test-Path -LiteralPath $Python)){ $Python='python' }
        & $Python -X utf8 -B Tests/OrbitResize.py | Tee-Object -FilePath "$dest/mesh.txt"
        if($LASTEXITCODE -ne 0){throw 'Silhouette check failed.'}
        & $Python -X utf8 -B Tests/OrbitResizeStudy.py
        if($LASTEXITCODE -ne 0){throw 'Study full-body bound failed.'}
        $sources+=@('Tests/OrbitResize.py','Tests/OrbitResizeStudy.py','Art/ArmCheck.py',
                   'Assets/Moss/Scenes/Study.unity','Assets/Moss/GalleryWalk.cs','Assets/Moss/Exploration.cs')
        foreach($tag in 'Ramble07','RamblePressure4','RambleCliff4','RambleGreeting2'){
            $sources+=@("Proof/$tag/ramble.csv","Proof/$tag/ramble-poses.bin","$dest/$tag-lens.csv")
        }
        foreach($model in 'Traveler','TravelerWalk','TravelerHill'){
            $sources+=@("Assets/Moss/Models/$model.meshbin","Assets/Moss/Models/${model}Binding.bytes")
        }
    }
    $suffix=if($MotionOnly){'motion-inputs'}else{'inputs'}
    $sources | ForEach-Object {
        [pscustomobject]@{File=$_; SHA256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash}
    } | Export-Csv -LiteralPath "$dest/$suffix.csv" -Encoding UTF8
} finally {
    $env:MONO_PATH=$oldPath
    $env:OPENBLAS_NUM_THREADS=$oldThreads
    Pop-Location
}
