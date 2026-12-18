$ErrorActionPreference='Stop'
$homeDir='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data'
$managed="$homeDir/Managed/UnityEngine"
$env:MONO_PATH="$managed;$PWD/Library/ScriptAssemblies"
$mono="$homeDir/MonoBleedingEdge/bin/mono.exe"
$csc="$homeDir/MonoBleedingEdge/lib/mono/4.5/csc.exe"
$flags=@('/nologo','/define:UNITY_5_3_OR_NEWER;TERRACE_OFFLINE','/warnaserror+','/nowarn:0436','/langversion:preview','/optimize+',"/reference:$managed/UnityEngine.CoreModule.dll","/reference:$managed/UnityEngine.PhysicsModule.dll","/reference:$managed/UnityEngine.ManagedKernelModule.dll","/reference:$managed/UnityEditor.CoreModule.dll","/reference:$homeDir/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",'/reference:Library/ScriptAssemblies/Assembly-CSharp.dll')
$files=@('Assets/Moss/Reach/Descent.cs','Assets/Moss/Reach/TerracesShape.cs','Assets/Moss/Reach/TerracesLoader.cs','Assets/Moss/Reach/Terraces.cs','Tests/Reach/StreamTrail.cs')
$target='/target:exe'
$out=Join-Path $env:TEMP "TerraceStream-$pid.exe"
& $mono $csc @flags $target "/out:$out" @files
if($LASTEXITCODE){throw 'Compile failed'}
& $mono $out @args
if($LASTEXITCODE){throw 'Terrain check failed'}

