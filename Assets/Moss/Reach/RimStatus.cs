using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;
using static RimRoute;

public sealed partial class GalleryWalk {
    Logbook ink;
    void LateUpdate(){
        if(Application.isBatchMode)return;
        PaintStatus(Input.mousePosition,Screen.width,Screen.height);
    }
    public void PaintStatus(Vector2 mouse,int w,int h){
        bool visible=!InPrologue&&OnLayer&&Exploring&&!studio&&!MapOpen&&!chartHidden&&w>120&&h>72;
        if(!visible){
            if(ink!=null)ink.Show(false);
            return;
        }
        ink??=new Logbook();
        ink.Show(true);
        ink.Begin(lens,w,h);
        ink.Faces(this);
        ink.Status(Trip,Hero,new Vector2(mouse.x*ink.W/w,ink.H-mouse.y*ink.H/h));
        ink.Watch(Trip.Clock);
        if(!paused&&!Pulling)DrawCrossing();
        ink.End();
    }
    void DrawCrossing(){
        bool told=notice!=null&&noticeUntil>outing.clock;
        float height=ink.H,width=ink.W;
        if(told&&!Observing)ink.Tag(width*.5f,width<1100?248:60,notice,true);
        if(!InReach)return;
        var picked=CenteredRim();
        if(Observing)ink.Reading(reading);
        foreach(var p in Edges){
            if(!CanPick(p))continue;
            if(!InSight(p,out var at)){
                Vector3 d=transform.InverseTransformPoint(p.Target);
                ink.Compass(d.x,d.y,d.z);
                continue;
            }
            bool lit=picked.Valid&&picked.to==p.to;
            bool sensed=Observing&&reading.to==p.to;
            ink.Mark(at.x*width,(1-at.y)*height,lit,sensed,Hero==1,outing.clock);
        }
    }

