using UnityEngine;
using static UnityEngine.Mathf;
using static FaultBeat;

// The first fault crossing uses the actual ledge, open shaft and shallow
// cup. No new party member is present until control returns to free roam.
public sealed partial class GalleryWalk {
    FaultTake take;
    public bool InPrologue=>take!=null;
    public float PrologueTime=>take?.time??0;
    public bool ProloguePaused=>take?.hold??false;
    public const float PrologueLength=Duration;
    public bool BeginPrologue(){
        if(InPrologue||!OnLayer||Team==null||studio||MapOpen||paused||Pulling||Cup!=RimRoute.High)return false;
        CancelSense();
        pointer=default;
        take=new FaultTake(this);
        take.Start(this);
        return true;
    }
    public void SamplePrologue(float t){
        if(take==null)return;
        if(t>=Duration){EndPrologue();return;}
        take.Frame(this,Max(0,t));
    }
    public void EndPrologue(){
        if(take==null)return;
        var past=take;
        take=null;
        past.Stop(this);
        // Reapply the unmodified free-roam motors and camera while black.
        for(int i=0;i<Members;i++){
            SetRoot(i);
            PoseMember(i,0,0);
        }
        BindTeam();focus.Apply();
        MarkArrival();FrameLandscape();
        pointer=default;
    }
    bool PrologueInput(float dt){
        if(!InPrologue){
            return !Application.isBatchMode&&Application.isFocused&&Input.GetKeyDown(KeyCode.F8)&&BeginPrologue();
        }
        if(Application.isBatchMode||!Application.isFocused)return true;
        if(Input.GetKeyDown(KeyCode.N))RimMusic.Toggle();
        if(Input.GetKeyDown(KeyCode.Escape)){EndPrologue();return true;}
        if(Input.GetKeyDown(KeyCode.Space))take.hold=!take.hold;
        if(take.hold)return true;
        // Only the covered opening needs to wait for the first stream.
        if(take.time==0&&!layer.Ready&&Time.unscaledTime-arrivalClock<1.3f){FrameLandscape();return true;}
        SamplePrologue(take.time+Min(.075f,dt));
        return true;
    }

