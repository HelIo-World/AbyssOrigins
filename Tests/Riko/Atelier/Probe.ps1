#requires -Version 5.1
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',
      [switch]$OnlyCompile,[switch]$Original)
$ErrorActionPreference='Stop'
Push-Location (Resolve-Path "$PSScriptRoot/../../..")
$previous=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/Riko/Atelier'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $flags=@('/nologo','/langversion:latest','/optimize+','/warnaserror+',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/PartyActor.cs','Tests/Riko/Atelier/RikoMotion.cs','Tests/Riko/Atelier/RikoStride.cs')
    if($Original) { $flags=$flags -replace 'Tests/Riko/Atelier/Riko','Assets/Moss/Riko/Riko' }
    & $mono $csc @flags /target:library "/out:$dest/Explorer.dll" "/reference:$engine/UnityEditor.CoreModule.dll" `
        "/reference:$engine/UnityEngine.JSONSerializeModule.dll" 'Assets/Moss/TravelerDetail.cs' `
        'Assets/Moss/Riko/RikoActor.cs' 'Assets/Moss/Riko/Editor/RikoBuild.cs'
    if($LASTEXITCODE -ne 0){ throw 'Unity assembly validation failed.' }
    Write-Host 'Riko source passed runtime and editor checks'
    if($OnlyCompile) { return }
    & $mono $csc @flags /target:exe "/out:$dest/Footfall.exe" Tests/Riko/Atelier/Measure.cs
    if($LASTEXITCODE -ne 0){ throw 'Probe compilation failed.' }
    & $mono "$dest/Footfall.exe" | Tee-Object -FilePath "$dest/footfall.txt"
    if($LASTEXITCODE -ne 0){ throw 'Motion validation failed.' }
} finally {
    $env:MONO_PATH=$previous
    Pop-Location
}