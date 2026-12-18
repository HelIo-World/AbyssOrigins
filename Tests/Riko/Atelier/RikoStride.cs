using UnityEngine;
using static UnityEngine.Mathf;

// Alternating, world-anchored soles. Coordinates are real metres in the
// Explorer's bind, +Y up, forward -Z. The trail sampler is interchangeable.
public sealed partial class RikoMotion
{
    struct Foot
    {
        public Vector3 pivot;
        public float yaw, span, flight, pitch, lift;
        public bool moving;
        public float Remaining => moving ? span - flight : 0;
    }
    struct Grounded
    {
        public Vector3 ankle, contact;
        public Quaternion orientation;
    }

    Foot left, right;
    Grounded l, r;
    Vector3 originWorld;
    float unitScale=1;
    float heading, nextStep, bend, climb, incline;
    bool active;
    int nextSide;
    public bool PlantedLeft => !left.moving;
    public bool PlantedRight => !right.moving;
    public Vector3 Left => l.contact;
    public Vector3 Right => r.contact;

    static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
    // The parked stance favours the back leg. Blend the destination of
    // a swinging boot into its walking lane, never the planted contact.
    static Vector3 Home(Vector3 centre,float yaw,int side,float travelling=0)
        => Flat(centre)+Y(yaw)*new Vector3(.087f*side,0,Lerp(.026f*side,.004f*side,travelling));
    static float ToeAngle(int s) => s<0?6.3f:-4.1f;
    static float Difference(float from,float to) => Repeat(to-from+180,360)-180;
    static Foot Ready(Vector3 centre,float yaw,int sign) => new Foot {
        pivot = Home(centre,yaw,sign), yaw = yaw + ToeAngle(sign)
    };
    static float Offset(in Foot f,Vector3 root,float yaw,int side)
        => Max((f.pivot-Home(root,yaw,side)).magnitude,
            .00125f*Abs(Difference(f.yaw,yaw+ToeAngle(side))));

    static void Glide(ref Foot f,int s,Vector3 root,float yaw,float interval,
                      Vector3 trail,float turn,float dt,float running,float steep,bool moving)
    {
        if(!f.moving) return;
        float before=f.flight/f.span;
        float pivot=Ease(130,378,Abs(turn));
        float cap=Lerp(.34f,Lerp(.067f,.116f,Ease(.15f,.8f,trail.magnitude)),pivot);
        if(f.Remaining>cap){
            f.span=cap/(1-before);
            f.flight=before*f.span;
        }
        f.flight=Min(f.flight+dt,f.span);
        float u=f.flight/f.span;
        float support=interval*Lerp(.535f,.334f,running)*(1-.285f*steep-.49f*pivot);
        float lead=moving?f.Remaining+support:0;
        float bend=Clamp(lead*turn,-21,21);
        Vector3 target=Home(root,yaw+bend,s,Ease(.08f,.64f,trail.magnitude))+Y(.48f*bend)*(trail*lead);
        float spring=running*Ease(.48f,1.32f,trail.magnitude);
        float a=Ease(0,1,before-.074f*spring*Sin(PI*before));
        float b=Ease(0,1,u-.074f*spring*Sin(PI*u));
        float factor=u>=1?1:Clamp01((b-a)/Max(1e-6f,1-a));
        f.pivot+=(target-f.pivot)*factor;
        f.yaw+=factor*Difference(f.yaw,yaw+ToeAngle(s)+.89f*bend);
        float groundSpeed=Ease(.025f,.67f,trail.magnitude);
        float bell=Sin(PI*u);
        float clear=.0235f+groundSpeed*(.022f+.054f*running+.006f*steep);
        f.lift=bell*bell*clear*(1+.19f*Cos(PI*u));
        f.pitch=-bell*bell*groundSpeed*(Lerp(20,45,running)*Cos(PI*u)+2.8f+12.3f*running);
        if(u>=1) { f.pitch=f.lift=0; f.moving=false; f.yaw=Repeat(f.yaw,360); }
    }

