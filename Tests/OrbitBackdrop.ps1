#requires -Version 5.1
# Use the same generated vertices, camera controller and terrain without an editor process.
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
$oldPath=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/OrbitBackdrop'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+','/unsafe',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs','Tests/TrailProbe.cs',
        'Assets/Moss/OrbitRig.cs','Tests/OrbitPose.cs','Assets/Moss/Editor/OrbitSurvey.cs',
        'Assets/Moss/OrbitBackdropGrove.cs','Tests/OrbitBackdropProbe.cs')
    & $mono $csc @compile /main:OrbitBackdropProbe /target:exe "/out:$dest/Probe.exe"
    if($LASTEXITCODE -ne 0){ throw 'Orbit backdrop compilation failed.' }
    & $mono "$dest/Probe.exe" | Tee-Object -FilePath "$dest/summary.txt"
    if($LASTEXITCODE -ne 0){ throw 'Orbit backdrop failed.' }
    $files=@('Assets/Moss/OrbitBackdropGrove.cs','Assets/Moss/OrbitBackdrop.cs','Assets/Moss/Editor/OrbitBackdropReview.cs',
        'Assets/Moss/Editor/OrbitSurvey.cs','Assets/Resources/Trail.bytes','Assets/Moss/Models/Vale.meshbin',
        'Assets/Moss/Forest.shader','Assets/Moss/Shade.hlsl','Assets/Moss/TrailGround.cs',
        'Assets/Moss/OrbitRig.cs','Tests/OrbitPose.cs','Tests/OrbitBackdropProbe.cs','Tests/OrbitBackdrop.ps1',
        'Tests/OrbitBackdropImages.py')
    $files | ForEach-Object {
        [pscustomobject]@{File=$_; SHA256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash}
    } | Export-Csv -LiteralPath "$dest/inputs.csv" -Encoding UTF8
} finally {
    $env:MONO_PATH=$oldPath
    Pop-Location
}
