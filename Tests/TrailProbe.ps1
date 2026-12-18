#requires -Version 5.1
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
    $dest='Proof/TrailGround'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs')
    # Validate against the real Unity resource and array APIs before supplying
    # a file-backed equivalent for running the same sources outside the editor.
    & $mono $csc @compile /target:library "/out:$dest/TrailBuild.dll"
    if($LASTEXITCODE -ne 0){ throw 'Unity compilation failed.' }
    & $mono $csc @compile /unsafe /target:exe "/out:$dest/TrailProbe.exe" Tests/TrailProbe.cs
    if($LASTEXITCODE -ne 0){ throw 'Probe compilation failed.' }
    & $mono "$dest/TrailProbe.exe" | Tee-Object -FilePath "$dest/probe.txt"
    if($LASTEXITCODE -ne 0){ throw 'Trail assertions failed.' }
} finally {
    $env:MONO_PATH=$oldPath
    Pop-Location
}
