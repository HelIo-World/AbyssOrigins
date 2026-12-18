using System;
using UnityEngine;
using static UnityEngine.Mathf;

// Pose the Explorer in her own bind space. This solver has no Unity callbacks:
// gameplay, the study and the geometry inspector all evaluate the same code.
public sealed partial class RikoMotion
{
    public const int Count=41;
    public const int Negative=9, Positive=25;
    readonly Vector3[] bind;
    readonly int[] parents;
    public readonly Vector3[] Pivots=new Vector3[Count];
    public readonly Quaternion[] Orient=new Quaternion[Count];
    public readonly Matrix4x4[] Palette=new Matrix4x4[Count];
    public readonly Vector3[] Local=new Vector3[Count];
    public readonly Quaternion[] Rot=new Quaternion[Count];
    public Vector4 Features {get;private set;}
    public float Error {get;private set;}
    float clock,pace,run,corner,brake,priorSpeed;
    Vector4 driver,follower,trailing,driveRate,followRate,trailRate;

    public RikoMotion(Vector3[] rest,int[] parents)
    {
        if(rest==null||parents==null||rest.Length!=Count||parents.Length!=Count)
            throw new ArgumentException("Riko: expected a 41-joint bind");
        this.bind=rest;
        this.parents=parents;
    }

    static float Ease(float a,float b,float t) {
        var u=Clamp01((t-a)/(b-a)); return u*u*(3-2*u);
    }
    static float Window(float t,float a,float b,float c,float d)
        => Ease(a,b,t)*Ease(d,c,t);
    static void Smooth(ref Vector4 pos,ref Vector4 vel,Vector4 target,float f,float k,float dt)
    {
        vel+=((target-pos)*(f*f)-vel*(2*f*k))*dt;
        pos+=vel*dt;
    }
    static Quaternion X(float a) { a*=Deg2Rad*.5f; return new Quaternion(Sin(a),0,0,Cos(a)); }
    static Quaternion Y(float a) { a*=Deg2Rad*.5f; return new Quaternion(0,Sin(a),0,Cos(a)); }
    static Quaternion Z(float a) { a*=Deg2Rad*.5f; return new Quaternion(0,0,Sin(a),Cos(a)); }
    static Quaternion R(float x,float y,float z)=>Y(y)*X(x)*Z(z);
    static Quaternion Reverse(Quaternion q)=>new Quaternion(-q.x,-q.y,-q.z,q.w);
    static Quaternion Unit(Quaternion q){
        float inv=1/Sqrt(Max(1e-12f,q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w));
        return new Quaternion(q.x*inv,q.y*inv,q.z*inv,q.w*inv);
    }
    static Vector3 Unit(Vector3 v)=>v/Max(1e-7f,v.magnitude);
    static Quaternion Align(Vector3 a,Vector3 b) {
        var c=Vector3.Cross(a,b);
        float w=Sqrt(a.sqrMagnitude*b.sqrMagnitude)+Vector3.Dot(a,b);
        return Unit(new Quaternion(c.x,c.y,c.z,w));
    }
    static Quaternion Blend(Quaternion a,Quaternion b,float u){
        var t=a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w<0?-u:u;
        float v=1-u;
        return Unit(new Quaternion(v*a.x+t*b.x,v*a.y+t*b.y,v*a.z+t*b.z,v*a.w+t*b.w));
    }
    static Matrix4x4 Deform(Quaternion q,Vector3 t){
        Vector3 a=q*Vector3.right,b=q*Vector3.up,c=q*Vector3.forward;
        return new Matrix4x4(new Vector4(a.x,a.y,a.z,0),new Vector4(b.x,b.y,b.z,0),
                             new Vector4(c.x,c.y,c.z,0),new Vector4(t.x,t.y,t.z,1));
    }
    void Set(int j,Quaternion q,Vector3 slide=default){
        int p=parents[j];
        Rot[j]=q;
        Local[j]=bind[j]+slide;
        if(p<0) {
            Pivots[j]=Local[j];Orient[j]=q;
        } else {
            Local[j]-=bind[p];
            Pivots[j]=Pivots[p]+Orient[p]*Local[j];
            Orient[j]=Orient[p]*q;
        }
        Palette[j]=Deform(Orient[j],Pivots[j]-Orient[j]*bind[j]);
    }
    void Aim(int j,Quaternion target) => Set(j,Reverse(Orient[parents[j]])*target);

