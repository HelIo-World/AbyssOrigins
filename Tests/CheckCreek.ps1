#requires -Version 5.1
# Offline release check. Never sends input or captures the desktop.
[CmdletBinding()]
param()
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$root = [IO.Directory]::GetParent($PSScriptRoot).FullName
$exe = Join-Path $root 'Preview\Dawn.exe'
$dir = Join-Path $root 'Proof\PlayCreek'
$log = Join-Path $root ('Logs\Creek-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
if (Get-Process -Name Dawn -ErrorAction SilentlyContinue) { throw 'Dawn is in use.' }
$start = [datetime]::UtcNow
$opt = '-batchmode -force-d3d11 -creekProof -logFile "{0}"' -f $log
$proc = Start-Process -FilePath $exe -ArgumentList $opt -WorkingDirectory $root -WindowStyle Hidden -PassThru
$memory = [Collections.Generic.List[string]]::new()
$memory.Add('elapsed_ms,working_set_bytes,private_bytes')
Write-Host "Checking free movement. Log $log"
try {
    $clock = [Diagnostics.Stopwatch]::StartNew()
    [void]$proc.Handle
    while (-not $proc.WaitForExit(500)) {
        if ($clock.Elapsed.TotalSeconds -gt 245) { throw "Batch check timed out. See $log" }
        $proc.Refresh()
        if (-not $proc.HasExited) {
            try { $memory.Add(('{0},{1},{2}' -f $clock.ElapsedMilliseconds, $proc.WorkingSet64, $proc.PrivateMemorySize64)) }
            catch { if (-not $proc.HasExited) { throw } }
        }
    }
    $exitCode = $proc.ExitCode
} finally { $proc.Dispose() }
$lines = @(Get-Content -LiteralPath $log -Encoding UTF8)
$lines -cmatch '^ORIGIN creek ' | ForEach-Object { Write-Output $_ }
if ($exitCode -ne 0 -or -not ($lines -cmatch '^ORIGIN creek PASS / 2400 frames / 5 rooms / 41 joints / [0-9]+ checks / 0 errors$') -or
    @($lines -cmatch '^ORIGIN creek still ').Count -ne 6) { throw "Incomplete player proof, code $exitCode. See $log" }
foreach ($file in 'Run.txt','Frames.csv','stride-field.png','stride-studio.png','stride-returned.png','greeting-field.png','greeting-studio.png','greeting-returned.png') {
    $item = Get-Item -LiteralPath (Join-Path $dir $file)
    if ($item.Length -lt 128 -or $item.LastWriteTimeUtc -lt $start) { throw "Stale or corrupt output $file" }
}
$rows = @(Import-Csv -LiteralPath (Join-Path $dir 'Frames.csv') -Encoding UTF8)
if ($rows.Count -ne 2400) { throw "Unexpected row count $($rows.Count)" }
for ($i=0; $i -lt $rows.Count; $i++) {
    $row = $rows[$i]
    if ([int]$row.step -ne ($i%1200) -or [int]$row.frame -ne ([int]$rows[0].frame + $i) -or [int]$row.cycle -ne (1+[int]($i -ge 1200))) { throw "Sequence error at row $i" }
    if ($i -ge 1200) {
        $old = $rows[$i-1200]
        foreach ($name in 'x','y','z','yaw','speed','blush','margin') {
            if ($row.$name -cne $old.$name) { throw "Run mismatch $name at row $i" }
        }
    }
}
[IO.File]::WriteAllLines((Join-Path $dir 'Memory.csv'),$memory.ToArray())
[IO.File]::WriteAllLines((Join-Path $dir 'Verification.txt'),[string[]]($lines -cmatch '^ORIGIN creek '))
Write-Host "Checked both runs and all six views. Proof $dir"
