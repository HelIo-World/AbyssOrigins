[CmdletBinding()]
param ([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
$previous=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $unity="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH="$unity;$PWD/Library/ScriptAssemblies"
    $out='Proof/LayersFlora/ColdCheck.exe'
    $src='Assets/Moss'
    $flags=@('/nologo','/warnaserror+','/nowarn:0436','/langversion:preview','/target:exe','/optimize+',"/out:$out",
           "/reference:$unity/UnityEngine.CoreModule.dll","/reference:$unity/UnityEngine.PhysicsModule.dll",
           "/reference:$unity/UnityEngine.ManagedKernelModule.dll",
           "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
           '/reference:Library/ScriptAssemblies/Assembly-CSharp.dll')
    . "$PSScriptRoot/Planted.ps1"
    & $mono $csc @flags "Proof/LayersFlora/Planted.cs" "$src/Reach/Descent.cs" "$src/Reach/Boughs.cs" "$src/LayersFlora/Editor/FrostLayout.cs" "Assets/Moss/Reach/DetailBlend.cs" "$src/LayersFlora/FrostGlen.cs" "$src/LayersFlora/FourthPlants.cs" Tests/LayersFlora/Banks.cs Tests/LayersFlora/ColdCheck.cs /main:ColdCheck
    if($LASTEXITCODE){throw 'Unable to compile trim probe'}
    & $mono $out | Tee-Object -FilePath 'Proof/LayersFlora/ColdCheck.txt'
    if($LASTEXITCODE){throw 'Trim audit failed.'}
} finally {
    $env:MONO_PATH=$previous
    Pop-Location
}