    float Reach(int thigh,Vector3 target,Quaternion seat,Vector3 shift)
    {
        Vector3 root=bind[0]+shift+seat*(bind[thigh]-bind[0]);
        Vector3 delta=target-root;
        float total=(bind[thigh+1]-bind[thigh]).magnitude+(bind[thigh+2]-bind[thigh+1]).magnitude-Lerp(.001045f,.00178f,pace);
        float range=Sqrt(Max(.03f,total*total-delta.x*delta.x-delta.z*delta.z));
        return target.y+range-root.y;
    }
    void Leg(int s,Grounded boot)
    {
        int j=(s<0?Negative:Positive)+6;
        Vector3 origin=Pivots[0]+Orient[0]*(bind[j]-bind[0]);
        Vector3 line=boot.ankle-origin;
        float distance=Max(.00001f,line.magnitude);
        Vector3 along=line/distance;
        var hint=new Vector3(s*(.096f+.052f*run),0,-1);
        var pole=Unit(hint-along*Vector3.Dot(hint,along));
        var upper=bind[j+1]-bind[j];
        var lower=bind[j+2]-bind[j+1];
        float h=(upper.sqrMagnitude-lower.sqrMagnitude+line.sqrMagnitude)/(2*distance);
        Vector3 knee=along*h+pole*Sqrt(Max(0,upper.sqrMagnitude-h*h));
        var thigh=Align(upper,knee);
        var shin=Align(lower,line-knee);
        Aim(j,thigh);Aim(j+1,shin);Aim(j+2,boot.orientation);
        Set(j+3,Quaternion.identity);
        Aim(j+4,Blend(thigh,shin,.52f));
        Error=Max(Error,(Pivots[j+2]-boot.ankle).magnitude);
    }
    void Face(float g,float strength)
    {
        float loop=Repeat(clock,10.32f);
        float blink=Max(Window(loop,2.223f,2.295f,2.331f,2.456f),Window(loop,6.083f,6.162f,6.19f,6.323f));
        blink=Max(blink,Window(loop,6.374f,6.452f,6.463f,6.566f)*.83f);
        float look=.112f*Window(loop,.81f,1.018f,1.59f,1.8f)-.071f*Window(loop,4.29f,4.45f,5.59f,5.798f);
        float attention=Window(g,.043f,.44f,3.54f,4.156f)*strength;
        blink=Max(blink*(1-attention),strength*Max(Window(g,.232f,.314f,.353f,.461f),
                                                    Window(g,2.81f,2.906f,2.935f,3.086f)));
        float open=Window(g,.479f,.804f,2.58f,3.12f)*strength;
        open*=.819f+.104f*Sin(7.354f*g)+.076f*Sin(3.64f*g+.7f);
        Features=new Vector4(blink,1-open,(1-attention)*((1-pace)*look-.097f*corner),
                                 -.052f*attention-.023f*pace);
    }
    void Arm(int s,float g,float strength,float breath,float drop)
    {
        int a=s<0?Negative:Positive;
        float u=s*Clamp(driver.x+driveRate.x*.022f,-1.036f,1.036f);
        float follow=s*follower.x;
        float bob=Sin(clock*1.72f+s*.617f);
        float lift=s>0?strength*drop*Window(g,.247f,.886f,2.838f,3.674f):0;
        float reach=s>0?strength*Window(g,.118f,.739f,3.072f,3.858f):0;
        float beat=Window(g,.664f,.927f,2.427f,2.922f)*Sin((g-.786f)*7.812f-.52f);
        float delay=Window(g,.732f,.998f,2.533f,3.052f)*Sin((g-.87f)*7.812f-.52f);

        // The collar bone settles inside the shoulder crest. A small
        // anticipatory shoulder rotation leads each upper arm; the
        // forearm and glove respond on two successively later clocks.
        float atRest=(1-pace)*(1-reach);
        float t=Repeat(clock,10.32f);
        float watch=Window(t,.74f,1.324f,1.68f,2.28f)-Window(t,4.06f,4.82f,5.89f,6.57f);
        float palmBeat=Window(t,1.06f,1.594f,1.864f,2.39f)-Window(t,4.38f,5.12f,5.98f,6.92f);
        float shoulder=(-1.62f+.65f*breath+.362f*bob+.82f*pace)+s*atRest*(1.05f*watch-1.378f);
        Set(a,R(-1.46f*u-.79f*run,1.656f*s*u+1.16f*s*atRest,s*shoulder+6.34f*reach),
            new Vector3(0,.00161f*breath-.00274f*atRest+.0032f*reach,
                .00095f*s*watch*atRest-.0033f*reach));
        float outwards=(s<0?1.08f:.62f)+.27f*breath+.299f*bob+pace*1.59f+run*1.81f+.76f*Abs(u);
        float counter=-u*(14.45f+15.64f*run);
        float swing=counter-2.83f*pace-6.48f*run+1.07f*bob+
            atRest*(-3.736f+2.35f*s+s*watch*1.11f-.526f*breath);
        var upper=R(swing,s*(1.95f+2.36f*pace),s*outwards);
        upper=Blend(upper,R(51.17f+2.79f*beat,6.2f,24.68f+2.11f*beat),reach);
        Set(a+1,upper);
        float bend=2.2f+.821f*breath+7.86f*pace+30.65f*run-4.42f*follow+
              atRest*(7.49f+2.66f*s+1.13f*bob+1.942f*s*palmBeat);
        var fore=Orient[a+1]*R(bend,s*(-3.64f-.458f*breath)+atRest*(2.47f*palmBeat-1.46f),
                                  -s*(.76f+.89f*pace)+atRest*(.41f*watch-.64f*s));
        var high=Z(-10.86f+12.516f*beat)*X(128.89f+3.15f*delay)*Y(51.39f)*Z(1.6f);
        Aim(a+2,Blend(fore,high,lift));
        var wrist=Orient[a+2]*R(.354f*breath+.47f*pace-2.753f*follow+atRest*(1.1f-2.02f*palmBeat),
                                  s*(2.895f*pace+4.3f*run)+atRest*(-7.28f*s+3.33f*palmBeat),
                                  -s*(2.04f+1.024f*bob+2.784f*run)+atRest*(1.74f*palmBeat+.09f));
        var palm=Z(-6.43f+21.63f*delay)*X(150.4f+4*beat)*Y(62.38f)*Z(-6.372f);
        Aim(a+3,Blend(wrist,palm,lift));
        Set(a+4,R(.767f*bob+lift*2.3f,atRest*1.58f*palmBeat,
                 s*(-5.13f-1.14f*bob-1.8f*pace-37.15f*run+22.2f*lift)+atRest*(3.66f*palmBeat+.72f)));
        Set(a+5,R(12.41f*run-2.04f*atRest, -s*(7.57f*run-9.385f*lift)+atRest*2.36f*palmBeat,s*(-3.44f*run+2.54f*lift)));
        if(lift<.7f) KeepSleeve(s,a,lift);
    }