    static void Lanes(ref Foot f,in Foot neighbor,int s,Vector3 root,float yaw,float pivot)
    {
        // A hard in-place turn can carry a planted shoe through its neighbour.
        // Preserve the anchor during travel and roll the sole only at this limit.
        var v=Y(-yaw)*(f.pivot-Flat(root));
        float room=.081f+.003f*pivot;
        float angle=Difference(yaw,f.yaw)-ToeAngle(s);
        // Never push a planted centre along the ground. To reorient in a
        // tight turn, roll the sole about the patch under the metatarsals.
        float x=s*v.x;
        if(f.moving) {
            var other=Y(-yaw)*(neighbor.pivot-Flat(root));
            room=Max(room,(.154f+s*other.x)*Ease(.203f,.089f,Abs(other.z-v.z)));
            x=Clamp(x,Min(room,.131f),.131f);
        }
        float inward=Clamp((x-.078f)*361,-5,10);
        float outAngle=16;
        float adjusted=Clamp(angle*s,-outAngle,inward)*s;
        float z=f.moving ? Clamp(v.z,-.174f,.169f) : v.z;
        if(x!=s*v.x||v.z!=z){
            f.pivot=Flat(root)+Y(yaw)*new Vector3(s*x,0,z);
        }
        if(adjusted!=angle) {
            float corrected=yaw+ToeAngle(s)+adjusted;
            if(!f.moving)
                f.pivot+=(Y(f.yaw)*Vector3.back-Y(corrected)*Vector3.back)*.032f;
            f.yaw=corrected;
        }
    }

    void Step(Vector3 root,float yaw,Vector3 trail,float turn,float h)
    {
        clock+=h;
        float speed=trail.magnitude;
        float drive=Max(speed,Abs(turn)*.0018f);
        float pivot=Ease(130,395,Abs(turn));
        float fast=Ease(.863f,1.53f,speed);
        float interval=Min(Lerp(.329f,.271f,Clamp01(drive/.82f))-.057f*fast-.033f*climb,
                           38f/Max(Abs(turn),1));
        bool moving=drive>.009f;
        nextStep-=h;

        ref Foot lead=ref(nextSide<0?ref left:ref right);
        ref Foot other=ref(nextSide<0?ref right:ref left);
        float offset=Offset(lead,root,yaw,nextSide);
        Vector3 local=Y(-yaw)*(lead.pivot-Flat(root));
        bool limit=nextSide*local.x<.084f||nextSide*local.x>.123f||
            Abs(Difference(yaw+ToeAngle(nextSide),lead.yaw))>21;
        bool early=(limit&&other.Remaining<=.081f)||
            (local.z>.124f-.032f*climb&&other.Remaining<=Max(.112f*fast,.078f*pivot));
        if(!lead.moving&&(!other.moving||speed>.2f||pivot>.44f&&other.Remaining<=.014f)&&(nextStep<=0||early)){
            if(!moving&&offset<.009f){
                if(Offset(other,root,yaw,-nextSide)>=.009f) nextSide=-nextSide;
            } else {
                bool first=nextStep<-.024f||pace<.144f;
                float hold=!moving?.202f:first?Min(.17f,.733f*interval):interval;
                if(moving&&!other.moving&&speed>.26f){
                    float tail=(Y(-yaw)*(other.pivot-Flat(root))).z;
                    hold=Min(hold,Max(.116f,(.138f-.025f*climb-tail)/speed));
                }
                lead.moving=true;
                lead.span=hold*(first||!moving?.91f:Lerp(.93f,1.332f,fast));
                lead.flight=0;
                nextSide=-nextSide;
                nextStep=hold+Clamp(nextStep,-h,0);
            }
        }
        Glide(ref left,-1,root,yaw,interval,trail,turn,h,fast,climb,moving);
        Glide(ref right,1,root,yaw,interval,trail,turn,h,fast,climb,moving);
        Lanes(ref left,right,-1,root,yaw,pivot);
        Lanes(ref right,left,1,root,yaw,pivot);

        float response=1-Exp(-15*h);
        pace=Lerp(pace,Max(Clamp01(speed/.792f),pivot*.63f),response);
        run=Lerp(run,fast,response);
        corner=Lerp(corner,Clamp(turn/278,-1,1),1-Exp(-12*h));
        brake=Clamp(brake*Exp(-8*h)+(speed-priorSpeed),-.775f,.75f);
        priorSpeed=speed;
        float stride=(Y(-yaw)*(left.pivot-right.pivot)).z;
        float strideScale=.236f+.022f*fast;
        float gesture=Clamp((stride+.052f*(1-pace))/strideScale,-1.07f,1.07f);
        float sway=Clamp((left.lift-right.lift)/(.047f+.053f*fast),-1,1);
        float push=Clamp01((left.lift+right.lift)/(.053f+.059f*fast));
        Smooth(ref driver,ref driveRate,new Vector4(gesture,sway,push,corner),33,.716f,h);
        Smooth(ref follower,ref followRate,driver,24,.8f,h);
        Smooth(ref trailing,ref trailRate,follower,17,.735f,h);
    }

