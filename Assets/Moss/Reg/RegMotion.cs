using UnityEngine;
using static UnityEngine.Mathf;

// Reg's bind pivots are aligned to the character root. This solver consumes
// measured travel. It does not advance on its own when the scene is paused.
// All angles are in degrees. In his local frame -Z is forward, +Y is up.
public sealed class RegMotion {
    public const int Count=41;
    public readonly Vector3[] pivot;
    public readonly int[] parent;
    public readonly Vector3[] local=new Vector3[Count],point=new Vector3[Count];
    public readonly Quaternion[] joint=new Quaternion[Count],orientation=new Quaternion[Count];
    public readonly Matrix4x4[] palette=new Matrix4x4[Count];
    public Vector4 features;
    public Vector3 footLeft,footRight;
    public float errLeft,errRight;
    public Vector2 air { get;private set; }
    public float cycle,clock;
    float walk,run,speed,bank,turnSpeed,drift,breeze,train,lag;
    IPartyGround ground;
    Vector3 origin;
    Quaternion heading;
    float unitScale=1;
    const float tau=6.28318530718f;
    public RegMotion(Vector3[] bind,int[] parents){
        pivot=bind;parent=parents;
    }
    static float Ease(float a,float b,float t){
        float v=Clamp01((t-a)/(b-a));
        return v*v*(3-2*v);
    }
    static float Beat(float t,float a,float b,float c,float d)=>Ease(a,b,t)*Ease(d,c,t);
    static float Approach(float v,float target,float rate,float dt)=>v+(target-v)*(1-Exp(-dt*rate));
    // Quaternion helpers keep the offline numeric probe and game bit-identical.
    static Quaternion Norm(Quaternion a){
        float d=1f/Sqrt(a.x*a.x+a.y*a.y+a.z*a.z+a.w*a.w);
        return new Quaternion(a.x*d,a.y*d,a.z*d,a.w*d);
    }
    static Quaternion Invert(Quaternion a)=>new Quaternion(-a.x,-a.y,-a.z,a.w);
    static Quaternion X(float a)=>new Quaternion(Sin(a*.5f*Deg2Rad),0,0,Cos(a*.5f*Deg2Rad));
    static Quaternion Y(float a)=>new Quaternion(0,Sin(a*.5f*Deg2Rad),0,Cos(a*.5f*Deg2Rad));
    static Quaternion Z(float a)=>new Quaternion(0,0,Sin(a*.5f*Deg2Rad),Cos(a*.5f*Deg2Rad));
    static Quaternion Q(float x,float y,float z)=>Y(y)*X(x)*Z(z);
    // Millimetre pivots follow the oblique knuckle axis of the bind palm.
    static Quaternion Flex(float side,float degrees){
        float h=degrees*.5f*Deg2Rad;
        float scale=Sin(h);
        return Norm(new Quaternion(.219863f*scale,.10364f*side*scale,-.97001f*side*scale,Cos(h)));
    }
    static Quaternion Arc(Vector3 a,Vector3 b){
        a=a.normalized;b=b.normalized;
        float k=1f+Vector3.Dot(a,b);
        if(k<.000001f){
            Vector3 n=Vector3.Cross(a,Abs(a.y)>.91f?Vector3.right:Vector3.up).normalized;
            return new Quaternion(n.x,n.y,n.z,0);
        }
        Vector3 v=Vector3.Cross(a,b);
        return Norm(new Quaternion(v.x,v.y,v.z,k));
    }
    static Quaternion Sweep(Quaternion a,Quaternion b,float t){
        float k=a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w;
        float j=k<0?-t:t;
        return Norm(new Quaternion((1-t)*a.x+j*b.x,(1-t)*a.y+j*b.y,(1-t)*a.z+j*b.z,(1-t)*a.w+j*b.w));
    }
    static Vector3 Project(Vector3 d,Vector3 axis)=>d-axis*Vector3.Dot(d,axis);
    static Quaternion Map(Vector3 a,Vector3 b,Vector3 x,Vector3 y){
        x=x.normalized;
        Quaternion align=Arc(a,x);
        return Arc(Project(align*b,x),Project(y,x))*align;
    }
    static Matrix4x4 Basis(Quaternion rot,Vector3 offset){
        Matrix4x4 m=default;
        Vector3 r=rot*Vector3.right,u=rot*Vector3.up,v=rot*Vector3.forward;
        m.m00=r.x;m.m10=r.y;m.m20=r.z;
        m.m01=u.x;m.m11=u.y;m.m21=u.z;
        m.m02=v.x;m.m12=v.y;m.m22=v.z;
        m.m03=offset.x;m.m13=offset.y;m.m23=offset.z;m.m33=1f;
        return m;
    }
    void Set(int b,Quaternion localQ,Vector3 extra=default){
        int k=parent[b];
        joint[b]=localQ;
        if(k<0){
            local[b]=point[b]=pivot[b]+extra;
            orientation[b]=localQ;
        }else{
            local[b]=pivot[b]-pivot[k]+extra;
            point[b]=point[k]+orientation[k]*local[b];
            orientation[b]=orientation[k]*localQ;
        }
        palette[b]=Basis(orientation[b],point[b]-orientation[b]*pivot[b]);
    }
    void Aim(int i,Quaternion rotation,Vector3 shift=default){
        Quaternion unparent=Invert(orientation[parent[i]]);
        Set(i,unparent*rotation,unparent*shift);
    }
    Vector3 End(int i){
        int k=parent[i];return point[k]+orientation[k]*(pivot[i]-pivot[k]);
    }
    struct Step {
        public Vector3 anchor,sole;
        public Quaternion soleQ;
        public float toe,air,stride,stage;
    }
    // Terrain is sampled under the actual rounded sole, not at the shin axis.
    float Floor(Vector3 p){
        if(ground==null)return 0;
        return Clamp((ground.Height(origin+heading*(p*unitScale))-origin.y)/unitScale,-.315f,.315f);
    }
    // Heel, toe and their bevels use the corresponding landmarks on Boot • sole.
    // Y is the distance up from the tangent plane. Z is relative to its centre.
    static readonly Vector3[] ring={
        new Vector3(0,0,-.083f),new Vector3(.039f,0,-.061f),
        new Vector3(.053f,0,0),new Vector3(.039f,0,.061f),
        new Vector3(0,0,.083f),new Vector3(-.039f,0,.061f),
        new Vector3(-.053f,0,0),new Vector3(-.039f,0,-.061f),Vector3.zero,
        new Vector3(0,.002f,-.094f), new Vector3(0,.005f,-.1035f),
        new Vector3(0,.010f,-.1065f),new Vector3(0,.002f,.088f)
    };
    Step Foot(int s,int i){
        float phase=cycle+(s>0?.5f:0);phase-=Floor01(phase);
        float stance=.565f-.205f*run;
        float t=Clamp01((phase-stance)/(1-stance));
        float leg=Sin(PI*Ease(-.114f,.947f,t))*Ease(0,.128f,t);
        float sweep=phase-.5f*stance-Ease(0,1,t);
        float advance=walk*(.651f+.28f*run)*sweep;
        // Keep the support sole forward and the loose one slightly turned
        // out. The offsets depend on motion, never on a breathing cycle.
        float rest=1-walk;
        float offset=-s*.037f*rest;
        float side=s*(.1012f-walk*.009f+leg*.0034f)+.007f*bank+(.004f*s-.003f)*rest;
        float lift=leg*(.061f+.091f*run);
        Vector3 sole=new Vector3(side,0,advance-.024f+offset);
        // Follow the path motor during a rapid about-face. The outside boot
        // leads the new heading while both tracks retain a positive separation.
        float headingOffset=-4.3545f*s-3.2f*bank+rest*(s<0?7.8f:-.64f);
        Quaternion yaw=Y(headingOffset);
        Vector3 x=yaw*Vector3.right*.051f,z=yaw*Vector3.forward*.078f;
        float a=Clamp((Floor(sole+x)-Floor(sole-x))/.102f,-.52f,.52f);
        float b=Clamp((Floor(sole+z)-Floor(sole-z))/.156f,-.61f,.61f);
        Quaternion angle=yaw*Arc(Vector3.up,new Vector3(-a,1,-b));
        float heel=walk*(5.8f*Ease(.119f,0,phase)+7.4f*Ease(.69f,.967f,t)-1.6f*Ease(.967f,1,t));
        float roll=walk*Ease(stance-.091f,stance+.049f,phase)*Ease(.642f,.271f,t);
        float pitch=heel-roll*(12.7f+15.9f*run);
        angle=angle*X(pitch);
        Quaternion localYaw=Y(-s*4.3545f);
        Quaternion q=angle*Invert(localYaw);
        Vector3 centre=localYaw*new Vector3(0,-.099f,-.029f);
        float toe=roll*(4.8f+4f*run);
        Quaternion toeTurn=X(toe);
        Vector3 hinge=pivot[i+3]-pivot[i+2]-centre;
        float high=-1000;
        for(int j=0;j<ring.Length;j++){
            Vector3 tap=localYaw*ring[j];
            float flex=Ease(-.019f,-.060f,ring[j].z);
            if(flex>0&&toe>0)tap+=flex*(hinge+toeTurn*(tap-hinge)-tap);
            Vector3 v=q*tap;
            high=Max(high,Floor(sole+v)-v.y);
        }
        sole.y=high+lift;
        return new Step{sole=sole,soleQ=q,anchor=sole-q*centre,air=lift,
            toe=toe,stride=advance,stage=t};
    }
    static int Floor01(float t)=>(int)t;
    float RequiredDrop(int h,Step boot){
        Vector3 hips=End(h);
        float length=(pivot[h+1]-pivot[h]).magnitude+(pivot[h+2]-pivot[h+1]).magnitude-(.00039f+.00121f*walk);
        Vector3 d=hips-boot.anchor;
        return d.y-Sqrt(Max(.036f,length*length-d.x*d.x-d.z*d.z));
    }
    float Plant(int h,int s,Step boot){
        Vector3 root=End(h),v=boot.anchor-root;
        Vector3 upper=pivot[h+1]-pivot[h],lower=pivot[h+2]-pivot[h+1];
        Vector3 n=v.normalized;
        float span=Max(.015f,v.magnitude);
        float along=(upper.sqrMagnitude-lower.sqrMagnitude+span*span)*.5f/span;
        Vector3 bend=Project(new Vector3(.043f*s,0,-1),n).normalized;
        Vector3 knee=n*along+bend*Sqrt(Max(0,upper.sqrMagnitude-along*along));
        Aim(h,Arc(upper,knee));
        Aim(h+1,Arc(lower,v-knee));
        Aim(h+2,boot.soleQ);
        Set(h+3,X(boot.toe));
        Vector3 slip=point[h+2]-boot.anchor;
        if(s<0)footLeft=boot.sole+slip;else footRight=boot.sole+slip;
        return slip.magnitude;
    }
    void Legs(Step a,Step b,float phase,float breath,float gesture){
        float cross=Sin(phase-.16f);
        // A quiet contrapposto. Each knee is still solved to its own heel.
        float rest=(1-walk)*(1-gesture);
        float settle=Sin(clock*.823f-.72f);
        float hipShift=.007f-.021f*walk*cross-.007f*gesture+rest*(.018f+.0021f*settle);
        float bob=walk*(-.017f-.008f*run-(.013f+.013f*run)*Cos(2*phase-.44f-1.7f*run));
        float support=(a.sole.y-a.air+b.sole.y-b.air)*.5f;
        float lean=(b.sole.y-b.air-a.sole.y+a.air)*74f;
        Vector3 displacement=new Vector3(hipShift,-.00142f+.00072f*breath+support+bob,.0015f+walk*.009f-.008f*rest);
        Quaternion pelvis=Q(-1.35f*walk,1.4f*(1-walk)-5.1f*Cos(phase)*walk+rest*(3.24f+.38f*settle),
            -.42f-2.74f*cross*walk+Clamp(lean,-6,6)+.97f*gesture+rest*(2.36f+.207f*settle));
        Set(0,pelvis,displacement);
        float d=Max(RequiredDrop(5,a),RequiredDrop(9,b));
        float lower=(d+Sqrt(d*d+.000008f+.000036f*walk))*.5f;
        Set(0,pelvis,displacement-Vector3.up*lower);
        errLeft=Plant(5,-1,a);errRight=Plant(9,1,b);
    }
    static float Blink(float time,float t)=>Beat(time,t-.089f,t,t+.024f,t+.152f);
    void Body(float phase,float breath,float talk,float wave,float cue){
        float twist=walk*Cos(phase-.114f);
        float tilt=walk*Sin(phase-.1f);
        float bent=-(4.35f+5.99f*run)*walk+breath*.61f-.52f;
        float rest=(1-walk)*(1-talk);
        float settle=Sin(clock*.823f-.72f);
        Aim(1,Q(.47f*bent-.69f*rest,.91f+twist*2f,.71f*rest-.38f-.63f*tilt+bank*2.3f));
        Aim(2,Q(bent-1.43f*rest,1.47f+twist*5.91f-9.5f*wave-rest*(4.71f+.64f*settle),
            -.41f-1.27f*tilt+bank*5.11f-1.3f*wave-rest*(2.05f+.25f*settle)),
            new Vector3(0,breath*.00241f,0));
        Aim(3,Q(.4f*bent,1.5f+twist*2.2f+bank*3.41f,-1.21f+bank*3.41f+.619f*tilt));
        float nod=Beat(cue,.45f,.77f,.823f,1.16f)*talk;
        float look=Sin(.872f*clock-.31f);
        float idle=1-walk;
        Aim(4,Q(.071f*breath+.3f*bent-.782f+.391f*look-4.12f*nod+2.7f*talk+
                .76f*walk*Cos(2*phase-.86f),
            (2.02f+1.74f*look)*idle+twist*1.29f+bank*6.19f-3.86f*wave,
            -1.99f*idle+.736f*Sin(.964f*clock)+bank*3.34f+tilt*.816f+4.3f*talk));
        float tick=clock-8.717f*Floor01(clock/8.717f);
        float blink=Max(Blink(tick,2.96f),Blink(tick,7.873f))*(1-talk);
        blink=Max(blink,Max(Blink(cue,.688f),Blink(cue,3.223f))*talk);
        float mouth=talk*(.685f+.264f*Beat(cue,.756f,1.095f,1.373f,1.847f)+
                    .202f*Beat(cue,1.98f,2.24f,2.433f,2.75f));
        features=new Vector4(blink,mouth,.026f*look*idle-.024f*wave+.082f*bank,
            -.019f*tilt-.031f*talk+.013f*Sin(clock*1.71f));
    }
    void Arm(int side,float phase,float breath,float talk,float wave,float cue){
        int j=side<0?13:19;
        float swing=walk*side*Cos(phase-.085f);
        float rise=side<0?wave:0;
        float rest=(1-walk)*(1-talk);
        float drift=Sin(clock*1.657f-.63f*side);
        float shrug=.0018f*breath-.0038f+.0049f*rise-.0016f*side*rest;
        float forward=12.75f+13.39f*run;
        float turn=(2.08f+4.24f*run)*walk;
        float upper=swing*forward-1.43f+.93f*breath-side*.74f;
        float lower=swing*(12.95f+12.1f*run)+3.5f+run*24f+Max(0,swing)*(6.21f+3.79f*run);
        float adjust=Clamp((.107f-side*(End(j).x-point[0].x))*178f,0,8.78f);
        // The long cylinder hangs almost straight while the shoulders
        // counter the pelvis. A little lag separates the two loose wrists.
        upper+=rest*(-1.45f+side*2.78f+.49f*drift);
        lower+=rest*(1.22f+side*3.61f+.78f*drift);
        float tuck=rest*(1.3f+.34f*side);
        Quaternion a=Q(upper,side*turn,side*(.962f+walk*1.96f+.26f*breath+adjust+tuck));
        Quaternion b=Q(lower-.49f*breath,-side*turn*.138f,
            side*(-.89f+walk*1.5f+adjust-rest*(3.14f+.482f*side)));
        Quaternion hand=b*Q(-3.72f-run*5.5f+rest*(-1.74f+side*2.62f+.93f*drift),
            side*(-3.6f+12.4f*run+rest*(6.69f+side*5.12f)),side*(1.4f+breath*.61f-.42f*rest));
        if(rise>0){
            float moving=Beat(cue,1.33f,1.73f,2.56f,3.01f);
            float swingHand=moving*Sin((cue-1.473f)*tau*1.624f);
            Vector3 elbow=new Vector3(-.096f,-.084f+.007f*moving,-.109f);
            Vector3 wrist=new Vector3(-.089f+.016f*swingHand,.171f,-.098f);
            Quaternion u=Arc(pivot[j+1]-pivot[j],elbow);
            Quaternion v=Arc(pivot[j+2]-pivot[j+1],wrist);
            a=Sweep(a,u,Ease(.0f,.823f,rise));
            b=Sweep(b,v,Ease(.118f,.969f,rise));
            var d=new Vector3(-.135f+.325f*swingHand,1,-.124f);
            var palm=Map(new Vector3(-.033f,-.994f,-.099f),new Vector3(.975f,.054f,-.219f),d,Vector3.back);
            hand=Sweep(hand,Sweep(v,palm,Ease(.301f,.943f,rise)),Ease(.121f,.972f,rise));
        }
        // Slide along the clavicle as the collar bone turns. The hard
        // telescoping band stays on the outer side of the armpit.
        float release=.0072f+.0039f*Abs(bank);
        Aim(j,a,new Vector3(side*release,shrug-.0021f,0));
        Aim(j+1,b);
        Aim(j+2,hand);
        float curl=(.71f*breath-1.43f*walk)*(1-rise);
        float relax=(1-run)*(1-rise)*(1-.62f*walk);
        Set(j+3,Flex(side,curl+39.1f*run-4.87f*rise+relax*(6.53f-2.02f*side+.62f*drift)));
        Set(j+4,Flex(side,curl+47.2f*run-6.12f*rise+relax*(7.62f-2.27f*side)));
        Set(j+5,Q(-4.31f*rise,side*(4.86f*rise-15.72f*run-relax*(4.25f-side)),
            -side*(run*2.47f+.67f*relax)));
    }
    void Cloth(int s,float phase,float breath,float wave,Step foot){
        int j=s<0?13:19;
        int t=s<0?25:28;
        int c=s<0?33:37;
        float beat=walk*s*Cos(phase-.085f);
        float rise=s<0?wave:0;
        float wind=Sin(clock*2.17f+.411f*s);
        float back=Max(0,-beat);
        
        // The red-lined shoulder cape and the two braids never share a joint.
        // Raise the yoke with the upper arm, clear the returning elbow with
        // the side seam and counter-swing the hem against the stride.
        if(s<0){
            Set(31,Q(-.81f-6.1f*train-3.41f*run+.36f*breath,2.38f*lag,.32f*wind));
            Set(32,Q(-.35f-1.71f*train-3.4f*run-1.9f*breeze+.46f*wind,1.47f*lag,.49f*breath));
        }
        float reach=Ease(.11f,.719f,rise);
        Quaternion carry=Sweep(orientation[2],orientation[j],.94f-.34f*reach-.122f*walk)*Z(1.34f*s);
        Vector3 shoulder=point[j]+carry*(pivot[c]-pivot[j])-End(c);
        // Let the cap hang lower when the upper arm clears the opening.
        // A greeting interrupted by a step needs more lateral clearance
        // than a still greeting because the torso turns under the yoke.
        Aim(c,carry,shoulder+new Vector3((.015f+.010f*walk)*s,.009f+.010f*walk,.031f)*reach);
        float sail=1.24f+train*2.61f;
        // Moving air catches the wider side panel as the fist comes back.
        // The elbow shapes it first and the far hem follows one beat later.
        float give=.006f+.017f*walk+.036f*back+.018f*rise;
        float room=.004f+.012f*walk+.011f*back+.012f*rise;
        Aim(c+1,Q(-6.46f*train-5.98f*run-3.76f*back-6.47f*rise,
            -s*2.15f*back+lag*.71f,s*sail),new Vector3(s*room,0,give));
        float eddy=Sin(clock*1.318f+1.08f*s-.867f);
        Set(c+2,Q(.34f+2.23f*beat+.85f*wind-3.75f*run-2.17f*breeze+1.31f*eddy,lag*2.5f+1.57f*wind,
            s*.76f*breath+lag*1.44f-s*.4f*sail+.77f*eddy));
        Set(c+3,Q(-3.97f*beat+wind-3.3f*train+1.1f*eddy,lag*1.73f-.99f*eddy,-s*wind*1.32f));
        // Predict the necessary sweep from the actual knee, not the boot:
        // in recovery the shin is still behind while the knee is foremost.
        int h=s<0?5:9;
        Vector3 knot=End(t);
        float knee=point[h+1].z;
        float riseAtKnee=(knot.z-knee+.059f)*111f;
        float riseAtThigh=(knot.z-(knee+point[h].z)*.5f+.099f)*145f;
        float pitch=Max(0,Max(riseAtKnee,riseAtThigh));
        float driftSide=Sin(phase*2-.371f)*walk;
        pitch+=.72f+.49f*breath+train*1.88f+run*1.87f;
        Aim(t,Q(pitch,-s*(.73f*breath+1.21f*walk),lag*1.58f+s*(.54f*train+rise*.81f)));
        Set(t+1,Q(-.66f*wind+1.71f*run+1.71f*driftSide,
            lag*2.84f,s*(-.82f*wind-.91f*run)+1.84f*lag));
        Set(t+2,Q(-.74f*breath-2.06f*train+2.15f*driftSide,.81f*wind,
            lag*1.84f-s*.51f*wind));
    }
    public void Reset(){
        cycle=clock=walk=run=speed=bank=turnSpeed=drift=breeze=train=lag=0;
    }
    public void Advance(float dt,Vector3 root,Quaternion yaw,Vector3 velocity,float turn,
        IPartyGround surface,float greet,float weight,float scale=1f){
        dt=Clamp(dt,0,.1875f);
        clock+=dt;
        ground=surface;origin=root;heading=yaw;
        unitScale=Max(Abs(scale),.001f);
        float measured=Sqrt(velocity.x*velocity.x+velocity.z*velocity.z)/unitScale;
        speed=Approach(speed,measured,21.6f,dt);
        walk=Approach(walk,Clamp01(speed/.754f),17.7f,dt);
        run=Approach(run,Ease(.84f,1.55f,speed),14.6f,dt);
        turnSpeed=Approach(turnSpeed,Clamp(turn/278f,-1,1),12.3f,dt);
        bank=Approach(bank,turnSpeed,13.54f,dt);
        lag=Approach(lag,-turnSpeed,6.76f,dt);
        train=Approach(train,walk,8.57f,dt);
        float length=(.651f+.28f*run)*Max(.492f,walk);
        cycle+=dt*Min(2.16f,measured/length);
        cycle-=Floor01(cycle);
        float phase=tau*cycle;
        float breath=Sin(clock*2.046f-.22f);
        breeze=Approach(breeze,Sin(phase*2-1.22f)*train,11.92f,dt);
        float talk=weight*Beat(greet,.16f,.87f,2.79f,3.58f);
        float wave=weight*Beat(greet,.41f,1.48f,2.82f,3.989f);
        Step a=Foot(-1,5),b=Foot(1,9);
        air=new Vector2(a.air,b.air);
        Legs(a,b,phase,breath,talk);
        Body(phase,breath,talk,wave,greet);
        Arm(-1,phase,breath,talk,wave,greet);
        Arm(1,phase,breath,talk,wave,greet);
        Cloth(-1,phase,breath,wave,a);
        Cloth(1,phase,breath,wave,b);
    }
}