    // Forearm clearance in the moving frame of the coat, independent of
    // the gait phase. The seam and pouch both move with the raised knee.
    void KeepSleeve(int s,int a,float lift)
    {
        float deficit=0;
        void Check(int j,float x,float y,float z,float radius)
        {
            var p=Pivots[j]+Orient[j]*(new Vector3(s*x,y,z)-bind[j]);
            Vector3 LocalTo(int joint)
                => bind[joint]+Reverse(Orient[joint])*(p-Pivots[joint]);
            var q=LocalTo(a+11);
            float fall=Ease(.552f,.511f,q.y);
            float shell=.163f-Clamp((q.y-.545f)*.261f,0,.053f);
            var u=Abs(q.z-.003f)/(.121f+radius);
            float room=shell+radius+.004f-.061f*u*u;
            deficit=Max(deficit,(room-s*q.x)*(1-fall));
            if(s<0){
                var t=LocalTo(6)-new Vector3(-.115f,.609f,-.108f);
                float r=radius+.049f;
                float v=t.y/(radius+.072f),w=t.z/(radius+.055f);
                deficit=Max(deficit,r*(1-.5f*(v*v+w*w))+t.x);
            }
        }
        Check(a+5,.175f,.584f,-.063f,.016f);
        Check(a+5,.172f,.567f,-.065f,.015f);
        Check(a+5,.169f,.564f,-.053f,.013f);
        Check(a+3,.194f,.603f,-.046f,.014f);
        Check(a+4,.177f,.521f,-.054f,.011f);
        Check(a+4,.187f,.511f,-.034f,.011f);
        Check(a+4,.192f,.514f,-.011f,.011f);
        Check(a+4,.199f,.531f,.012f,.011f);
        if(deficit<=0)return;
        var q=Z(s*Min(9,deficit*185f)*Ease(.7f,.42f,lift));
        Aim(a+1,q*Orient[a+1]);
        for(int j=a+2;j<=a+5;j++)Set(j,Rot[j]);
    }

