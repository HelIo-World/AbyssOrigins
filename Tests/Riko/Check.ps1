param ([int]$Interval=1,[switch]$SkipCompile)
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
try {
    if (-not $SkipCompile) {
        & ./Tests/Riko/BuildContinuity.ps1
        & ./Tests/Riko/Probe.ps1 | Out-Null
    }
    $errors=0
    foreach($l in @('Close','Walk','Hill')) {
        foreach($s in @('1','078')) {
            $list='idle greet walk run slope bank turn'
            & ./Proof/Riko/Continuity.exe $Interval $l $list $s | Tee-Object -FilePath "Proof/Riko/contact_${l}_$s.txt"
            if ($LASTEXITCODE) { $errors++ }
        }
    }
    if($errors){throw "Geometry sweep failed on $errors presets. See Proof/Riko/misses*.tsv"}
} finally { Pop-Location }