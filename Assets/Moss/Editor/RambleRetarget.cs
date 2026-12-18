using System;
using System.IO;
using UnityEngine;
using static Studio;

// Diagnostic only. Reapply the three off-line matrix streams to the actual
// Study instance and original shaders, without saving a scene or an asset.
public static partial class Plate {
    public static void RambleRetarget(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch cameras only");
        Begin();
        var nav=Opening.Check(true);
        var rig=Rig(nav);
        var c=nav.GetComponent<Camera>();
        var focus=nav.GetComponent<Focus>();
        rig.transform.SetPositionAndRotation(Vector3.zero,Quaternion.identity);
        rig.Idle(0);
        var palette=new Matrix4x4[Wayfarer.Count];
        var positions=new Vector3[Wayfarer.Count];
        var rotations=new Quaternion[Wayfarer.Count];
        var block=rig.Properties;
        int found=0;
        try{
            foreach(string pace in new[]{"Walk","Run"}){
                string key="Ramble"+pace;
                if(!File.Exists(Path.Combine("Proof",key+"Fit","ramble-poses.bin")))continue;
                string[] cases={"Base","Direct","Fit"};
                int count=0;
                var data=new byte[3][];
                for(int i=0;i<data.Length;i++){
                    data[i]=File.ReadAllBytes(Path.Combine("Proof",key+cases[i],"ramble-poses.bin"));
                    using var r=new BinaryReader(new MemoryStream(data[i],false));
                    int samples=r.ReadInt32();
                    if(samples<6||r.ReadInt32()!=Wayfarer.Count||r.ReadSingle()!=60f||
                       samples!=(data[i].Length-12)/(4*(Wayfarer.Count*12+4))||(i>0&&count!=samples))
                        throw new InvalidDataException(key+cases[i]+" is not a matched 60 Hz pose block");
                    count=samples;
                }
                // Each stream begins on the same footfall. Choose one stride.
                int stride=int.Parse(File.ReadAllText(Path.Combine("Proof",key+"Fit","stride.txt")));
                if(stride<6||stride>count)throw new InvalidDataException("Bad stride length");
                void Pose(int row,int frame){
                    using var r=new BinaryReader(new MemoryStream(data[row],false));
                    r.BaseStream.Position=12+frame*(Wayfarer.Count*12+4)*4;
                    for(int j=0;j<Wayfarer.Count;j++){
                        var m=Matrix4x4.identity;
                        for(int y=0;y<3;y++)for(int x=0;x<4;x++)m[y,x]=r.ReadSingle();
                        if(Mathf.Abs(m.determinant-1f)>.0002f||!float.IsFinite(m.determinant))
                            throw new InvalidDataException("Invalid retarget transform at joint "+j);
                        palette[j]=m;
                        positions[j]=m.MultiplyPoint3x4(rig.bind[j]);
                        rotations[j]=m.rotation;
                        int parent=rig.parents[j];
                        var inverse=parent<0?Quaternion.identity:Quaternion.Inverse(rotations[parent]);
                        rig.joints[j].SetLocalPositionAndRotation(
                            inverse*(positions[j]-(parent<0?Vector3.zero:positions[parent])),inverse*rotations[j]);
                    }
                    var face=new Vector4(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                    block.SetMatrixArray("_Wayfarer",palette);
                    block.SetFloat("_Posed",1);block.SetFloat("_PawBlush",0);block.SetVector("_Features",face);
                    rig.body.SetPropertyBlock(block);rig.contour.SetPropertyBlock(block);
                    focus.Apply();
                    for(int i=0;i<2;i++){
                        var p=positions[(i==0?Wayfarer.Minus:Wayfarer.Plus)+2];
                        Shader.SetGlobalVector(i==0?"_PadL":"_PadR",new Vector4(p.x,p.z-.029f,p.y-.06f,0));
                    }
                }
                string slug="retarget-"+pace.ToLowerInvariant();
                Print(c,slug,340,508,6,3,n=>{
                    Pose(n/6,Mathf.RoundToInt((n%6)*stride/6f));
                    Aim(c,-80,0,.59f,1.396f);
                });
                Print(c,slug+"-views",404,586,4,3,n=>{
                    Pose(n/4,Mathf.RoundToInt((n%4)*stride/4f));
                    Aim(c,new[]{0,-41,-90,148}[n%4],0,.59f,1.418f);
                });
                found++;
            }
            if(found==0)throw new FileNotFoundException("No completed RambleTransfer output under Proof");
            Debug.Log("ORIGIN offline retarget plates "+found+" matched gaits");
        }finally{
            rig.Unpose();
            Opening.Check(false);
        }
    }
}