    void Tails(int s,float cheer)
    {
        int a=(s<0?Negative:Positive)+12;
        float sway=Sin(clock*2.767f+.45f*s);
        float drag=driver.w-follower.w, flick=follower.w-trailing.w;
        float spring=driver.z-follower.z;
        float lag=follower.z-trailing.z;
        // Correct the upper lock in character space so that looking into
        // a turn cannot bury both long plaits in the shoulder blades.
        float wind=pace*4.92f+run*7.03f;
        float fan=1.47f*trailing.y+2.84f*corner+.73f*sway;
        float idle=.58f*Sin(clock*1.76f+.79f*s);
        var neck=R(-1.82f-wind-(2.42f*spring+1.33f*brake)+idle,3.49f*corner,
            -.223f*fan+.749f*s);
        Aim(a,Blend(Orient[4],neck,.89f));
        Set(a+1,R(-1.273f*wind*.36f-2.89f*lag+.33f*idle-1.42f*cheer,2.36f*follower.x,
                    .723f*fan+3.62f*drag));
        Set(a+2,R(3.3f*lag-.78f*idle,1.225f*sway,
                  .792f*fan+2.615f*flick+1.14f*trailing.y));
        Set(a+3,R(3.92f*lag+.78f*sway-2.05f*brake,-2.222f*trailing.x,
                   .774f*fan+1.66f*sway+1.62f*flick));
        // Deflect the swinging upper lock when the rolled sleeve rises
        // behind the shoulder in a leaning turn.
        var cuff=.42f*Pivots[a-11]+.58f*Pivots[a-10];
        var lockMid=.76f*Pivots[a+1]+.24f*Pivots[a+2];
        float yieldAngle=5.11f*Ease(.109f,.079f,(lockMid-cuff).magnitude);
        if(yieldAngle>0) {
            Aim(a,X(-yieldAngle)*Orient[a]);
            for(int j=a+1;j<=a+3;j++)Set(j,Rot[j]);
        }
    }
    void Cloth(int s)
    {
        int a=s<0?Negative:Positive;
        
        float returnArc=Max(0,Pivots[a+7].z-Pivots[a+6].z);
        Vector3 rel=Reverse(Orient[0])*(Pivots[a+7]-Pivots[a+6]);
        float angle=Max(0,Atan2(-rel.z,-rel.y)*Rad2Deg);
        float lateral=Max(0,s*(Pivots[a+7].x-Pivots[0].x)-.079f);
        float opening=Ease(8,34,angle);
        float high=Ease(26,63,angle);
        float flutter=Sin(clock*2.38f+s*.51f);
        float pass=Ease(39,12,angle)*pace;
        Set(a+11,R(1.07f*opening-pace*1.71f-run*2.21f-.51f*flutter-28.9f*returnArc+
               pass*(2.3f+3.9f*run),
               -s*(1.38f*pace+6.73f*opening+4.39f*high),s*(.66f*pace+2.94f*opening+.305f*flutter)),
            new Vector3(s*(.0094f*opening+.0074f*high+.462f*lateral+.0021f*pass),.002f*opening,-.0063f*opening-.0037f*pass));
        int j=s<0?6:7;
        float flick=trailing.z-follower.z;
        // The tab and the bag pivot on the belt. Lift their free ends in
        // proportion to the thigh angle rather than the foot height.
        float raise=Max(0,angle-12)*(s<0?.779f+.142f*Ease(41,70,angle):.71f);
        Set(j,R(raise+.88f*flutter+1.18f*flick,
                 -2.81f*trailing.x,-.84f*flutter+2.45f*follower.y),
            new Vector3(0,.001f*opening,-.0034f*opening-.0051f*high));
    }

    // The shared cancel clock can retrace a greeting at six times its
    // normal speed. Keep the wave at its last phase and lower the elbow
    // before the upper arm, rather than rewinding several wrist beats.
    float priorCue=-1,priorBlend;
    float waveTime,waveGain,release=-1,releaseSpan;
    float LowerArm(float dt,ref float g,ref float amount)
    {
        bool restart=priorCue<0&&g>=0;
        if(restart)release=-1;
        float span=g-priorCue;
        bool rewinding=g>=0&&span<-.0001f;
        bool finishing=g>=0&&span>1.08f*dt&&span<=6.21f*dt+.0005f;
        bool fading=amount<priorBlend-.0001f&&priorCue>.19f&&priorCue<4;
        if(release<0&&dt>0&&priorCue>0&&(rewinding||finishing||fading)){
            release=0;
            waveTime=priorCue;
            waveGain=priorBlend;
            releaseSpan=.153f+.299f*Window(waveTime,.09f,.75f,3.06f,3.927f);
        }
        priorCue=g;priorBlend=amount;
        if(release<0)return 1;
        release+=dt;
        float f=Ease(0,releaseSpan,release);
        g=waveTime;
        amount=waveGain*(1-f);
        if(f>=1&&priorCue<0)release=-1;
        return 1-.586f*f;
    }

