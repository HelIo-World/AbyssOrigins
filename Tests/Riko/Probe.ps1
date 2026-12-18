#requires -Version 5.1
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',
      [switch]$OnlyCompile)
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
$previous=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/Riko'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $flags=@('/nologo','/langversion:latest','/optimize+','/warnaserror+',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/PartyActor.cs','Assets/Moss/Riko/RikoMotion.cs','Assets/Moss/Riko/RikoStride.cs')
    & $mono $csc @flags /target:library "/out:$dest/Explorer.dll" "/reference:$engine/UnityEditor.CoreModule.dll" `
        "/reference:$engine/UnityEngine.JSONSerializeModule.dll" 'Assets/Moss/TravelerDetail.cs' `
        'Assets/Moss/Riko/RikoActor.cs' 'Assets/Moss/Riko/Editor/RikoBuild.cs'
    if($LASTEXITCODE -ne 0){ throw 'Unity assembly validation failed.' }
    Write-Host 'Riko source passed runtime and editor checks'
    if($OnlyCompile) { return }
    & $mono $csc @flags /target:exe "/out:$dest/Footfall.exe" Tests/Riko/Measure.cs
    if($LASTEXITCODE -ne 0){ throw 'Probe compilation failed.' }
    $rig=Get-Content -LiteralPath Art/Riko/Bind.json -Encoding UTF8 -Raw | ConvertFrom-Json
    $stream=[IO.BinaryWriter]::new([IO.File]::Create("$PWD/$dest/bind.bin"))
    try{
        foreach($j in $rig.bones){
            $stream.Write([int]$j.parent)
            foreach($x in $j.at){ $stream.Write([single]$x) }
        }
    }finally{ $stream.Dispose() }
    & $mono "$dest/Footfall.exe" | Tee-Object -FilePath "$dest/footfall.txt"
    if($LASTEXITCODE -ne 0){ throw 'Motion validation failed.' }
} finally {
    $env:MONO_PATH=$previous
    Pop-Location
}
