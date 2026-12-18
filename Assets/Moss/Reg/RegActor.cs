using UnityEngine;

// One pose for gameplay, dialogue, the study, contour and mirror passes.
[DisallowMultipleComponent,RequireComponent(typeof(TravelerDetail))]
public sealed class RegActor : PartyActor {
    public Transform[] joints;
    public Vector3[] bind;
    public int[] parents;
    public MeshRenderer body,contour;
    public Texture2D turnField;
    static readonly int Skin=Shader.PropertyToID("_Wayfarer"),Active=Shader.PropertyToID("_Posed"),
        Face=Shader.PropertyToID("_Features"),Cheek=Shader.PropertyToID("_Cheek"),Blush=Shader.PropertyToID("_PawBlush");
    RegMotion solver;
    public Vector4 Expression=>solver?.features??Vector4.zero;
    public Matrix4x4 Joint(int id)=>solver==null?Matrix4x4.identity:solver.palette[id];
    public MaterialPropertyBlock Properties{get;private set;}
    public override void ResetPose(){
        solver=new RegMotion(bind,parents);
        solver.Reset();
        Perform(0,Vector3.zero,0,null,-1,0);
    }
    public override void Perform(float dt,Vector3 velocity,float turn,IPartyGround ground,float greet,float weight){
        solver??=new RegMotion(bind,parents);
        solver.Advance(dt,transform.position,transform.rotation,velocity,turn,ground,greet,weight,transform.lossyScale.x);
        for(int i=0;i<RegMotion.Count;++i)
            joints[i].SetLocalPositionAndRotation(solver.local[i],solver.joint[i]);
        FootLeft=solver.footLeft;
        FootRight=solver.footRight;
        Properties??=new MaterialPropertyBlock();
        Properties.SetMatrixArray(Skin,solver.palette);
        Properties.SetVector(Face,solver.features);
        Properties.SetFloat(Active,1);
        Properties.SetFloat(Blush,0);
        if(turnField)Properties.SetTexture(Cheek,turnField);
        body.SetPropertyBlock(Properties);contour.SetPropertyBlock(Properties);
    }
}