    sealed class FaultTake {
        readonly Vector3 ledge,land,forward,right,anchor,view;
        readonly Quaternion frame,viewQ;
        readonly float fov,near,baseTime;
        readonly bool previousLight;
        readonly ExpeditionActor reg,riko;
        readonly FaultMouth mouth;
        static Vector3 Up=>Vector3.up;
        public float time;
        public bool hold;
        public FaultTake(GalleryWalk g){
            land=RimRoute.FaultLanding;
            float s=Descent.At(land.x,land.z,0);
            forward=-Descent.Out(s);
            right=Vector3.Cross(forward,Up).normalized;
            ledge=RimRoute.BankHook(s)+forward*6;
            frame=Quaternion.LookRotation(-forward,Up);
            anchor=ledge+frame*FaultMouth.Hold;
            reg=(ExpeditionActor)g.guests[1];
            riko=(ExpeditionActor)g.guests[2];
            previousLight=g.focus.incident;
            view=g.transform.position;viewQ=g.transform.rotation;
            fov=g.lens.fieldOfView;near=g.lens.nearClipPlane;baseTime=g.focus.time;
            mouth=new FaultMouth(g.lens,ledge,frame,land);
        }
        public void Start(GalleryWalk g){
            g.lens.nearClipPlane=.035f;
            g.Member(0).gameObject.SetActive(false);
            g.focus.subject=reg.transform;
            g.focus.Companions(riko.transform,g.Member(0),1);
            g.PaintStatus(default,0,0);
            g.ShowCups();
            Frame(g,0);
        }
        public void Dispose()=>mouth.Dispose();
        public void Stop(GalleryWalk g){
            Dispose();g.focus.incident=previousLight;g.ApplySun();
            g.rim?.Stow();
            g.Member(0).gameObject.SetActive(true);
            g.lens.nearClipPlane=near;g.lens.fieldOfView=fov;
            g.transform.SetPositionAndRotation(view,viewQ);
        }
        // Integral of a smooth velocity envelope. The reel accelerates,
        // pays out, brakes, then keeps a little speed for the knee catch.
        static float Ramp(float t,float span){
            float x=Clamp01(t/span);
            return span*x*x*x*(1-.5f*x)+Max(0,t-span);
        }
        static float Fall(float t,float height){
            const float d=Contact-Release,up=3.84f,brake=3.34f,end=1.66f;
            float u=Clamp(t-Release,0,d);
            float v=(height-.5f*end*brake)/(d-.5f*(up+brake));
            return Clamp01((Ramp(u,up)*v-Ramp(u-(d-brake),brake)*(v-end))/height);
        }
        Vector3 Offset(float x,float y,float z)=>x*right+y*Up+z*forward;
        public void Frame(GalleryWalk g,float t){
            time=t;
            var b=new FaultBeat(t);
            float yaw=Sin((t-10)*1.57f)*b.air;
            float u=Fall(t,ledge.y-land.y);
            float arch=Pulse(9.23f,9.66f,10.21f,t);
            float sway=Sin(PI*u);
            float leap=E(9.39f,10.32f,t);
            var foot=Vector3.Lerp(ledge,land,u)+
                Offset(-.08f*(1-u)+.64f*sway*Cos(4.9f*u),
                      .192f*arch,(1-u)*(-.31f+1.82f*leap+.27f*Sin(4.69f*(t-Release))*E(Release,10.9f,t)*Exp(-Max(0,t-Release)*.79f)));
            var end=Vector3.ProjectOnPlane(RimRoute.Sight(RimRoute.High,land),Up).normalized;
            var facing=Quaternion.Slerp(frame,Quaternion.LookRotation(-end),E(16.44f,18.39f,t));
            // Turn into the hold off camera. The boots stop turning before contact.
            float pivot=E(5.83f,6.74f,t)*(1-E(17.57f,18.56f,t));
            var rot=facing*Quaternion.Euler(0,14*yaw-11*pivot,0);
            reg.transform.SetPositionAndRotation(foot,rot);
            // Use the cup vista to bridge the move from standing to carrying.
            // After the catch, bring her out to the side *before* her feet plant.
            float pickup=E(5.23f,6.68f,t);
            float place=E(18.94f,19.53f,t);
            float wobble=Sin(2.29f*t)*b.air;
            var side=new Vector3(.469f,0,.034f);
            var carry=new Vector3(.174f+.043f*(1-b.lift)+.007f*wobble,0,-.177f-.012f*wobble);
            side=Vector3.Lerp(Vector3.Lerp(side,carry,pickup),new Vector3(.409f,0,-.068f),place);
            side.y=b.lift*(.081f+.008f*wobble-.041f*b.brace);
            riko.transform.SetPositionAndRotation(foot+rot*side,rot*Quaternion.Euler(0,44*pickup-39*place,0));
            reg.FaultBody(b);riko.FaultBody(b);
            var cuff=reg.FaultHold(riko,b,anchor,out var palm);
            riko.FaultHold(reg,b,anchor,out _);
            g.rim.Sling(cuff,palm);
            Compose(g,foot,end,t);
            mouth.Sample(t);
            g.focus.time=baseTime+t;
            // Keep dappled ground lighting out of the fast airborne shots.
            g.focus.incident=previousLight&&(t<11.32f||t>=17.49f);
            g.focus.Apply();
            g.FrameLandscape();
            // Cool reflected light within the cleft gives way to morning
            // in the hot mist. Do not disturb the player's expedition clock.
            var sun=Shader.GetGlobalVector("_ReachDay");
            sun.w*=1-.81f*b.wind;
            Shader.SetGlobalVector("_ReachDay",sun);
            if(g.daylight)g.daylight.shadowStrength=g.shadowDepth*(1-.84f*b.wind)*(1-.53f*g.Trip.Clock.Spectrum(1).x);
            float depth=1-E(10.26f,16.8f,t);
            float reveal=Pulse(5.01f,5.26f,7.25f,t)+.66f*Pulse(10.85f,12.52f,13.22f,t);
            var fog=Shader.GetGlobalVector("_ReachFog");
            Shader.SetGlobalVector("_ReachFog",Vector4.Lerp(fog,new Vector4(.138f,.302f,.333f,.0033f-.0017f*reveal),depth));
            Shader.SetGlobalVector("_DayCycle",Vector4.Lerp(g.Trip.Clock.Spectrum(1),new Vector4(.47f-.343f*reveal,0,.04f,0),depth));
        }

