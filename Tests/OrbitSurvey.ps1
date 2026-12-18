#requires -Version 5.1
# Measure the same paths as OrbitAtlas using the stored mesh BVH, without a Unity process.
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',
      [ValidatePattern('^Ramble[a-zA-Z0-9_-]*$')][string]$Ramble,
      [string]$Python='python')
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
$oldPath=$env:MONO_PATH
try {
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH=$engine
    $dest='Proof/OrbitSurvey'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    function Write-OrbitInputs([string]$name,[string[]]$files){
        $files | ForEach-Object {
            [pscustomobject]@{File=$_; SHA256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash}
        } | Export-Csv -LiteralPath "$dest/$name.csv" -Encoding UTF8
    }
    # TrailProbe supplies the project's file-backed adapter for Resources and NativeArray.
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+','/unsafe',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs','Tests/TrailProbe.cs')
    if($Ramble){
        & $mono $csc @compile /main:OrbitPose /target:exe "/out:$dest/OrbitPose.exe" Assets/Moss/OrbitRig.cs Tests/OrbitPose.cs
        if($LASTEXITCODE -ne 0){ throw 'Orbit pose compilation failed.' }
        & $mono "$dest/OrbitPose.exe" $Ramble
        if($LASTEXITCODE -ne 0){ throw 'Orbit lens recording failed.' }
        $threads=$env:OPENBLAS_NUM_THREADS
        try {
            $env:OPENBLAS_NUM_THREADS='1'
            if(!(Test-Path -LiteralPath $Python)){ $Python='python' }
            & $Python -X utf8 -B Tests/OrbitPose.py $Ramble
            if($LASTEXITCODE -ne 0){ throw 'Orbit viewport check failed.' }
        } finally { $env:OPENBLAS_NUM_THREADS=$threads }
        $sources=@("Proof/$Ramble/ramble.csv","Proof/$Ramble/ramble-poses.bin",
            'Assets/Resources/Trail.bytes','Assets/Moss/TrailGround.cs','Assets/Moss/OrbitRig.cs',
            'Tests/TrailProbe.cs','Tests/OrbitPose.cs','Tests/OrbitPose.py','Art/ArmCheck.py')
        foreach($mesh in @('Traveler','TravelerWalk','TravelerHill')){
            $sources+=@("Assets/Moss/Models/$mesh.meshbin","Assets/Moss/Models/${mesh}Binding.bytes")
        }
        Write-OrbitInputs "$Ramble-inputs" $sources
        return
    }
    $compile+=@('Assets/Moss/Editor/OrbitSurvey.cs','Tests/OrbitCoverage.cs')
    & $mono $csc @compile /main:OrbitCoverage /target:exe "/out:$dest/OrbitCoverage.exe"
    if($LASTEXITCODE -ne 0){ throw 'Orbit survey compilation failed.' }
    & $mono "$dest/OrbitCoverage.exe" | Tee-Object -FilePath "$dest/summary.txt"
    if($LASTEXITCODE -ne 0){ throw 'Orbit survey failed.' }
    $inputs=@('Assets/Resources/Trail.bytes','Assets/Moss/Models/Vale.meshbin',
        'Assets/Moss/Models/Brook.meshbin','Assets/Moss/Scenes/Dawn.unity','Assets/Moss/TrailGround.cs',
        'Assets/Moss/Editor/OrbitSurvey.cs','Tests/OrbitCoverage.cs')
    $scene=Get-Content -LiteralPath 'Assets/Moss/Scenes/Dawn.unity' -Raw
    foreach($bed in [regex]::Matches($scene,'(?m)^  - title: (\w+)\r?\n    swath:')){
        $inputs+='Assets/Moss/Models/'+$bed.Groups[1].Value+'.bytes'
    }
    Write-OrbitInputs 'inputs' $inputs
} finally {
    $env:MONO_PATH=$oldPath
    Pop-Location
}
