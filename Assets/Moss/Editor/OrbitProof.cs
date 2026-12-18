using System;
using UnityEngine;
using static UnityEngine.Mathf;

// Batch-only numerical checks. Exercise the shipped arm and the collidable
// terrain, independent of renderer timing and input devices.
public static class OrbitProof {
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Check(Opening.Check(false).GetComponent<Camera>(),new TrailGround());
    }

    public static void Sweep(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        Execute(Opening.Check(false).GetComponent<Camera>(),new TrailGround(),true);
    }

    public static void Check(Camera lens,TrailGround ground)=>Execute(lens,ground,false);

    static void Execute(Camera lens,TrailGround ground,bool sweep){
        // Never disturb a running shot, including the original lens's auto-aspect.
        var holder=new GameObject("Orbit test"){hideFlags=HideFlags.HideAndDontSave};
        holder.SetActive(false);
        try{
            var cam=holder.AddComponent<Camera>();
            cam.nearClipPlane=lens.nearClipPlane;
            var other=new GameObject("Orbit return lens"){hideFlags=HideFlags.HideAndDontSave};
            other.transform.SetParent(holder.transform,false);
            var replacement=other.AddComponent<Camera>();
            replacement.nearClipPlane=cam.nearClipPlane;
            Debug.Log(Audit(cam,ground,replacement));
            if(sweep)Debug.Log(Pressure(cam,ground));
        }finally{
            UnityEngine.Object.DestroyImmediate(holder);
        }
    }

    static void Need(bool ok,string what){
        if(!ok)throw new InvalidOperationException("Orbit: "+what);
    }

    static string Audit(Camera cam,TrailGround ground,Camera replacement){
        int frames=0;
        float nearest=99,lowest=1,highest=0,peakMove=0,peakTilt=0;
        var rig=new OrbitRig(cam,ground);
        var tr=cam.transform;
        Vector3 At(float x,float z)=>new Vector3(x,ground.Height(x,z),z);
        void Inspect(Vector3 feet,float yaw){
            frames++;
            Vector3 eye=tr.position;
            Vector3 ankle=cam.WorldToViewportPoint(feet);
            Vector3 crown=cam.WorldToViewportPoint(feet+1.21f*Vector3.up);
            Vector3 aim=feet+.78f*Vector3.up-eye;
            float bearing=Atan2(tr.forward.x,tr.forward.z)*Rad2Deg;
            Need(!cam.orthographic&&float.IsFinite(eye.sqrMagnitude)&&Abs(tr.right.y)<.0001f,"projection or roll");
            Need(cam.fieldOfView>44.9f&&cam.fieldOfView<105f,"invalid field of view "+cam.fieldOfView);
            Need(Abs(DeltaAngle(rig.Yaw,yaw))<.015f&&Abs(DeltaAngle(bearing,yaw))<.015f,"manual azimuth");
            Need(ankle.y>.008f&&crown.y<.992f&&ankle.z>.1f&&crown.z>.1f,"framing at "+feet+" yaw "+yaw);
            Need(Abs(ankle.x-.5f)<.16f&&Abs(crown.x-.5f)<.16f,"horizontal drift");
            float tangent=Tan(.5f*cam.fieldOfView*Deg2Rad);
            float corner=cam.nearClipPlane*Sqrt(1+tangent*tangent*(1+cam.aspect*cam.aspect));
            float distance=aim.magnitude;
            Need(ground.CameraDistance(eye,aim.normalized,.01f,corner)>=.0099f,"near plane");
            Need(ground.CameraDistance(eye,aim.normalized,distance,.022f)>=distance-.0001f,"blocked face at "+feet+" yaw "+yaw);
            nearest=Min(nearest,distance);lowest=Min(lowest,ankle.y);highest=Max(highest,crown.y);
        }

        Vector3 home=TrailGround.Spawn;
        var stations=new[]{home,At(-1.6f,-3),At(-2,2.7f),At(-1.25f,-6)};
        var formats=new[]{16f/9f,9f/16f,1f,32f/9f};
        foreach(var feet in stations){
            Need(ground.CanStand(feet),"station outside playable area "+feet);
            cam.aspect=16f/9f;
            rig.Reset(feet,0);
            Inspect(feet,0);
            for(int j=1;j<=240;j++){
                var old=tr.position;
                float y=tr.forward.y;
                rig.Step(feet,Vector3.zero,j*3,new Vector2(1.5f,0),0,1f/60);
                Inspect(feet,j*1.5f);
                peakMove=Max(peakMove,Vector3.Distance(old,tr.position));
                peakTilt=Max(peakTilt,Abs(Asin(y)-Asin(tr.forward.y))*Rad2Deg);
            }
        }
        Need(peakMove<.48f&&peakTilt<6,"camera jump "+peakMove+" m / "+peakTilt+" degrees");

        // Resize while held. An identical view must return after both a resize
        // and a reset. A negative and a positive scroll must change scale.
        var spot=stations[2];
        float Span()=>cam.WorldToViewportPoint(spot+1.21f*Vector3.up).y-cam.WorldToViewportPoint(spot).y;
        cam.aspect=16f/9f;
        rig.Reset(spot,0);
        Vector3 rest=tr.position;
        float baseline=Span();
        Need(baseline>.4f&&baseline<.55f,"walking scale");
        foreach(float aspect in formats){
            cam.aspect=aspect;
            rig.Step(spot,Vector3.zero,0,Vector2.zero,0,0);
            Inspect(spot,0);
            Need(Vector3.Distance(rest,tr.position)<.00001f,"resize moved camera");
            var side=Vector3.right*.34f;
            Need(cam.WorldToViewportPoint(spot+side).x<.93f&&cam.WorldToViewportPoint(spot-side).x>.07f,"portrait framing");
        }
        cam.aspect=16f/9f;
        foreach(float wheel in new[]{12f,-12f}){
            rig.Reset(spot,0);
            for(int j=0;j<120;j++){
                rig.Step(spot,default,180,default,j==0?wheel:0,1f/60);
                Inspect(spot,0);
            }
            Need(wheel>0?Span()>baseline+.14f:Span()<baseline-.05f,"zoom direction");
        }
        rig.Reset(spot,0);
        Need(Vector3.Distance(tr.position,rest)<.00001f,"reset retained camera inertia");
        rig.Step(spot,default,177,new Vector2(725,200),0,1f/60);
        Inspect(spot,5);
        Need(tr.forward.y<-.7f,"pitch sign");
        for(int i=0;i<180;i++)rig.Step(spot,default,177,default,0,1f/60);
        var held=tr.position;
        for(int i=0;i<60;i++)rig.Step(spot,default,-94,default,0,1f/60);
        Need(Vector3.Distance(held,tr.position)<.0001f,"stationary jitter");

        foreach(int hz in new[]{30,60,120}){
            Vector3 previous=home;
            rig.Reset(home,180);
            for(int j=1;j<=4*hz;j++){
                float u=(float)j/(4*hz);
                var feet=At(home.x,Lerp(home.z,-6,u));
                Need(ground.CanStand(feet),"blocked approach "+feet);
                var velocity=(feet-previous)*hz;
                rig.Step(feet,velocity,180,new Vector2(-45f/hz,0),0,1f/hz);
                Inspect(feet,180f*(1-u));
                previous=feet;
            }
        }
        // Swap lenses during simultaneous rotation and zoom. A control rig
        // stays on the original camera to detect any lost smoothing history.
        replacement.aspect=cam.aspect;
        var control=new OrbitRig(cam,ground);
        rig.Reset(spot,11);
        control.Reset(spot,11);
        for(int j=0;j<64;j++){
            var turn=new Vector2(j<20?1.25f:0,j<8?.5f:0);
            float wheel=j==1?3:0;
            control.Step(spot,default,57,turn,wheel,1f/60);
            rig.Step(spot,default,57,turn,wheel,1f/60);
            if(j==5)rig.Rebind(replacement);
            if(j>=5){
                Need(Vector3.Distance(replacement.transform.position,tr.position)<.0001f&&
                     Vector3.Distance(replacement.transform.forward,tr.forward)<.0001f&&
                     Abs(replacement.fieldOfView-cam.fieldOfView)<.0001f,"rebind changed the shot");
            }
        }
        replacement.aspect=9f/16f;
        rig.Rebind(replacement);
        Need(replacement.fieldOfView>cam.fieldOfView,"rebind ignored aspect");
        rig.Rebind(cam);
        return $"ORIGIN Orbit {frames} frames, 4 formats, 30/60/120 Hz, closest eye {nearest:F3} m, vertical {lowest:F3}..{highest:F3}, max orbit step {peakMove:F3} m / {peakTilt:F3} degrees";
    }

    // Optional longer run. Two deterministic sets of starting points, yaw
    // speeds and zooms include edge sliding under the roots on the west bank.
    static string Pressure(Camera cam,TrailGround ground){
        var tr=cam.transform;
        var rig=new OrbitRig(cam,ground);
        var motor=new TrailMotor(ground);
        cam.aspect=16f/9f;
        int frames=0,stops=0,largeSteps=0;
        float nearest=99,lowest=1,highest=0,peakMove=0,peakTilt=0,drift=0;
        Vector3 Place(System.Random random,float limit){
            for(int n=0;n<20000;n++){
                float x=(float)random.NextDouble()*16.5f-14;
                float z=(float)random.NextDouble()*15-8.6f;
                float gap=ground.Clearance(x,z);
                if(gap>=.001f&&gap<=limit)return new Vector3(x,ground.Height(x,z),z);
            }
            throw new InvalidOperationException("Orbit pressure test could not find a station");
        }
        foreach(int seed in new[]{5131,91673}){
            var random=new System.Random(seed);
            bool fast=seed==91673;
            for(int group=0;group<4;group++){
                for(int k=0;k<72;k++){
                    Vector3 feet=Place(random,group==0?2:.12f);
                    float yaw=(float)random.NextDouble()*360;
                    motor.Reset(feet,yaw);
                    rig.Reset(feet,yaw);
                    int mode=k%3,scale=k/3%3;
                    float pitch=fast?(mode==0?18:mode==1?-9:45):(mode==0?12:mode==1?-13:50);
                    float wheel=fast?(scale==0?1:scale==1?-6:3):(scale==0?0:scale==1?-12:12);
                    rig.Step(feet,default,yaw,new Vector2(0,pitch-12),wheel,.2f);
                    for(int j=0;j<20;j++)rig.Step(feet,default,yaw,default,0,.067f);
                    for(int j=0;j<(group<2?240:480);j++){
                        var previous=tr.position;
                        float old=tr.forward.y;
                        if(group>=2){
                            float bearing=(yaw+j*.78f+55f*Sin(k+.023f*j))*Deg2Rad;
                            motor.Step(new Vector2(Sin(bearing),Cos(bearing)),true,1f/60);
                            feet=motor.Position;
                        }
                        Vector2 turn=default;
                        if(group<2)turn.x=(k%2*2-1)*(fast?1.87f:1.5f);
                        if(group==3)turn=fast?new Vector2(2.25f*Cos(j*.022f),.8f*Sin(j*.028f))
                                           :new Vector2(2f*Cos(j*.02f),.65f*Sin(j*.04f));
                        rig.Step(feet,motor.Velocity,motor.Yaw,turn,0,1f/60);
                        frames++;
                        float step=Vector3.Distance(tr.position,previous);
                        if(step>.35f)largeSteps++;
                        peakMove=Max(peakMove,step);
                        peakTilt=Max(peakTilt,Abs(Asin(tr.forward.y)-Asin(old))*Rad2Deg);
                        Vector3 face=feet+.785f*Vector3.up-tr.position;
                        float d=face.magnitude;
                        Need(cam.fieldOfView>44.9f&&cam.fieldOfView<105f,"invalid field of view");
                        float h=Tan(.5f*cam.fieldOfView*Deg2Rad);
                        float corner=cam.nearClipPlane*Sqrt(1+h*h*(1+cam.aspect*cam.aspect));
                        if(ground.CameraDistance(tr.position,tr.forward,.01f,corner)<.0099f||
                           ground.CameraDistance(tr.position,face.normalized,d,.04f)<d-.001f)
                            throw new InvalidOperationException($"Orbit obstruction {seed} / {group} / {k} / {j} at {feet}");
                        nearest=Min(nearest,d);
                        lowest=Min(lowest,cam.WorldToViewportPoint(feet).y);
                        highest=Max(highest,cam.WorldToViewportPoint(feet+1.21f*Vector3.up).y);
                    }
                    for(int j=0;j<180;j++)rig.Step(feet,default,0,default,0,1f/60);
                    Vector3 hold=tr.position;
                    for(int j=0;j<12;j++){
                        rig.Step(feet,default,0,default,0,1f/60);
                        drift=Max(drift,Vector3.Distance(hold,tr.position));
                    }
                    stops++;
                }
            }
        }
        string summary=$"ORIGIN Orbit pressure {frames} frames, {stops} stops, face {nearest:F3} m, vertical {lowest:F3}..{highest:F3}, peak {peakMove:F4} m / {peakTilt:F3} degrees, over 35 cm {largeSteps}, settled drift {drift:F6} m";
        Need(frames==207360&&stops==576&&nearest>.52f&&lowest>0&&highest<1&&
             peakMove<.6f&&peakTilt<10&&drift<.002f,summary);
        return summary;
    }
}
