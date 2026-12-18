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
    $code=(Get-ChildItem -LiteralPath 'Assets/Moss/LayerSky' -Recurse -Filter '*.cs').FullName
    $code+='Assets/Moss/Reach/Descent.cs'
    $code+='Assets/Moss/Reach/LowerAbyss.cs'
    $code+='Assets/Moss/Reach/DetailBlend.cs'
    $flags=@('/nologo','/langversion:preview','/optimize+','/warnaserror+',
        "/reference:$dll/UnityEngine.CoreModule.dll","/reference:$dll/UnityEngine.ManagedKernelModule.dll",
        "/reference:$dll/UnityEditor.CoreModule.dll","/reference:$dll/UnityEngine.JSONSerializeModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll")
    $look=$code | Where-Object { $_ -like '*Look.cs' }
    $code=$code | Where-Object { $_ -notlike '*Look.cs' }
    & $mono $csc @flags /target:library "/out:$dest/LayerSky.dll" @code
    if ($LASTEXITCODE -ne 0) {throw "LayerSky C# compile failed"}
    if ($look -and (Test-Path 'Library/ScriptAssemblies/Assembly-CSharp-Editor.dll')) {
        $flags+=@('/nowarn:0436','/reference:Library/ScriptAssemblies/Assembly-CSharp.dll','/reference:Library/ScriptAssemblies/Assembly-CSharp-Editor.dll')
        & $mono $csc @flags /target:library "/out:$dest/WithLook.dll" @code $look 'Assets/Moss/LayersFlora/GobletForest.cs' 'Assets/Moss/LayersFlora/FourthPlants.cs' 'Assets/Moss/Reach/Boughs.cs'
        if ($LASTEXITCODE -ne 0) {throw 'LayerSkyBuild.Look failed'}
    }
    Write-Output "LayerSky C# compiled"
}
finally {
    $env:MONO_PATH=$initial
    Pop-Location
}
