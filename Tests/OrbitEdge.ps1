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
    $dest='Proof/OrbitEdge'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $compile=@('/nologo','/langversion:latest','/optimize+','/warnaserror+','/unsafe',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        'Assets/Moss/TrailGround.cs','Assets/Moss/TrailMotor.cs')
    & $mono $csc @compile /target:library "/out:$dest/TrailBuild.dll"
    if($LASTEXITCODE -ne 0){throw 'Motor build failed.'}
    # Same TrailProbe tests and seed. Only redirect the CSV output so that we
    # can compare all three files with the original checked-in results.
    $probe=Get-Content -LiteralPath Tests/TrailProbe.cs -Encoding utf8 -Raw
    if(!$probe.Contains('Proof/TrailGround/')){throw 'TrailProbe output path changed'}
    $probe.Replace('Proof/TrailGround/','Proof/OrbitEdge/') | Set-Content -LiteralPath "$dest/Redirected.cs" -Encoding utf8
    & $mono $csc @compile /target:exe "/out:$dest/Trail.exe" "$dest/Redirected.cs"
    if($LASTEXITCODE -ne 0){throw 'TrailProbe build failed.'}
    & $mono "$dest/Trail.exe" | Tee-Object -FilePath "$dest/probe.txt"
    if($LASTEXITCODE -ne 0){throw 'TrailProbe assertions failed.'}
    foreach($file in 'routes.csv','movement.csv','casts.csv'){
        if((Get-FileHash -LiteralPath "$dest/$file").Hash -ne (Get-FileHash -LiteralPath "Proof/TrailGround/$file").Hash){
            throw "Trail regression in $file"
        }
    }
    & $mono $csc @compile /target:exe /main:OrbitEdge "/out:$dest/Edge.exe" Tests/TrailProbe.cs Tests/OrbitEdgeTake.cs Tests/OrbitEdge.cs Tests/OrbitEdgePose.cs
    if($LASTEXITCODE -ne 0){throw 'Contact test build failed.'}
    & $mono "$dest/Edge.exe" | Tee-Object -FilePath "$dest/summary.txt"
    if($LASTEXITCODE -ne 0){throw 'Contact assertions failed.'}
    $changes=Compare-Object -ReferenceObject (Get-Content Tests/OrbitEdgeMotion.csv) -DifferenceObject (Get-Content "$dest/after-poses.csv")
    if($changes){
        $changes | Format-Table -AutoSize
        throw 'Changed Ramble inputs. Review affected courses in Unity.'
    }
    $files=@('Assets/Moss/TrailMotor.cs','Assets/Moss/TrailGround.cs','Assets/Resources/Trail.bytes',
        'Tests/OrbitEdge.cs','Tests/OrbitEdgePose.cs','Tests/OrbitEdgeTake.cs','Tests/OrbitEdgeMotion.csv',
        'Tests/TrailProbe.cs','Proof/TrailGround/routes.csv',"$dest/routes.csv",'Proof/TrailGround/movement.csv',
        "$dest/movement.csv",'Proof/TrailGround/casts.csv',"$dest/casts.csv","$dest/after-poses.csv")
    $files | ForEach-Object {
        [pscustomobject]@{File=$_; SHA256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash}
    } | Export-Csv -LiteralPath "$dest/inputs.csv" -Encoding UTF8
    Write-Output 'Trail CSVs and all Ramble input checksums match.'
} finally {
    $env:MONO_PATH=$oldPath
    Pop-Location
}
