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
    $code=@('Assets/Moss/LayerSky/Hollow.cs','Assets/Moss/Reach/Descent.cs','Tests/LayerSky/Calcite.cs')
    $code+=(Get-ChildItem -LiteralPath 'Assets/Moss/LayerSky/Editor' -File -Filter 'Geode*.cs').FullName
    $flags=@('/nologo','/langversion:preview','/optimize+','/warnaserror+',
        "/reference:$dll/UnityEngine.CoreModule.dll","/reference:$dll/UnityEngine.ManagedKernelModule.dll",
        "/reference:$dll/UnityEditor.CoreModule.dll","/reference:$dll/UnityEngine.JSONSerializeModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll")
    & $mono $csc @flags /target:exe "/out:$dest/Calcite.exe" @code
    if ($LASTEXITCODE -ne 0) {throw 'Calcite compilation failed.'}
    & $mono "$dest/Calcite.exe"
    if ($LASTEXITCODE -ne 0) {throw 'Calcite extraction failed.'}
} finally {
    $env:MONO_PATH=$initial
    Pop-Location
}
