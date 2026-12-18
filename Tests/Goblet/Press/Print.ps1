param(
    [string]$UnityData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',
    [switch]$VerifyOnly
)
$ErrorActionPreference='Stop'
Push-Location (Resolve-Path (Join-Path $PSScriptRoot '../../..'))
try{
    $lib=Join-Path $UnityData 'MonoBleedingEdge/lib/mono/4.5'
    $runner=Join-Path $UnityData 'MonoBleedingEdge/bin/mono.exe'
    $managed=Join-Path $UnityData 'Managed/UnityEngine'
    $env:MONO_PATH=$managed
    $source=@('Assets/Moss/Reach/Descent.cs','Assets/Moss/Reach/FieldBook.cs','Assets/Moss/Reach/Wayfinder.cs')
    $source+=(Get-ChildItem -LiteralPath 'Art/Goblet/Press' -Filter '*.cs').FullName
    $source+=(Get-ChildItem -LiteralPath 'Tests/Goblet/Press' -Filter '*.cs').FullName
    $opts=@('/nologo','/langversion:preview','/optimize+','/nowarn:0436','/warnaserror+',
        "/reference:$managed/UnityEngine.CoreModule.dll","/reference:$managed/UnityEngine.ManagedKernelModule.dll",
        "/reference:$lib/Facades/netstandard.dll","/reference:$lib/System.Drawing.dll")
    $program=Join-Path $env:TEMP "FieldPress-$pid.exe"
    & $runner "$lib/csc.exe" @opts "/out:$program" @source
    if($LASTEXITCODE -ne 0){throw 'Press compile failed'}
    $flags=@()
    if($VerifyOnly){$flags+='--verify'}

    & $runner $program @flags
    if($LASTEXITCODE -ne 0){throw 'Press run failed'}
}finally{Pop-Location}
