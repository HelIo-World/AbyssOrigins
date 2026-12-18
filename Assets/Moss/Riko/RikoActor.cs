using UnityEngine;

// One palette drives the painted body, linework, spectacles and all shadows.
// The party controller owns time and camera changes.
[DisallowMultipleComponent]
[RequireComponent(typeof(TravelerDetail))]
public sealed class RikoActor : PartyActor
{
    public Transform[] joints;
    public int[] parents;
    public Vector3[] bind;
    public MeshRenderer[] layers;
    public RikoMotion Motion {get;private set;}
    MaterialPropertyBlock block;
    static readonly int Posed=Shader.PropertyToID("_Posed");
    static readonly int Wayfarer=Shader.PropertyToID("_Wayfarer");
    static readonly int Features=Shader.PropertyToID("_Features");
    static readonly int Blush=Shader.PropertyToID("_PawBlush");

    public override void ResetPose(){
        Motion=new RikoMotion(bind,parents);
        Perform(0,Vector3.zero,0,null,-1,0);
    }
    public override void Perform(float dt,Vector3 velocity,float turn,IPartyGround ground,float greet,float weight)
    {
        if(Motion==null) Motion=new RikoMotion(bind,parents);
        if(block==null) block=new MaterialPropertyBlock();
        var t=transform;
        Motion.Sample(dt,t.position,t.eulerAngles.y,velocity,turn,ground,greet,weight,t.lossyScale.x);
        for(int j=0;j<RikoMotion.Count;j++)
            joints[j].SetLocalPositionAndRotation(Motion.Local[j],Motion.Rot[j]);
        FootLeft=Motion.Left;
        FootRight=Motion.Right;
        block.SetFloat(Posed,1);
        block.SetFloat(Blush,0);
        block.SetMatrixArray(Wayfarer,Motion.Palette);
        block.SetVector(Features,Motion.Features);
        foreach(var layer in layers) layer.SetPropertyBlock(block);
    }
}
