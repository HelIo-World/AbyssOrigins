using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

public sealed partial class GalleryWalk {
    FourthWorld layer;
    Wildlife creekSchool;
    public void BindBrook(){
        if(!studio&&creekSchool==null)creekSchool=new Wildlife(GetComponent<Camera>(),null,this);
    }
    FieldBook journal;
    bool chartHidden,seenBook;
    float arrivalClock=-12,cleared=-12;
    public bool OnLayer=>layer!=null;
    public float Station=>outing?.ground is FourthGround floor?floor.Station:-1;
    public FourthWorld Landscape=>layer;
    public bool MapOpen=>journal?.IsOpen??false;
    public int LastLanding=>outing?.landing??-1;

    // The atlas, studio return and world stream share the active leader.
    public bool TravelTo(int site)=>EnterLayer(site,false);
    public bool WalkFromBrook()=>EnterLayer(Meadow,true);
    bool EnterLayer(int site,bool fromBrook){
        if(studio||!FindSubject()||(uint)site>=Book.Length)return false;
        if(!OnLayer){
            if(mode!=Presentation.Fixed)StopPath();
            var floor=new FourthGround(Book[site].s);
            outing=new Outing(lens,floor);
            layer=new FourthWorld(lens,floor);
        }
        var soil=(FourthGround)outing.ground;
        var p=fromBrook?TrailGround.Spawn+Vector3.right*BrookField.X:Stop(site);
        soil.Locate(Book[site].s);
        if(fromBrook){
            soil.Follow(p);
            p.y=soil.Height(p.x,p.z);
        }
        if(!soil.CanStand(p))throw new System.InvalidOperationException("Blocked landmark "+Book[site].label);
        float yaw=fromBrook?-20:Yaw(Book[site].s)+Book[site].dir;
        outing.landing=fromBrook?-1:site;
        MarkArrival();
        BeginHike(p,yaw);
        return true;
    }
    // Angles are elevation of the player boom, with an extra 5 degree
    // headroom bias in OrbitRig. Slopes and overhangs still win the sweep.
    static readonly float[] approach={1,28,6,-5,-2,-3,1,4,-9, -6,3,-3,0,-5,2,-6,1,1, -4,-6,-5,-6,4,2,-2,17,10};
    void FrameArrival(float bearing){
        int k=outing.landing;
        outing.orbit.Reset(outing.motor.Position,bearing,approach[k],k==Home?4.32f:k==14?3.35f:3.82f);
    }
#if UNITY_EDITOR
    public void Surveying(Vector3 spot,float s,float yaw,float pitch=9,float range=3.7f){
        if(!Application.isBatchMode||!OnLayer)throw new System.InvalidOperationException();
        var floor=(FourthGround)outing.ground;
        floor.Locate(s);
        if(!floor.CanStand(spot))throw new System.InvalidOperationException("Off road "+spot);
        BeginHike(spot,yaw);
        outing.orbit.Reset(spot,yaw,pitch,range);
        FrameLandscape();
    }
#endif
    void MarkArrival(){
        arrivalClock=Time.unscaledTime;
        cleared=float.PositiveInfinity;
        seenBook=true;
    }
    void CloseLayer(){
        if(layer==null)return;
        layer.Dispose();
        layer=null;
        outing=null;
    }
    void OnDestroy(){
        CloseLayer();
        creekSchool?.Dispose();
        journal?.Dispose();
    }
    public void ReturnToGarden(){
        if(studio)return;
        Choose(0);paused=false;pointer=default;seenBook=true;
    }
    void ReenterLayer(){
        if(outing.ground is not FourthGround soil)return;
        layer=new FourthWorld(lens,soil);
        MarkArrival();
        layer.BeforeOrbit(outing.motor.Position,focus.time);
    }
    void FrameLandscape(){
        if(layer==null)return;
        layer.View(outing.motor.Position,focus.time);
        if(float.IsPositiveInfinity(cleared)&&(layer.Ready||Time.unscaledTime-arrivalClock>=1.25f))
            cleared=Time.unscaledTime;
    }
    bool ReadAtlas(){
        if(!MapOpen&&Input.GetKeyDown(KeyCode.H))chartHidden=!chartHidden;
        if(journal==null){
            if(!Input.GetKeyDown(KeyCode.V))return false;
            journal=new FieldBook();
        }
        if(!journal.Controls(studio,OnLayer,Station,Hero))return false;
        pointer=default;seenBook=true;
        int next=journal.Pop();
        if(next==Book.Length)ReturnToGarden();
        else if(next>=0)TravelTo(next);
        return true;
    }
    // The dial is relative to the camera (as is WASD). At a branching
    // shelter always guide back through a doorway, never through the wall.
    internal float DescentHeading(){
        Vector3 p=outing.motor.Position;
        var target=((FourthGround)outing.ground).TowardDescent(p);
        Vector3 ray=target-p;
        return DeltaAngle(Bearing,Atan2(ray.x,ray.z)*Rad2Deg);
    }
    void OnGUI(){
        if(studio||Application.isBatchMode||Event.current.type!=EventType.Repaint)return;
        if(MapOpen){journal.Paint();return;}
        if(!OnLayer){
            if(!chartHidden&&!seenBook&&Time.timeSinceLevelLoad<10f)
                (journal??=new FieldBook()).Invite(1f-Fade(8.5f,10,Time.timeSinceLevelLoad));
            return;
        }
        float t=Time.unscaledTime;
        float black=1-Fade(0,.36f,t-cleared);
        if(chartHidden&&black<=0)return;
        bool coast=Station>=Length-21f;
        (journal??=new FieldBook()).Guide(Station,coast?0:DescentHeading(),coast,black,
             1-Fade(1.25f,1.73f,t-arrivalClock),chartHidden);
    }
}
