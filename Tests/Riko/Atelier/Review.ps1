[CmdletBinding()]
param([int]$Interval=1, [string[]]$Levels=@('Close','Walk','Hill'), [string[]]$Sizes=@('1','078'), [string]$Run='Live')
$ErrorActionPreference='Stop'
Push-Location (Resolve-Path "$PSScriptRoot/../../..")
try {
    $dest='Proof/Riko/Atelier'
    $before=(Get-FileHash -Algorithm SHA256 -LiteralPath Art/Riko/Riko.blend).Hash.ToLowerInvariant()
    $binding=Get-Content -LiteralPath Art/Riko/Bind.json -Raw | ConvertFrom-Json
    if ($binding.master -ne $before) { throw 'Check the installed bind first.' }
    $errors=0
    $total=0
    $msg=@()
    foreach($level in $Levels){
        foreach($size in $Sizes){
            foreach($group in 'idle greet walk run slope bank turn','exits'){
                $key=if ($group -eq 'exits'){'pause'}else{'motion'}
                $log="$dest/${Run}_${level}_${size}_${key}.txt"
                & "$dest/Continuity.exe" $Interval $level $group $size | Out-File -FilePath $log -Encoding utf8
                $failed=$LASTEXITCODE -ne 0
                if ($failed) {$errors++}
                $text=Get-Content -LiteralPath $log
                $found=$text | Select-String -Pattern '^scanned (\d+) frames'
                if ($found) { $total+=[int]$found.Matches[0].Groups[1].Value }
                $line="$Run $level $size $key "+$found+" failed="+$failed
                $msg+=$line
                Write-Output $line
            }
        }
    }
    $msg+="Total $total poses. Failed $errors items."
    $after=(Get-FileHash -Algorithm SHA256 -LiteralPath Art/Riko/Riko.blend).Hash.ToLowerInvariant()
    if ($before -ne $after) { throw 'Model changed during the proof run.' }
    $msg | Set-Content -Encoding utf8 -LiteralPath "$dest/${Run}Report.txt"
    if($errors -gt 0) {throw 'Open Atelier *.tsv to see the failed poses.'}
} finally {Pop-Location}