#requires -Version 5.1
# .\Tests\QuickLook.ps1 -Part Arms -Motion G -At 0,1.17,2.1 -Angles -37,-90
[CmdletBinding()]
param(
    [ValidateSet('Face','Arms','Body')][string]$Part='Face',
    [ValidateSet('Idle','G','M')][string]$Motion='Idle',
    [ValidateCount(1,6)][double[]]$At,
    [ValidateCount(1,6)][ValidateRange(-360,360)][double[]]$Angles=@(0,-37),
    [switch]$Garden,
    [string]$Editor='C:\Program Files\Unity\Hub\Editor\6000.7.0f1\Editor\Unity.exe'
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
if (!(Test-Path -LiteralPath $Editor -PathType Leaf)) {throw 'Specify the Unity editor path using -Editor.'}
if (Test-Path -LiteralPath "$root/Temp/UnityLockfile") {throw 'This project is open. No editor or preview was closed.'}
if (!$PSBoundParameters.ContainsKey('At')) {
    $At=switch($Motion){'G'{0,1.2,2.1,3.75,4.2} 'M'{1.92,3.55,5.93} default{0}}
}
function Format-ViewSamples([double[]]$Values){
    ($Values | ForEach-Object { $_.ToString('G9',[Globalization.CultureInfo]::InvariantCulture) }) -join ','
}
$tag='Quick-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$log="$root/Logs/$tag.log"
$image="$root/Proof/$tag/quick.png"
if (Test-Path -LiteralPath "$root/Proof/$tag") {throw 'Output already exists.'}
[void][IO.Directory]::CreateDirectory("$root/Logs")
$values=@{TAG=$tag;PART=$Part.Substring(0,1).ToUpperInvariant()+$Part.Substring(1).ToLowerInvariant()
          MOTION=$(if($Motion -eq 'Idle'){'Idle'}else{$Motion.ToUpperInvariant()})
          ANGLES=(Format-ViewSamples $Angles); AT=(Format-ViewSamples $At); GARDEN=[int]$Garden.IsPresent}
$previous=@{}
$timer=[Diagnostics.Stopwatch]::StartNew()
try{
    foreach($key in $values.Keys){
        $previous[$key]=[Environment]::GetEnvironmentVariable("MOSS_$key")
        [Environment]::SetEnvironmentVariable("MOSS_$key",[string]$values[$key])
    }
    $opts='-batchmode -quit -projectPath "{0}" -force-d3d11 -job-worker-count 4 -logFile "{1}" -executeMethod Plate.QuickLook' -f $root,$log
    $proc=Start-Process -FilePath $Editor -WorkingDirectory $root -WindowStyle Hidden -ArgumentList $opts -PassThru
}finally{
    foreach($key in $previous.Keys){ [Environment]::SetEnvironmentVariable("MOSS_$key",$previous[$key]) }
}
$proc.WaitForExit()
if ($proc.ExitCode -ne 0 -or !(Test-Path -LiteralPath $image -PathType Leaf)) {throw "Quick look failed. See $log"}
$values['ELAPSED_SECONDS']=[Math]::Round($timer.Elapsed.TotalSeconds,1)
$values | ConvertTo-Json | Set-Content -LiteralPath "$root/Proof/$tag/shot.json" -Encoding UTF8
Write-Output "$image ($($values.ELAPSED_SECONDS)s)"
