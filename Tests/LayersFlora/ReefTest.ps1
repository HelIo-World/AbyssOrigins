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
    $out='Proof/LayersFlora/ReefTest.dll'
    $src='Assets/Moss'
    $flags=@('/nologo','/warnaserror+','/nowarn:0436','/langversion:preview','/target:library','/optimize+',"/out:$out",
           "/reference:$unity/UnityEngine.CoreModule.dll","/reference:$unity/UnityEngine.PhysicsModule.dll",
           "/reference:$unity/UnityEngine.ManagedKernelModule.dll",
           "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
           '/reference:Library/ScriptAssemblies/Assembly-CSharp.dll',
            '/reference:Library/ScriptAssemblies/Assembly-CSharp-Editor.dll',
            "/reference:$unity/UnityEditor.CoreModule.dll",
            "/reference:$unity/UnityEngine.JSONSerializeModule.dll")
    & $mono $csc @flags "$src/Reach/Ornaments.cs" "$src/LayersFlora/Editor/FrostLayout.cs" "$src/LayersFlora/Editor/LayersFloraBuild.cs" "$src/LayersFlora/Editor/FrostLook.cs" "Assets/Moss/Reach/DetailBlend.cs" "$src/LayersFlora/FrostGlen.cs" "$src/LayersFlora/FourthPlants.cs" "$src/LayersFlora/LayersFlora.cs" "$src/LayersFlora/Kazura.cs" "$src/LayersFlora/FourthBeds.cs" "$src/LayersFlora/Windward.cs" "$src/LayersFlora/FourthFlight.cs"
    if($LASTEXITCODE){throw 'Unable to compile trim probe'}
} finally {
    $env:MONO_PATH=$previous
    Pop-Location
}