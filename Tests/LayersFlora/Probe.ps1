#requires -Version 5.1
[CmdletBinding()]
param([string]$EditorData='C:/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Data',[switch]$OnlyCSharp,[switch]$Render,[switch]$Gallery,[switch]$Cascade,[switch]$Frost)
$ErrorActionPreference='Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
$previous=$env:MONO_PATH
try{
    $mono="$EditorData/MonoBleedingEdge/bin/mono.exe"
    $csc="$EditorData/MonoBleedingEdge/lib/mono/4.5/csc.exe"
    $engine="$EditorData/Managed/UnityEngine"
    $env:MONO_PATH="$engine;$PWD/Library/ScriptAssemblies"
    $dest='Proof/LayersFlora'
    [void][IO.Directory]::CreateDirectory("$PWD/$dest")
    $src='Assets/Moss/LayersFlora'
    $flags=@('/nologo','/langversion:preview','/optimize+','/warnaserror+',
        "/reference:$engine/UnityEngine.CoreModule.dll","/reference:$engine/UnityEngine.ManagedKernelModule.dll",
        "/reference:$EditorData/MonoBleedingEdge/lib/mono/4.5/Facades/netstandard.dll",
        '/nowarn:0436',"/reference:$engine/UnityEngine.PhysicsModule.dll",'/reference:Library/ScriptAssemblies/Assembly-CSharp.dll',
        'Assets/Moss/Reach/FourthGround.cs','Assets/Moss/Reach/Descent.cs','Assets/Moss/Reach/Boughs.cs',
        'Assets/Moss/Reach/IFourthSoil.cs',"$src/FourthBeds.cs","$src/FourthFlight.cs")
    . "$PSScriptRoot/Planted.ps1"
    & $mono $csc @flags /target:library "$dest/Planted.cs" "/out:$dest/Greenhouse.dll" "/reference:$engine/UnityEditor.CoreModule.dll" "/reference:$engine/UnityEngine.JSONSerializeModule.dll" "$src/Editor/LayersFloraBuild.cs" "$src/FourthPlants.cs" "$src/LayersFlora.cs" "$src/LeafShade.cs" "$src/Kazura.cs" "$src/Windward.cs" "Assets/Moss/Reach/DetailBlend.cs" "$src/FrostGlen.cs" "$src/Editor/FrostLayout.cs"
    if($LASTEXITCODE){throw 'Unity classes failed.'}
    & $mono $csc @flags /target:exe "/out:$dest/Plots.exe" Tests/LayersFlora/Plots.cs
    if($LASTEXITCODE){throw 'Ground cache test compilation failed.'}
    & $mono "$dest/Plots.exe" | Tee-Object -FilePath "$dest/plots.txt"
    if($LASTEXITCODE){throw 'Ground cache test failed.'}
    & $mono $csc @flags /target:exe "/out:$dest/Migration.exe" Tests/LayersFlora/Migration.cs
    if($LASTEXITCODE){throw 'Flight route compilation failed.'}
    & $mono "$dest/Migration.exe" | Tee-Object -FilePath "$dest/migration.txt"
    if($LASTEXITCODE){throw 'Flight path failed.'}
    if($OnlyCSharp){return}
    $fxc=Get-ChildItem 'C:/Program Files (x86)/Windows Kits/10/bin/*/x64/fxc.exe' | Sort-Object FullName -Descending | Select-Object -First 1
    $program=Get-Content "$src/Seedhead.compute" | Where-Object {$_ -notmatch '^#pragma kernel'}
    Set-Content "$dest/Seedhead.hlsl" -Encoding Ascii -Value $program
    foreach($kernel in @('Sow','Thickets','Scatter')){
        & $fxc.FullName /nologo /WX /O3 /T cs_5_0 /E $kernel /Fo "$dest/$kernel.cso" "$dest/Seedhead.hlsl"
        if($LASTEXITCODE){throw "$kernel failed."}
    }
    # Keep the project vertex and fragment programs intact. Only replace the
    # URP declarations which cannot run outside Unity, then supply parameters.
    $studio=Get-Content 'Assets/Moss/Studio.hlsl' -Raw
    $studio=($studio -split '#include "Pose.hlsl"')[0]
    $sync=@(
        'static const float4 _WalkerA=0,_RightA=0,_PadAL=0,_PadAR=0,_WalkerB=0,_RightB=0,_PadBL=0,_PadBR=0;'
        'static const float4 _ReachDay=0,_ReachHalo=0,_ReachHue=0;'
        'float meshCoverage(){return 0.;} // Single mesh per variant, no crossfade'
        '#define TEXTURE2D(v) Texture2D<float4> v'
        '#define SAMPLER(v) SamplerState v'
        '#define SAMPLE_TEXTURE2D_LOD(v,s,p,m) v.SampleLevel(s,p,m)'
    )
    $sync+=@(Get-Content Assets/Moss/Drift.hlsl)
    $sync+=($studio -split "\r?\n" | Where-Object {$_ -notmatch '^(#include|float[0-4]? _)'})
    $sync+='#endif'
    $sync+=(Get-Content Assets/Moss/ReachLight.hlsl | Where-Object {$_ -notmatch '^float4 _Reach'})
    $sync+=(Get-Content "$src/Bract.hlsl" | Where-Object {$_ -notmatch '^float _Family;'})
    $sync+=(Get-Content "$src/Tidevine.hlsl")
    $sync+=(Get-Content "$src/Rainwood.hlsl")
    $sync+=(Get-Content "$src/Cold.hlsl")
    Set-Content "$dest/Synced.hlsl" -Encoding Ascii -Value $sync
    foreach($entry in @("rootVertex","undergrowth","flatVertex","earth","vineVertex","vinePaint","coldVertex","coldFragment","pineVertex","rainwoodFragment")){
        $target=if($entry -match 'Vertex$'){'vs_5_0'}else{'ps_5_0'}
        & $fxc.FullName /nologo /WX /O3 /I "$dest" /I "$src" /I 'Assets/Moss' /T $target /E $entry /Fo "$dest/$entry.cso" Tests/LayersFlora/Harness.hlsl
        if($LASTEXITCODE){throw "$entry failed."}
    }
    foreach($entry in @("pineVertex","rainwoodFragment")){
        $target=if($entry -match 'Vertex$'){'vs_5_0'}else{'ps_5_0'}
        & $fxc.FullName /nologo /D CROWN_TEST_INSTANCE /WX /O3 /I "$dest" /I "$src" /I 'Assets/Moss' /T $target /E $entry /Fo "$dest/$entry-batch.cso" Tests/LayersFlora/Harness.hlsl
        if($LASTEXITCODE){throw "$entry instanced variant failed."}
    }
    if($Render -or $Gallery -or $Cascade -or $Frost){
        Push-Location $dest
        try{
            & cmd.exe /d /c 'cl /nologo /std:c++17 /EHsc /O2 /W3 ..\..\Tests\LayersFlora\Validate.cpp /link d3d11.lib Windowscodecs.lib ole32.lib /OUT:Validate.exe'
            if($LASTEXITCODE){throw 'Test renderer compilation failed.'}
            if($Cascade){
                $src='../../Art/LayersFlora'
                $cups=(Get-Content "$src/GroveLayout.json" -Raw|ConvertFrom-Json).crowns
                $drops=(Get-Content "$src/RainContacts.json" -Raw|ConvertFrom-Json).contacts
                $forms=@('Basin','Fan','Bud')
                $lines=foreach($pair in @(@(481,482),@(487,488),@(504,505),@(575,576),@(624,625),@(636,637))){
                    $inlet=$drops|Where-Object { $_.source -eq $pair[0] -and $_.deck -eq $pair[1] } | Select-Object -First 1
                    if($null -eq $inlet){throw 'Lost spillway.'}
                    @($inlet.source,$inlet.x,$inlet.y,$inlet.z) -join ' '
                    foreach($k in $pair){
                        $item=$cups[$k]
                        $cap=$forms[$item.kind]
                        if($k -eq $pair[0]){$cap+='Far'}
                        @($cap,$item.x,$item.y,$item.z,$item.yaw,$item.sx,$item.sy,$item.sz) -join ' '
                        $mask=@(0,0,0,0)
                        $lift=@(0,0,0,0,0,0,0,0)
                        $m=0
                        foreach($value in $drops){
                            if($value.source -eq $k){$mask[$value.lane]=$value.depth}
                            if($value.deck -eq $k -and $value.radius -gt 0){
                                $lift[$m]=$value.x
                                $lift[$m+1]=$value.y
                                $lift[$m+2]=$value.z
                                $lift[$m+3]=1./$value.radius
                                $m+=4
                            }
                        }
                        ($mask+$lift) -join ' '
                    }
                }
                $lines|Set-Content Pour.txt -Encoding Ascii
                & .\Validate.exe cascade | Tee-Object -FilePath 'Spills.txt'
            }
            elseif($Frost){& .\Validate.exe frost | Tee-Object -FilePath 'Frost.txt'}
            elseif($Gallery){& .\Validate.exe gallery | Tee-Object -FilePath 'canopy.txt'}
            else{& .\Validate.exe | Tee-Object -FilePath 'offscreen.txt'}
            if($LASTEXITCODE){throw 'Test renderer checks failed.'}
        }finally{Pop-Location}
    }
}finally{
    $env:MONO_PATH=$previous
    Pop-Location
}