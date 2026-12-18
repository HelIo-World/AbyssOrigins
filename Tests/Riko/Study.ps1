# Rehearse the actual gameplay solver, material readback and continuity tests.
[CmdletBinding()]
param ([string]$Blender='blender',
       [int]$Interval=1,[switch]$PosesOnly)
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
try{
    & ./Tests/Riko/Tools.ps1
    & ./Tests/Riko/Probe.ps1
    $blenderOptions=@('--background','--factory-startup','--disable-autoexec','-t','3','--python-exit-code','1')
    & $Blender @blenderOptions --python Tests/Riko/Inspect.py -- --photos
    if($LASTEXITCODE){throw 'Pose inspection failed'}
    if(-not $PosesOnly) {
        & $Blender @blenderOptions --python Tests/Riko/Roundtrip.py
        if($LASTEXITCODE){throw 'Master round-trip failed'}
        & $Blender @blenderOptions --python Tests/Riko/ReadStyle.py
        if($LASTEXITCODE){throw 'Material readback failed'}
        & ./Tests/Riko/BuildContinuity.ps1
        & ./Tests/Riko/Check.ps1 -Interval $Interval -SkipCompile
    }
} finally { Pop-Location }
