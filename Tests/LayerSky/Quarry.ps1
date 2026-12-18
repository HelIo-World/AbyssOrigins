#requires -Version 5.1
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference='Stop'
Push-Location (Join-Path $PSScriptRoot '../..')
$initial=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $dll="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$dll
    $dest='Proof/LayerSky'
    $code=@('Assets/Moss/Reach/DetailBlend.cs','Assets/Moss/LayerSky/FaultWall.cs','Assets/Moss/LayerSky/Editor/FaultCarving.cs','Assets/Moss/LayerSky/Editor/FaultRelief.cs','Tests/LayerSky/Quarry.cs')
    $code+='Assets/Moss/Reach/Descent.cs'
    $code+='Assets/Moss/Reach/LowerAbyss.cs'
    $code+='Assets/Moss/LayerSky/Editor/Lode.cs'
    $flags=@('/nologo','/langversion:preview','/optimize+','/warnaserror+',
        "/reference:$dll/UnityEngine.CoreModule.dll","/reference:$dll/UnityEngine.ManagedKernelModule.dll",
        "/reference:$dll/UnityEditor.CoreModule.dll","/reference:$dll/UnityEngine.JSONSerializeModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll")
    & $mono $csc @flags /target:exe "/out:$dest/Quarry.exe" @code
    if ($LASTEXITCODE -ne 0) {throw 'Quarry compilation failed.'}
    & $mono "$dest/Quarry.exe"
    if ($LASTEXITCODE -ne 0) {throw 'Quarry extraction failed.'}
} finally {
    $env:MONO_PATH=$initial
    Pop-Location
}