    // The HUD is one mesh. Three face crops share a single offscreen texture.
    // Use the local system font at runtime. No external font file needed.
    sealed class Logbook {
        readonly GameObject go;
        readonly Mesh mesh=new Mesh{name="Field journal • vitals"};
        readonly Material paper;
        readonly PartyFaces faces;
        public void Faces(GalleryWalk world)=>faces.Draw(world);
        readonly Font face;
        readonly List<Vector3> vertices=new(3400);
        readonly List<Vector2> uv=new(3400);
        readonly List<Color32> colors=new(3400);
        readonly List<int> indices=new(5500);
        const int Em=44;
        const string Glyphs=" 莉可雷古娜奇生理耐受诅咒饱食度回音螺巨人之杯沿获得遗物上升力场预计负荷观测发射机械臂下岸支路回坡承耗尽收起低中高米主控 ·.:0123456789E";
        static readonly Color32 gold=new(249,193,87,255),ivory=new(255,239,186,255),sea=new(102,242,205,255),
            body=new(250,83,50,255),ward=new(154,121,255,255),food=new(228,175,60,255),
            dark=new(3,10,12,234),shadow=new(2,4,4,207),quiet=new(142,172,145,255);
        static readonly string[] names={"娜娜奇","雷古","莉可"};
        static readonly Vector2 plain=new(-1,-1);
        float scale;
        public float W,H;
        public Logbook(){
            face=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","Microsoft YaHei UI","SimHei","Noto Sans CJK SC","Arial"},Em);
            paper=new Material(Resources.Load<Shader>("Rim/Notebook"));
            faces=new PartyFaces(paper);
            go=new GameObject("Field journal • ink");
            mesh.MarkDynamic();
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            var mr=go.AddComponent<MeshRenderer>();
            mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows=false;mr.sharedMaterial=paper;
            mr.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
            mr.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
        }
        public void Show(bool yes){if(go.activeSelf!=yes)go.SetActive(yes);}
        public void Begin(Camera lens,int w,int h){
            scale=Min(w/573f,Clamp(h/837f,.74f,2.7f));
            W=w/scale;H=h/scale;
            if(!paper.mainTexture||!face.GetCharacterInfo('莉',out _,Em))face.RequestCharactersInTexture(Glyphs,Em,FontStyle.Normal);
            paper.mainTexture=face.material.mainTexture;
            go.transform.position=lens.transform.position+lens.transform.forward*2;
            vertices.Clear();uv.Clear();colors.Clear();indices.Clear();
        }
        public void End(){
            mesh.Clear();
            mesh.SetVertices(vertices);mesh.SetColors(colors);mesh.SetUVs(0,uv);
            mesh.SetTriangles(indices,0,false);
            mesh.bounds=new Bounds(Vector3.zero,Vector3.one*5);
        }
        public void Dispose(){
            faces.Dispose();
            foreach(Object o in new Object[]{go,mesh,paper,face}){
                if(!o)continue;
                if(Application.isPlaying)Object.Destroy(o);else Object.DestroyImmediate(o);
            }
        }
        void V(float x,float y,Color32 c,Vector2 p){
            vertices.Add(new Vector3(2*x/W-1,1-2*y/H,0));uv.Add(p);colors.Add(c);
        }
        void Tri(int a,int b,int c){indices.Add(a);indices.Add(b);indices.Add(c);}
        void Quad(){
            int i=vertices.Count-4;
            Tri(i,i+1,i+2);Tri(i,i+2,i+3);
        }
        void Box(float x,float y,float w,float h,Color32 c,float skew=0){
            if(w<=0)return;
            V(x+skew,y,c,plain);V(x+w,y,c,plain);V(x+w-skew,y+h,c,plain);V(x,y+h,c,plain);
            Quad();
        }
        void Gem(float x,float y,float w,float h,Color32 c){
            V(x-w,y,c,plain);V(x,y-h,c,plain);V(x+w,y,c,plain);V(x,y+h,c,plain);Quad();
        }
        void Bar(float x,float y,float xx,float yy,float r,Color32 c){
            var d=new Vector2(y-yy,xx-x).normalized*(r*.5f);
            V(x+d.x,y+d.y,c,plain);V(xx+d.x,yy+d.y,c,plain);
            V(xx-d.x,yy-d.y,c,plain);V(x-d.x,y-d.y,c,plain);Quad();
        }
        void Arc(float x,float y,float r,float thickness,Color32 c,float start=0,float span=6.2831853f,int n=36){
            for(int i=0;i<=n;i++){
                float t=start+span*i/n,dx=Cos(t),dy=Sin(t);
                int j=vertices.Count;
                V(x+r*dx,y+r*dy,c,plain);V(x+(r-thickness)*dx,y+(r-thickness)*dy,c,plain);
                if(i>0){Tri(j-2,j-1,j);Tri(j-1,j+1,j);}
            }
        }
        void Disc(float x,float y,float r,Color32 c,int n=20)=>Arc(x,y,r,r,c,0,PI*2,n);
        void Plate(float x,float y,float w,float h,Color32 c){
            V(x,y,c,new(-3,0));V(x+w,y,c,new(-2,0));
            V(x+w,y+h,c,new(-2,1));V(x,y+h,c,new(-3,1));Quad();
        }
        float Width(string s,float size){
            float total=0;
            foreach(char c in s)if(face.GetCharacterInfo(c,out var g,Em))total+=g.advance;
            return total*size/Em;
        }
        void Type(float x,float y,string s,float size,Color32 c,bool center=false){
            float ratio=size/Em;
            if(center)x-=.5f*Width(s,size);
            y=Round((y+.34f*size)*scale)/scale;
            foreach(char ch in s){
                if(!face.GetCharacterInfo(ch,out var g,Em))continue;
                if(ch!=' '){
                    float l=x+g.minX*ratio,r=x+g.maxX*ratio,t=y-g.maxY*ratio,b=y-g.minY*ratio;
                    V(l,t,c,g.uvTopLeft);V(r,t,c,g.uvTopRight);V(r,b,c,g.uvBottomRight);V(l,b,c,g.uvBottomLeft);Quad();
                }
                x+=g.advance*ratio;
            }
        }
        // Fixed party order keeps a gauge in the same place after switching.
        // UVs outside the type atlas identify the three circular cameos.
        public void Status(Journey trip,int leader,Vector2 pointer){
            int hover=-1;
            const float cy=90;
            for(int id=0;id<3;id++){
                var m=trip[id];
                bool selected=id==leader;
                float cx=89+135*id;
                float r=selected?77:66;
                if((new Vector2(cx,cy)-pointer).sqrMagnitude<.83f*r*r)hover=id;
                Color32 stats=new Color(Clamp01(m.Body/m.BodyMax),
                    m.Ward.HasValue?Clamp01(m.Ward.Value/m.WardMax.Value):0,
                    Clamp01((float)m.Food/m.FoodMax),selected?1:0);
                float u=2+id*2;
                V(cx-r,cy-r,stats,new(u,0));V(cx+r,cy-r,stats,new(u+1,0));
                V(cx+r,cy+r,stats,new(u+1,1));V(cx-r,cy+r,stats,new(u,1));
                Quad();
            }
            float y=181;
            if(hover>=0){
                float x=89+135*hover;
                var m=trip[hover];
                float half=m.Ward.HasValue?133:98;
                x=Max(x,half+19);
                Plate(x-half,y-13,half*2,57,dark);
                Type(x,y+1,names[hover],16,hover==leader?gold:ivory,true);
                void Label(float u,string title,Color32 shade){
                    Gem(u-33,y+27,3,5,shade);
                    Type(u+6,y+26,title,14,ivory,true);
                }
                float d=m.Ward.HasValue?83:43;
                Label(x-d,"生理耐受",body);
                if(m.Ward.HasValue)Label(x,"诅咒耐受",ward);
                Label(x+d,"饱食度",food);
                return;
            }
            if(trip.Shell){
                const float x=89;
                Plate(x-52,y-14,104,29,new(3,11,14,212));
                Arc(x-31,y,6.1f,1.55f,sea,1.35f,5.7f,22);
                Arc(x-31,y,3.4f,1.45f,sea,-.46f,4.8f,15);
                Type(x+12,y,"回音螺",15,ivory,true);
            }
        }
        int lastMinute=-1;
        string readout;
        public void Watch(ExpeditionClock clock){
            int min=clock.Minute;
            if(min!=lastMinute){
                readout=$"{min/60:00}:{min%60:00}";
                lastMinute=min;
            }
            float x=W-86,y=W<790?184:126;
            Plate(x-65,y-17,130,34,new Color32(5,19,23,222));
            Type(x+13,y,readout,19,ivory,true);
            float u=x-39;
            if(min>=1260||min<300){
                Disc(u,y,8,sea);
                Disc(u+3,y-2,7,new Color32(6,22,26,255));
                Gem(u+7,y-4,1.8f,3,ivory);
            }else{
                bool low=min<420||min>=1140;
                var tint=low?food:gold;
                Arc(u,y+1,5,2,tint,low?PI:0,low?PI:2*PI);
                for(int i=0;i<(low?5:8);i++){
                    float a=PI+i*PI*.25f;
                    Bar(u+7*Cos(a),y+1+7*Sin(a),u+10*Cos(a),y+1+10*Sin(a),1.5f,tint);
                }
                if(low)Bar(u-9,y+4,u+9,y+4,1.5f,tint);
            }
        }
        public void Tag(float x,float y,string s,bool warm=false){
            float w=Width(s,17)+47;
            x=Clamp(x,w*.5f+6,W-w*.5f-6);
            Plate(x-w/2,y-18,w,36,dark);
            Gem(x-w/2+11,y,3,4,warm?gold:quiet);
            Gem(x+w/2-11,y,3,4,warm?gold:quiet);
            Type(x,y,s,17,warm?gold:ivory,true);
        }
        int last=-1,source=-1;
        string measure;
        static readonly string[] bands={"低","中","高"};
        static readonly Color32[] levels={sea,gold,new(255,99,67,255)};
        public void Reading(RimRoute.Leg p){
            if(last!=p.to||source!=p.from){
                source=p.from;
                last=p.to;
                measure=$"上升 {p.Rise:0.#} 米";
            }
            float x=W>=1220?W*.5f:W>=835?W-207:W*.5f;
            float y=W>=1220?55:W>=835?141:201;
            Plate(x-184,y-23,368,46,new(3,12,15,224));
            Gem(x-168,y,3.5f,6,sea);Gem(x+168,y,3.5f,6,sea);
            Type(x-112,y,measure,17,ivory,true);
            void Field(float start,string title,int level){
                Bar(start,y-9,start,y+9,1.25f,new(83,123,107,206));
                Type(start+15,y,title,16,new(185,212,187,255));
                float mark=start+Width(title,16)+43;
                Type(mark,y,bands[level],20,levels[level],true);
            }
            Field(x-64,"力场",p.FieldBand);
            Field(x+31,"预计负荷",p.LoadBand);
        }
        public void Compass(float dx,float dy,float dz){
            // Behind the shoulders, suggest turning the camera sideways.
            // Keep return directions away from the status and map panels.
            var v=dz<0?new Vector2(dx<0?-1:1,Clamp(-dy/Max(1,-dz),-.43f,.43f)).normalized:
                       new Vector2(dx,-dy).normalized;
            if(v.sqrMagnitude<.25f)v=Vector2.right;
            var center=new Vector2(W*.5f,H*.5f);
            var q=center+v*Min((center.x-28)/Max(.001f,Abs(v.x)),(center.y-31)/Max(.001f,Abs(v.y)));
            if(q.y<195&&(q.x<445||q.x>W-330))q.y=Min(195,H*.45f);
            var edge=new Vector2(-v.y,v.x);
            Disc(q.x,q.y,15,dark);
            for(int j=-1;j<=1;j+=2){
                var a=q+v*6;var b=q-v*4+edge*(j*6);
                Bar(a.x,a.y,b.x,b.y,2.3f,gold);
            }
        }
        public void Mark(float x,float y,bool lit,bool sensed,bool reg,float t){
            float r=(lit?26:19)+Sin(t*3.8f)*1.2f;
            Color32 color=sensed?sea:lit?gold:ivory;
            Arc(x,y,r+1.6f,5,shadow);
            Arc(x,y,r,2.25f,color);
            for(int i=0;i<4;i++){
                float a=i*1.570796f;
                float k=x+Cos(a)*(r+1),l=y+Sin(a)*(r+1);
                Gem(k,l,5,6,shadow);Gem(k,l,3,4,color);
                if(lit){
                    Arc(x,y,r+7,1.4f,color,a+t*.6f,.7f,11);
                }
            }
            if(!lit)return;
            float cy=y+(y>H-137?-1:1)*(r+28);
            string s=reg?"发射机械臂":sensed?"收起观测":"观测力场";
            float w=Width(s,17)+54;
            float left=Clamp(x-w*.5f,5,W-w-5);
            Plate(left,cy-18,w,36,dark);
            Plate(left+2,cy-13,26,26,color);
            Type(left+15,cy,"E",17,dark,true);
            Type(left+37,cy,s,17,ivory);
        }
    }
}
