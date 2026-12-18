#requires -Version 5.1
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',[switch]$Shaft)
$ErrorActionPreference='Stop'
Push-Location (Join-Path $PSScriptRoot '../..')
$initial=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $dll="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$dll
    $dest='Proof/Reg'
    $source='Assets/Moss/Reg'
    $flags=@('/nologo','/langversion:latest','/optimize+','/warnaserror+',
        "/reference:$dll/UnityEngine.CoreModule.dll","/reference:$dll/UnityEngine.ManagedKernelModule.dll",
        "/reference:$dll/UnityEditor.CoreModule.dll","/reference:$dll/UnityEngine.JSONSerializeModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TravelerDetail.cs','Assets/Moss/PartyActor.cs',"$source/RegMotion.cs",
        "$source/RegActor.cs","$source/Editor/RegBuild.cs")
    $task=if ($Shaft) {'Shaft'}else{'Track'}
    if ($Shaft){$flags+=@('/langversion:preview','Assets/Moss/Reach/Descent.cs')}
    & $mono $csc @flags /target:exe "/out:$dest/Reg$task.exe" "Tests/Reg/$task.cs"
    if ($LASTEXITCODE -ne 0){throw 'Reg compilation failed.'}
    $record=Get-Content -LiteralPath Art/Reg/Bind.json -Raw -Encoding utf8 | ConvertFrom-Json
    $data=New-Object IO.BinaryWriter([IO.File]::Open("$PWD/$dest/joints.bin",[IO.FileMode]::Create))
    try {
        foreach($j in $record.joints) {
            foreach($v in $j.at){$data.Write([single]$v)}
            $data.Write([int]$j.parent)
        }
    }finally{$data.Dispose()}
    & $mono "$dest/Reg$task.exe"
    if ($LASTEXITCODE -ne 0){throw 'Pose validation failed.'}
} finally {
    $env:MONO_PATH=$initial
    Pop-Location
}