    float Surface(IPartyGround ground,Vector3 at){
        if(ground==null)return 0;
        var v=(ground.Height(originWorld+at*unitScale)-originWorld.y)/unitScale;
        // Invalid samples outside a ramp should never corrupt the palette.
        if(float.IsNaN(v)||float.IsInfinity(v))return 0;
        return Clamp(v,-.263f,.263f);
    }
    Grounded Plant(in Foot f,int s,IPartyGround ground,Vector3 root,float yaw)
    {
        var q=Y(f.yaw);
        var centre=f.pivot-Flat(root);
        var axis=q*Vector3.right*.059f;
        var toe=q*Vector3.back*.074f;
        var heel=q*Vector3.forward*.047f;
        float side=(Surface(ground,centre+axis)-Surface(ground,centre-axis))/.118f;
        float front=(Surface(ground,centre+toe)-Surface(ground,centre+heel))/.121f;
        float slope=Lerp(1,.36f,Ease(.01f,.063f,f.lift));
        var support=Align(Vector3.up,Unit(new Vector3(
            Clamp(-side,-.53f,.53f)*slope,1,Clamp(front,-.65f,.65f)*slope)));
        Quaternion shoe=q*support*X(f.pitch);
        float height=-1;
        // Refit both edges of the heel, forefoot and arch after rotating the
        // sole. Keep offsets synchronized with Art/Riko/Boots.py tread pads.
        void Check(float x,float z,float rise=0) {
            Vector3 off=shoe*new Vector3(x,rise,z);
            height=Max(height,Surface(ground,centre+off)-off.y);
        }
        Check(-.052f,.053f);Check(.052f,.053f);
        Check(-.06f,-.026f);Check(.06f,-.026f);
        Check(-.062f,-.067f);Check(.062f,-.067f);
        Check(-.054f,-.101f);Check(.054f,-.101f);
        Check(0,-.116f,.0018f);
        Check(0,-.012f);
        Vector3 under=centre+Vector3.up*(height+f.lift+.00035f);
        Quaternion inv=Y(-yaw);
        Quaternion foot=inv*shoe;
        under=inv*under;
        return new Grounded{
            orientation=foot,
            ankle=under+foot*(.101f*Vector3.up),
            contact=under+foot*(.032f*Vector3.back)
        };
    }

    void Advance(float dt,Vector3 world,float yaw,Vector3 velocity,float turn,IPartyGround ground,float scale)
    {
        // The controller passes world speeds. Both feet live in a translated
        // frame parallel to world axes, with the artist's metres as its unit.
        // This keeps sub-mm precision on routes far from the world origin.
        scale=Max(.001f,Abs(scale));
        Vector3 trail=Flat(velocity)/scale;
        Vector3 root=Vector3.zero;
        Vector3 previous=(originWorld-world)/scale;
        originWorld=world;
        if(!active || previous.sqrMagnitude>.36f || Abs(Difference(heading,yaw))>112
                   || Abs(unitScale-scale)>1e-5f){
            previous=root;heading=yaw;unitScale=scale;
            nextStep=-.1f;nextSide=1;
            left=Ready(root,yaw,-1);right=Ready(root,yaw,1);
            active=true;
        } else {
            left.pivot+=Flat(previous);
            right.pivot+=Flat(previous);
        }
        float t=Min(.25f,Max(0,dt));
        int count=Max(1,CeilToInt(t*120));
        float delta=Difference(heading,yaw);
        if(t>0){
            for(int i=1;i<=count;i++){
                float u=(float)i/count;
                Step(previous+(root-previous)*u,heading+delta*u,trail,turn,t/count);
            }
        }
        heading=yaw;
        l=Plant(left,-1,ground,root,yaw);r=Plant(right,1,ground,root,yaw);
        float grade=(Surface(ground,Y(yaw)*new Vector3(0,0,-.13f))-
                     Surface(ground,Y(yaw)*new Vector3(0,0,.13f)))/.26f;
        float response=t<=0?1:1-Exp(-10*t);
        incline=Lerp(incline,Clamp(grade,-.6f,.6f),response);
        climb=Lerp(climb,Ease(.06f,.5f,Abs(grade)),response);
        bend=Lerp(bend,Clamp((r.ankle.y-right.lift-l.ankle.y+left.lift)/.176f,-.42f,.42f),response);
    }
}