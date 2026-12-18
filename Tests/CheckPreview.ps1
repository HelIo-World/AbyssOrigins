#requires -Version 5.1
<#
在工程根目录运行 .\Tests\CheckPreview.ps1，追加 -WithTiming 可复测性能。
使用现有 Windows 包和本机 D3D11 显卡。每项独立运行，前一项通过后才继续。
#>
[CmdletBinding()]
param([switch]$WithTiming)

Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$root = [System.IO.Directory]::GetParent($PSScriptRoot).FullName
$player = Join-Path $root 'Preview\Dawn.exe'
$bench = Join-Path $root 'Proof\Bench'
$logs = Join-Path $root ('Logs\CheckPreview-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))

function Test-DawnClosed {
    if (Get-Process -Name Dawn -ErrorAction SilentlyContinue) {
        throw '已有 Dawn 进程，本次检查已停止。请在预览退出后再复测。'
    }
}

function Test-DawnProof([string[]]$Lines) {
    if ($Lines -cnotcontains 'ORIGIN finished checks / 0 errors' -or
        $Lines -cnotcontains 'ORIGIN playback 128 checks / 41 joints / Dawn-Study-Dawn' -or
        -not ($Lines -cmatch '^ORIGIN player .+ Direct3D11 True$')) {
        throw '缺少 D3D11 批处理标记、128 项播放检查或零错误完成标记。'
    }
    if ($Lines -cnotcontains 'ORIGIN gesture 40 checks / 41 joints / Dawn-Study-Dawn') {
        throw '缺少 G 键收爪动作、红晕与跨场景切换的 40 项检查。'
    }
    $loads = @($Lines -cmatch '^ORIGIN switch ')
    if ($loads.Count -ne 7) { throw "场景载入次数应为 7，实际为 $($loads.Count)。" }
    for ($i = 0; $i -lt $loads.Count; $i++) {
        $room = if ($i % 2 -eq 0) { 'Dawn / 22' } else { 'Study / 10' }
        if ($loads[$i] -cnotmatch "^ORIGIN switch $i / $room / [1-9][0-9]*$") {
            throw "场景载入顺序或机位错误。$($loads[$i])"
        }
    }
    $hdr = @($Lines -cmatch '^ORIGIN hdr ')
    if ($hdr.Count -ne 52) { throw "HDR 记录应为 52 行，实际为 $($hdr.Count)。" }
    foreach ($room in 'dawn', 'study') {
        if (@($hdr -cmatch "^ORIGIN hdr gesture-$room 1424x750 ").Count -ne 1) {
            throw "缺少或重复记录了 $room 的收爪动作画面。"
        }
    }
    foreach ($entry in $hdr) {
        if ($entry -cnotmatch ' \d+x\d+ B10G11R11_UFloatPack32 x4 peak \d+([.,]\d+)? bad 0 white \d+$') {
            throw "HDR 记录异常。$entry"
        }
    }
    Write-Host '通过 7 次载入、52 次压缩 HDR、128 项播放检查和 40 项收爪动作检查。'
}

function Test-DawnTiming([string]$Name, [string[]]$Lines, [datetime]$Since) {
    if ($Name -eq 'bench') {
        $files = 'Run.txt', 'Routes.csv', 'Blocks.csv'
        $signal = 'ORIGIN bench exit 0 / write report'
    } else {
        $files = 'Loop.txt', 'Intervals.csv', 'Playback.csv'
        $signal = 'ORIGIN loop exit 0'
    }
    if ($Lines -cnotcontains $signal) { throw "缺少完成标记 $signal" }
    foreach ($file in $files) {
        $item = Get-Item -LiteralPath (Join-Path $bench $file)
        if ($item.LastWriteTimeUtc -lt $Since -or $item.Length -eq 0) { throw "$file 没有在本轮更新。" }
    }
    $status = Get-Content -LiteralPath (Join-Path $bench $files[0]) -Encoding UTF8 -TotalCount 1
    if ($status -cne 'COMPLETE') { throw "$($files[0]) 未标记完成。" }
    $summary = @(Import-Csv -LiteralPath (Join-Path $bench $files[1]) -Encoding UTF8)
    $rows = @(Import-Csv -LiteralPath (Join-Path $bench $files[2]) -Encoding UTF8)
    if ($Name -eq 'bench') {
        if ($summary.Count -ne 2 -or $rows.Count -ne 54) { throw 'Routes.csv 应有 2 行数据，Blocks.csv 应有 54 行数据。' }
        $cursor = 0
        foreach ($route in 'M', 'C') {
            $n = if ($route -eq 'M') { 18 } else { 36 }
            $match = @($summary | Where-Object { $_.route -ceq $route })
            if ($match.Count -ne 1 -or [int]$match[0].blocks -ne $n -or [int]$match[0].renders -ne 8 * $n -or
                -not ($Lines -cmatch "^ORIGIN bench $route / $n blocks x 8 renders / ")) {
                throw "$route 的分块汇总或计时日志不完整。"
            }
            for ($i = 0; $i -lt $n; $i++) {
                $row = $rows[$cursor++]
                if ($row.route -cne $route -or [int]$row.block -ne $i -or [int]$row.renders -ne 8) {
                    throw "Blocks.csv 的 $route 分块 $i 异常。"
                }
            }
        }
        Write-Host '批量计时通过，共 54 个分块、432 次渲染。'
        return
    }

    # 每段实际帧数随机器和调度变化，按日志、汇总和逐帧明细交叉核对。
    if ($summary.Count -ne 4 -or $rows.Count -eq 0) { throw 'Intervals.csv 或 Playback.csv 不完整。' }
    $first = [int]$rows[0].frame
    $cursor = 0
    $index = 0
    foreach ($route in 'M1', 'C1', 'M2', 'C2') {
        $part = $summary[$index++]
        $n = [int]$part.frames
        if ($part.route -cne $route -or $n -lt 140 -or $cursor + $n -gt $rows.Count -or
            -not ($Lines -cmatch "^ORIGIN loop $route / $n frames / ")) {
            throw "$route 的播放汇总、日志或帧数不一致。"
        }
        for ($i = 0; $i -lt $n; $i++) {
            if ($rows[$cursor].route -cne $route -or [int]$rows[$cursor].frame -ne $first + $cursor) {
                throw "Playback.csv 在 $route 的第 $i 帧不连续。"
            }
            $cursor++
        }
    }
    if ($cursor -ne $rows.Count) { throw 'Playback.csv 含有未归入四段播放的记录。' }
    Write-Host "两轮连续播放通过，共 $cursor 帧。"
}

function Invoke-DawnCheck([string]$Name, [string]$Flag, [int]$TimeoutSeconds) {
    $log = Join-Path $logs ($Name + '.log')
    # Windows PowerShell 会拼接 ArgumentList，保留日志路径外层的双引号。
    $arguments = '-batchmode -force-d3d11 {0} -logFile "{1}"' -f $Flag, $log
    Write-Host "运行 $Flag，日志写入 $log"
    Test-DawnClosed
    $start = [datetime]::UtcNow
    $process = Start-Process -FilePath $player -WorkingDirectory $root -WindowStyle Hidden -ArgumentList $arguments -PassThru
    try {
        [void]$process.Handle
        $timer = [System.Diagnostics.Stopwatch]::StartNew()
        $capture = $WithTiming -and $Name -eq 'loop'
        if ($capture) {
            $memory = [System.Collections.Generic.List[string]]::new()
            $memory.Add('elapsed_ms,working_set_bytes,private_bytes')
        }
        while (-not $process.WaitForExit(1000)) {
            if ($timer.Elapsed.TotalSeconds -gt $TimeoutSeconds) {
                throw "$Flag 超时。脚本已停止等待，未终止 Dawn 进程 $($process.Id)。"
            }
            if ($capture) {
                try {
                    $process.Refresh()
                    $memory.Add(('{0},{1},{2}' -f $timer.ElapsedMilliseconds, $process.WorkingSet64, $process.PrivateMemorySize64))
                } catch {
                    if (-not $process.HasExited) { throw }
                }
            }
        }
        if ($process.ExitCode -ne 0) { throw "$Flag 退出码为 $($process.ExitCode)。请检查 $log" }
    } finally {
        $process.Dispose()
    }
    $lines = @(Get-Content -LiteralPath $log -Encoding UTF8)
    if ($lines -cmatch '^ORIGIN .*failed|^ORIGIN batch timed out') { throw "程序报告失败。请检查 $log" }
    if ($Name -eq 'player') {
        Test-DawnProof $lines
    } else {
        Test-DawnTiming $Name $lines $start
    }
    if ($capture) {
        if ($memory.Count -lt 2) { throw '未取得连续播放进程的内存读数。' }
        [System.IO.File]::WriteAllLines((Join-Path $bench 'Memory.csv'), $memory.ToArray())
        Write-Host "已记录 $($memory.Count - 1) 组进程工作集和私有字节。"
    }
}

Test-DawnClosed
if (-not (Test-Path -LiteralPath $player -PathType Leaf)) { throw "找不到 Windows 预览包 $player" }
Write-Warning '即将重拍并覆盖 Proof/Player 中的同名图片。'
if ($WithTiming) { Write-Warning '计时复测将覆盖 Proof/Bench 中的同名报告和 Memory.csv。' }
[void][System.IO.Directory]::CreateDirectory($logs)
Invoke-DawnCheck 'player' '-dawnProof' 240
if ($WithTiming) {
    Invoke-DawnCheck 'bench' '-dawnBench' 130
    Invoke-DawnCheck 'loop' '-dawnLoop' 190
}
Write-Host "复测通过。日志目录为 $logs"
