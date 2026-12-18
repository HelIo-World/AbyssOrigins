#requires -Version 5.1
param([string]$EditorData = 'C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data')
$ErrorActionPreference = 'Stop'
$root = (Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.FullName
$engine = Join-Path $EditorData 'Managed/UnityEngine'
$mono = Join-Path $EditorData 'MonoBleedingEdge'
$runtime = Join-Path $mono 'bin/mono.exe'
$compiler = Join-Path $mono 'lib/mono/4.5/csc.exe'
$sources = @(
    (Join-Path $root 'Assets/Moss/Reach/Descent.cs')
    (Join-Path $root 'Assets/Moss/TrailMotor.cs')
    (Join-Path $PSScriptRoot 'SourceCheck.cs')
)
$refs = @(
    "/reference:$engine/UnityEngine.CoreModule.dll"
    "/reference:$engine/UnityEngine.ManagedKernelModule.dll"
    "/reference:$mono/lib/mono/4.5/Facades/netstandard.dll"
)
$exe = Join-Path ([IO.Path]::GetTempPath()) ("AbyssCheck-" + [guid]::NewGuid() + ".exe")
$previous = $env:MONO_PATH
try {
    $env:MONO_PATH = $engine
    & $runtime $compiler /nologo /langversion:preview /target:exe "/out:$exe" @refs @sources
    if ($LASTEXITCODE) { throw 'Compilation failed' }
    & $runtime $exe
    if ($LASTEXITCODE) { throw 'Source check failed' }
} finally {
    $env:MONO_PATH = $previous
    if (Test-Path -LiteralPath $exe) { Remove-Item -LiteralPath $exe -Force }
}
