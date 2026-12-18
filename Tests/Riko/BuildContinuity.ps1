$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
try {
    Set-Location Proof/Riko
    & cmd.exe /d /c 'cl /nologo /std:c++17 /EHsc /O2 /fp:fast ../../Tests/Riko/Continuity.cpp /link /OUT:Continuity.exe'
    if ($LASTEXITCODE -ne 0) {throw 'Offline geometry check compilation failed'}
} finally { Pop-Location }