    public void Sample(float dt,Vector3 root,float yaw,Vector3 velocity,float turn,
                       IPartyGround ground,float greet,float weight,float scale=1)
    {
        Error=0;
        Advance(dt,root,yaw,velocity,turn,ground,scale);
        float g=greet;
        float amount=g<0?0:Clamp01(weight);
        float drop=LowerArm(dt,ref g,ref amount);
        float cheer=amount*Window(g,.09f,.735f,3.248f,4.123f);
        float nod=amount*(Window(g,.032f,.311f,.354f,.732f)+.87f*Window(g,2.638f,2.926f,3.04f,3.538f));
        float breath=Sin(clock*2.327f),rock=Sin(clock*1.153f+.529f);
        float glance=Window(Repeat(clock,10.32f),.884f,1.142f,1.64f,2.04f)*(1-pace)*(1-cheer);
        // Brief alertness follows the two eye cues. The lead foot stays
        // flat as weight rolls to the supporting leg; hips and shoulders
        // counter-rotate, keeping the head over the stance.
        float rest=(1-pace)*(1-cheer);
        float at=Repeat(clock,10.32f);
        float alert=Window(at,.73f,1.392f,1.68f,2.32f);
        float unload=Window(at,3.96f,4.918f,5.94f,7.1f);
        float load=rest*(.79f+.146f*rock-.28f*alert-1.36f*unload);
        float sway=driver.y;
        float stride=driver.x;
        float roll=1.09f*sway+.48f*rock+.57f*cheer+7.44f*bend+1.87f*load;
        float twist=(4.258f+1.4f*run)*stride+.612f*breath-2.27f*cheer-rest*(2.92f+.77f*alert-.89f*unload);
        float bounce=driver.z;
        float sink=.0044f+.00144f*breath+.0151f*pace+.007f*run-.0134f*bounce-
                   .0045f*run*bounce+.0068f*nod+rest*(-.00333f+.00093f*alert+.00238f*unload);
        Vector3 shift=new Vector3(.0105f*sway+.0025f*rock-.006f*cheer+.0226f*load,0,-.0043f*pace+.0028f*rock+rest*(.0012f-.0034f*alert));
        var pelvis=R(-1.04f*pace+.856f*rest,twist,roll);
        float allowed=Min(Reach(Negative+6,l.ankle,pelvis,shift),Reach(Positive+6,r.ankle,pelvis,shift));
        shift.y=Min(-sink,allowed);
        Set(0,pelvis,shift);
        Leg(-1,l);Leg(1,r);

        float lean=3.93f*pace+5.14f*run+2.87f*brake+3.245f*incline+2.45f*nod;
        float headingLead=7.047f*corner;
        Set(1,R(-lean*.66f+.373f*breath+rest*.22f,-.82f*twist+.19f*headingLead,-.69f*roll+.51f*corner+.31f*load));
        // Ribs is connected to Waist in the production armature. Axial
        // translation there would only move in the runtime, so inhale
        // through the spine and the unattached clavicle pivots instead.
        Set(2,R(-lean*.34f+.681f*breath-rest*(4.997f+1.06f*alert),-1.04f*twist+.16f*headingLead+1.56f*load,
                -.49f*roll+.794f*corner+.875f*cheer-2.16f*load));
        Set(3,R(.26f*lean-.96f*nod+2.07f*rest-.218f*breath,.19f*headingLead,.296f*rock+.576f*load));
        Set(4,R(.49f*lean-3.13f*nod+.56f*breath-.82f*cheer+rest*(1.53f+.743f*alert),
                .64f*twist+.48f*headingLead-3.29f*glance-1.57f*cheer+rest*(2.17f*unload-.806f),
                .935f*rock+.799f*corner+.48f*cheer+.47f*sway+rest*(2.07f*alert-1.68f*unload)));
        Set(5,R(.31f*rock+1.23f*pace+2.35f*run+1.38f*(driver.z-follower.z),
                1.17f*trailing.x,-.49f*breath-.93f*follower.y));
        Set(8,R(-.74f*pace-1.07f*run-.37f*breath,.864f*trailing.x,.94f*trailing.y));
        Cloth(-1);Cloth(1);
        Arm(-1,g,amount,breath,drop);Arm(1,g,amount,breath,drop);
        Tails(-1,cheer);Tails(1,cheer);
        Face(g,amount);
    }
}