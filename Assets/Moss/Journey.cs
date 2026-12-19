using UnityEngine;

// IDs follow GalleryWalk.Member. A missing curse pool is distinct from
// an empty one, including in the journal and projected damage preview.
public sealed class Delver {
    public float Body {get;private set;}
    public float? Ward {get;private set;}
    public readonly int BodyMax,FoodMax;
    public readonly int? WardMax;
    public int Food=>FoodMax;
    public Delver(int body,int? ward,int food){
        Body=BodyMax=body;WardMax=ward;Ward=ward;FoodMax=food;
    }
    public void Hurt(float value){if(value>0)Body=Mathf.Max(0,Body-value);}
    internal void Ascend(float value){
        if(Ward.HasValue&&value>0)Ward=Mathf.Max(0,Ward.Value-value);
    }
}

public sealed class Journey {
    readonly Delver[] party={new(150,120,110),new(500,null,120),new(100,100,100)};
    public Delver this[int id]=>party[id];
    public ExpeditionClock Clock {get;}=new ExpeditionClock();
    public bool Running {get;private set;}
    public bool Shell {get;internal set;}
    public void TogglePace()=>Running=!Running;
    public const float Alpha=8f;
    // One decimal for both the prediction and the transaction. Do not
    // charge for the hook's height, camera bob, or an arc over the lip.
    public static float Load(int layer,float rise,float intensity)=>
        Mathf.Round(10*Alpha*(1+.2f*layer)*Mathf.Max(0,rise)*Mathf.Max(0,intensity))*.1f;
    internal void Cross(float load){foreach(var member in party)member.Ascend(load);}
}

public sealed partial class GalleryWalk {
    public Journey Trip {get;private set;}=new Journey();
    static Journey carried;
}