        void Compose(GalleryWalk g,Vector3 feet,Vector3 end,float t){
            void Look(Vector3 from,Vector3 at,float angle,float cant=0){
                var look=Quaternion.LookRotation(at-from,Up)*Quaternion.Euler(0,0,cant);
                g.transform.SetPositionAndRotation(from,look);
                float ratio=Min(1,g.lens.aspect/1.66f);
                g.lens.fieldOfView=2*Rad2Deg*Atan(Tan(angle*Deg2Rad*.5f)/ratio);
            }
            var mid=(reg.transform.position+riko.transform.position)*.5f;
            if(t<2.78f){
                float p=E(-1.1f,3.64f,t);
                Look(ledge+Offset(-.42f+p*.33f,1.12f+.72f*p,-3.51f+p*1.79f),
                     ledge+Offset(.23f,.853f-.28f*p,.04f),48-4*p);
            }else if(t<5.02f){
                float p=E(2.17f,5.72f,t);
                Look(mid+Offset(-.214f+.32f*p,.84f+.104f*p,1.33f-.19f*p),
                     mid+Offset(.022f,.832f,.02f),31-2*p);
            }else if(t<6.93f){
                float p=E(4.61f,8.21f,t);
                // The wall curls around the well. Bank the view so the lip
                // reads in silhouette against the cups far below the pair.
                var pos=ledge+frame*new Vector3(11.57f-p*2.6f,5.86f-5.38f*p,-5.31f-p*1.89f);
                var dir=new Vector3(-.203f,-1,.315f-p*.217f);
                var horizon=new Vector3(-.765f,0,-.697f);
                g.transform.SetPositionAndRotation(pos,frame*Quaternion.LookRotation(dir,horizon));
                float ratio=Min(1,g.lens.aspect/1.66f);
                g.lens.fieldOfView=2*Rad2Deg*Atan(Tan((61-2*p)*Deg2Rad*.5f)/ratio);
            }else if(t<9.44f){
                float p=E(7.86f,8.63f,t);
                float dolly=E(6.55f,9.64f,t);
                Look(ledge+Offset(.82f-.62f*dolly,.81f+.29f*p,1.52f+1.34f*p),
                     ledge+Offset(.085f-.34f*p,.712f+.59f*p,-.26f+.40f*p),30+18*p,2*p);
            }else if(t<11.32f){
                float p=(t-9.44f)/1.88f;
                Look(ledge+Offset(-2.32f-.65f*p,-.18f-3.52f*p,2.60f+1.96f*p),
                    mid+Offset(0,.72f-.29f*p,.11f),36+6*p,-3.5f*p);
            }else if(t<13.1f){
                float p=(t-11.32f)/1.78f;
                var eye=mid+Offset(.96f+.83f*p,.86f+p*p*11.6f,-.71f-p*.28f);
                Look(eye,mid+Offset(-.19f-.55f*p,.72f,1.09f*p),54,-4-8*p);
            }else if(t<15.70f){
                float p=E(12.85f,16,t);
                var pos=mid+Offset(.57f-1.24f*p,1.10f-.44f*p,1.48f+.31f*p);
                Look(pos,mid+Offset(0,.685f,.021f),37-6*p,6-9*p);
            }else if(t<17.49f){
                float p=(t-15.70f)/1.79f;
                Look(mid+Offset(-4.55f-1.4f*p,5.33f+1.32f*p,-3.72f+p),
                    mid+Offset(.14f,.36f,1.44f),58-5*p,-6+4*p);
            }else if(t<19.84f){
                float p=E(17.49f,18.72f,t);
                float impact=Pulse(18.59f,18.72f,19.13f,t);
                float pan=(t-17.49f)/2.35f;
                var front=Quaternion.AngleAxis(17-29*pan,Up)*end;
                Look(land+front*(2.82f-.66f*pan)+Up*(.29f+.27f*pan-.04f*impact),
                     mid+Up*(.52f+.08f*impact+.12f*(1-p)),36+5*p,-1.8f*(1-p));
            }else{
                float p=E(19.31f,23.8f,t);
                var lateral=Vector3.Cross(end,Up);
                Look(land-end*(1.42f+p*2.62f)+Up*(1.08f+1.06f*p)+lateral*(.62f-.6f*p),
                     land+Up*(.831f-.44f*p)+lateral*.28f+end*(.78f+2.3f*p),41+7*p);
            }
        }
    }
}
