# Run from the project root.
$ErrorActionPreference = 'Stop'
Push-Location Proof/Riko
try {
    & cmd.exe /d /c 'cl /nologo /std:c++17 /EHsc /LD /O2 ../../Tests/Riko/Raster.cpp /link /OUT:Raster.dll'
    if ($LASTEXITCODE -ne 0) {throw "Offline inspector build failed"}
} finally { Pop-Location }