# Offline test of interrupted waves with the current gameplay motor.
[CmdletBinding()]
param ([int]$Interval=1,[switch]$OneLevel,[switch]$SkipProbe,
        [string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
$previous=$env:MONO_PATH
try{
    if (-not $SkipProbe) { & ./Tests/Riko/Probe.ps1 -EditorData $EditorData | Out-Null }
    & ./Tests/Riko/BuildContinuity.ps1
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/Riko'
    $flags=@('/nologo','/langversion:latest','/optimize+','/warnaserror+',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/PartyActor.cs','Assets/Moss/Riko/RikoMotion.cs','Assets/Moss/Riko/RikoStride.cs',
        'Assets/Moss/TrailMotor.cs','Tests/Riko/Breakaway.cs')
    # Compile AdvanceGreeting directly. Its only dependency on the other
    # member of the party is the duration declared in QuietPaws.
    $parts=(Get-Content 'Assets/Moss/RambleGreeting.cs' -Raw) -split 'public sealed partial class Wayfarer'
    $duration=(Get-Content 'Assets/Moss/QuietPaws.cs' | Select-String 'public const float GestureDuration=').Line
    if($parts.Count -ne 2 -or -not $duration){throw "Greeting clock moved. Review the test adapter."}
    $path="$PWD/$dest/Clock.cs"
    [IO.File]::WriteAllText($path,($parts[0]+"public static class Wayfarer { "+$duration+" }"))
    & $mono $csc @flags /target:exe "/out:$dest/Breakaway.exe" $path
    if($LASTEXITCODE -ne 0){ throw 'Test adapter failed to compile.' }
    & $mono "$dest/Breakaway.exe" | Tee-Object -FilePath "$dest/releases.txt"
    if($LASTEXITCODE -ne 0){ throw 'Interrupted greeting failed.' }
    $errors=0
    foreach($l in @('Close','Walk','Hill')) {
        foreach($s in @('078','1')) {
            & ./Proof/Riko/Continuity.exe $Interval $l exits $s | Tee-Object -FilePath "Proof/Riko/exit_${l}_$s.txt"
            if ($LASTEXITCODE) { $errors++ }
            if ($OneLevel) { break }
        }
        if ($OneLevel) { break }
    }
    if($errors){throw "Interrupted geometry failed on $errors presets. See Proof/Riko/interrupt*.tsv"}
} finally {
    $env:MONO_PATH=$previous
    Pop-Location
}
