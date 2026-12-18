# Read the actual anchor adjustment. Outside Unity, Quaternion.Euler and
# Matrix4x4.TRS call into native code. Only the initial pure Y rotation,
# uniform scale and world translation are expanded here.
$original=Get-Content Assets/Moss/Reach/Ornaments.cs -Raw
$start=$original.IndexOf('static float FloorAt(')
$end=$original.IndexOf('void Place(Page page')
if($start -lt 0 -or $end -le $start){throw 'Could not extract the live stem transforms.'}
$logic=$original.Substring($start,$end-$start)
if(-not $logic.Contains('Matrix4x4 m=p.Pose;')){throw 'Check plant Pose.'}
$logic=$logic.Replace('Matrix4x4 m=p.Pose;',@"
        Matrix4x4 m=default;
        float c=Cos(p.yaw*Deg2Rad)*p.size,sn=Sin(p.yaw*Deg2Rad)*p.size;
        m.m00=c;m.m02=sn;m.m20=-sn;m.m22=c;m.m11=p.size;
        m.m03=p.p.x;m.m13=p.p.y;m.m23=p.p.z;m.m33=1;
"@)
$head='using UnityEngine;using static Descent;using static UnityEngine.Mathf;public static class Ornaments {'
[IO.File]::WriteAllText("$PWD/Proof/LayersFlora/Planted.cs",($head+$logic+'}'))
