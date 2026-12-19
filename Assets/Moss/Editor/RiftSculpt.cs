using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using static Descent;

// Site specific sections of the cavern, cut from the same surveyed rock
// as the walkable banks. Store only the finished stones in the player.
public static partial class LayerReview {
    sealed class Cornice {
        readonly List<Vector3> v=new();
        readonly List<Vector4> bed=new();
        readonly List<int> ix=new();
        int Add(Vector3 p,float s,float u,float type,float occlusion){
            bed.Add(new(s,u,type,Clamp(occlusion,.0625f,1f)));
            v.Add(p);return v.Count-1;
        }
        void Tri(int a,int b,int c,Vector3 outside){
            if(Vector3.Dot(Vector3.Cross(v[b]-v[a],v[c]-v[a]),outside)<0)(b,c)=(c,b);
            ix.Add(a);ix.Add(b);ix.Add(c);
        }
        void Quad(int a,int b,int c,int d,Vector3 outside){
            if((v[b]-v[d]).sqrMagnitude>(v[a]-v[c]).sqrMagnitude){
                Tri(a,b,c,outside);Tri(a,c,d,outside);
            }else{
                Tri(a,b,d,outside);Tri(b,c,d,outside);
            }
        }
        void Strip(int a,int b,int c,int d,bool inward){
            // Hold the same winding along the ring. Switching the diagonal
            // normal at an undercut can punch a tiny hole through a fold.
            if(inward){ix.Add(a);ix.Add(c);ix.Add(b);ix.Add(a);ix.Add(d);ix.Add(c);}
            else{ix.Add(a);ix.Add(b);ix.Add(c);ix.Add(a);ix.Add(c);ix.Add(d);}
        }
        public void Store(string name){
            string path="Assets/Resources/Reach/"+name+".asset";
            var m=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh=!m;
            if(fresh)m=new Mesh{name=name};else m.Clear(false);
            m.indexFormat=v.Count>65534?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16;
            m.SetVertices(v);m.SetUVs(0,bed);m.SetTriangles(ix,0);
            m.RecalculateNormals();m.RecalculateBounds();
            if(fresh)AssetDatabase.CreateAsset(m,path);
            else EditorUtility.SetDirty(m);
            Debug.Log($"TRAVERSE cut {name} / {v.Count} points {ix.Count/3} triangles");
            v.Clear();bed.Clear();ix.Clear();
        }
        // Rings run from the rubble at the foot to the crown. Wide plates
        // take a shallow cap, spines break into long inclined facets.
        void Tooth(int key,Vector3 root,float s,float r,float w,float h,float turn,
                Vector3 drift,float type=1,float tip=.23f,int sides=8,float light=1f){
            Vector3 frame=Out(s),forward=Along(s);
            var spin=Quaternion.AngleAxis(turn,Vector3.up);
            var facing=spin*frame;var length=spin*forward;
            float J(int i)=>Random01(key*199+11*i,4173)-.5f;
            int start=v.Count;
            float cut=J(10)*.31f;
            for(int k=0;k<6;k++){
                float rise=k switch{0=>-.2f,1=>.12f,2=>.57f,3=>.82f,4=>.968f,_=>1f};
                float span=k switch{0=>.77f,1=>1.00f,2=>Lerp(.93f,tip,.39f),3=>Lerp(.92f,tip,.72f),4=>tip,_=>tip*.67f};
                if(tip>.6f)span=k switch{0=>.62f,1=>.81f,2=>.989f,3=>.953f,4=>tip,_=>tip*.83f};
                for(int a=0;a<sides;a++){
                    float b=(a+.32f*J(a+15))*PI*2/sides;
                    var q=facing*(r*Cos(b))+length*(w*Sin(b));
                    float scale=span*(1+.237f*J(a)+.128f*J(100*k+a+30));
                    float up=rise+.086f*J(a+40)+(cut*Sin(b)+.097f*J(51+a))*(k==5?.48f:k==4?.58f:1f);
                    var p=root+q*scale+drift*rise+Vector3.up*(h*up);
                    int j=Add(p,s,Vector3.Dot(p,frame)-Cross(s).r,type,
                        light*(.54f+.45f*Max(0,rise)+.17f*J(311+a)));
                    if(k==0)continue;
                    int prev=a==0?j+sides-1:j-1;
                    // Last vertex in this ring has not been added for a==0.
                    if(a>0)Strip(prev-sides,j-sides,j,prev,h>0);
                }
                int last=v.Count-1,first=last-sides+1;
                if(k>0)Strip(last-sides,first-sides,first,last,h>0);
            }
            for(int a=2;a<sides;a++){
                Tri(start,start+a-1,start+a,-Vector3.up*Sign(h));
                int cap=start+5*sides;
                Tri(cap,cap+a-1,cap+a,Vector3.up*Sign(h));
            }
        }
        public void Tunnel(){
            // Section of the old burrow. The apex and both abutments move
            // separately, leaving a fingered and asymmetrical exit.
            const int n=36,width=n+1,length=44;
            for(int z=0;z<length;z++){
                float t=(float)z/(length-1);
                float swell=.26f*Cos(t*9.31f)+.16f*Sin(t*29f);
                for(int j=0;j<=n;j++){
                    float a=PI*Clamp01((j-4f)/(n-8));
                    int foot=Min(j,n-j);
                    float grain=Noise(j*.683f,z*.691f);
                    float broad=Noise(j*.283f+3.7f,z*.139f);
                    float front=2.22f*Sin(a*3.17f+.8f)+.64f*Sin(a*9.61f)+.37f*grain;
                    float s=Lerp(-8,15.34f,t)+SmoothStep(0,1,t)*front+.14f*grain;
                    float height=foot<4?-3.7f+foot*1.42f:1.98f+Sin(a)*(4.44f+swell+.52f*broad);
                    float u=Cos(a)*(4.79f+.29f*broad+.146f*grain+swell+.44f*Sin(a));
                    float rise=height+.19f*grain+.13f*broad;
                    float shade=Lerp(.193f,.58f,Fade(-2,16,s))*(.86f+.29f*broad+.16f*grain);
                    var p=Square(s,u,rise);
                    int id=Add(p,s,u,1,shade);
                    if(z>0&&j>0)Strip(id-width-1,id-width,id,id-1,true);
                }
            }
            int rim=(length-1)*width;
            for(int z=1;z<=6;z++){
                float t=z/6f;
                for(int j=0;j<=n;j++){
                    var prev=bed[rim+j];
                    float s=prev.x,u=prev.y,h=v[rim+j].y-Cross(s).y;
                    float a=PI*Clamp01((j-4f)/(n-8));
                    float c=Cos(a),r=Sin(a);
                    float x=t*4.18f;
                    float grain=Noise(j*.624f,3.3f*z);
                    float edge=Sin(t*PI)*.76f+.56f*grain-.91f*t;
                    int id=Add(Square(s+edge,u+x*c,h+x*r+grain*.23f),s+edge,u+x*c,1,.42f+t*.54f);
                    if(j>0)Strip(id-width-1,id-width,id,id-1,true);
                }
            }
            int collar=v.Count-width;
            for(int j=0;j<=n;j++){
                var back=v[j];var edge=v[collar+j];
                Vector3 direction=edge-v[rim+j];
                int id=Add(back+direction,-8,bed[j].y*1.94f,1,.64f);
                if(j>0)Strip(id-1,id,collar+j,collar+j-1,false);
            }
            // A dark turn closes the rear of this short section.
            int center=Add(Square(-7.6f,0,1.66f),-7.6f,0,1,.15f);
            for(int j=0;j<n;j++)Tri(j,j+1,center,Along(0));
            for(int z=0;z<2;z++)for(int j=0;j<=12;j++){
                float s=z==0?-8.35f:.32f,u=(j-6)*.99f;
                int id=Add(Square(s,u,-.044f),s,u,1,.26f);
                if(j>0&&z>0)Quad(id-14,id-13,id,id-1,Vector3.up);
            }
            for(int j=0;j<117;j++){
                float d=Random01(j,589),w=Random01(j,771);
                float k=Random01(j,998);
                float s=-5.8f+d*23f;
                int dir=j%2==0?-1:1;
                float u=dir*(4.76f+w*.46f);
                float scale=.32f+.93f*k;
                Tooth(130+j,Square(s,u,-.78f),s,scale,scale*1.29f,1.13f+1.61f*w,k*87,Out(s)*dir*.34f,1,.53f,7,.36f+.42f*d);
            }
            for(int j=0;j<45;j++){
                int at=6+FloorToInt(25*Random01(j,921));
                if(at>13&&at<18&&j%3!=0)continue;
                Vector3 p=v[rim+at];var a=bed[rim+at];
                float k=Random01(j,353);
                var tilt=Along(a.x)*(.06f+.37f*k)-Out(a.x)*(.069f+Random01(j,552)*.18f);
                p+=Along(a.x)*(.58f*Random01(j,423)-.4f)+Out(a.x)*(.32f*Random01(j,531));
                float size=.27f+.88f*Random01(j,152);
                Tooth(330+j,p+Vector3.up*.46f+Along(a.x)*(.14f*j/45),a.x,.13f+.45f*k,.32f+.29f*k,-.53f-1.12f*size*k,13+k*17,tilt,1,.19f+.32f*size,7,.72f);
            }
            for(int j=0;j<28;j++){
                float s=15f+7*Random01(j,512),sign=j%2==0?1:-1;
                float u=sign*(7.5f+Random01(j,441)*5.72f);
                float h=4.44f+9.34f*Random01(j,914);
                Tooth(j,Square(s,u,-4.88f),s,1.48f+Random01(j,910),2.92f,h,25*j,sign*Out(s)*.71f,1,.367f);
            }
            Store("Burrow");
        }
        // Columns split across the grain. Each longitudinal face has a
        // broad plane, two cut edges and a few stepped breaks. The rim cut
        // is in local metres, independent of the height of the whole spire.
        void Column(int key,Vector3 root,float s,float r,float w,float height,float turn,
            Vector3 drift,bool frost,float tip,bool minor){
            float R(int i)=>Random01(key+537*i,541);
            float J(int i)=>R(i)-.5f;
            int sides=frost?6:R(4)>.55f?7:6;
            float bevel=.044f+.067f*R(21);
            float girth=Max(.18f,Min(r,w));
            float plate=Min(.156f,girth/height);
            float faceTurn=turn+4.6f*J(29);
            var spin=Quaternion.AngleAxis(faceTurn,Vector3.up);
            Vector3 a=spin*Out(s),b=spin*Along(s);
            Vector3 delta=drift+Vector3.up*height;
            bool spike=frost&&tip<.29f;
            // A broken cap shears through one side. Tilt the fracture
            // obliquely across the column rather than cropping a flat end.
            float cut=(spike?.115f:frost?.93f:1.09f)*plate;
            if(!spike)tip*=frost?.67f+.369f*R(562):.712f+.297f*R(562);
            float split0=.511f+.116f*J(5);
            float split1=.796f+.148f*J(7);
            float tooth=.062f*plate;
            var rings=new List<Vector4>(15);
            void Level(float h,float span,float shade,float worn){
                rings.Add(new Vector4(h,span,shade,worn));
            }
            Level(-.19f,.71f,.38f,0);
            Level(.176f,.934f,.44f,0);
            void Break(float h,float scale){
                Level(h-1.43f*tooth,1.014f*scale,.719f,.146f);
                Level(h-.54f*tooth,1.017f*scale,.88f,.84f);
                Level(h,.898f*scale,.372f,.06f);
                Level(h+tooth,.972f*scale,.585f,.264f);
            }
            if(minor)Level(split0,.99f,.665f,.136f);else Break(split0,1f);
            float waist=spike?.673f:.932f;
            if(frost||minor)Level(split1,waist,.931f,.19f);else Break(split1,waist);
            Level(.91f,spike?.462f:.851f,.94f,.28f);
            Level(.976f,spike?Max(.173f,tip*1.33f):tip,.834f,.238f);
            Level(.993f,spike?tip:tip*.978f,1,.94f);
            Level(1,spike?tip*.42f:tip*.842f,.946f,.659f);
            var start=v.Count;
            int vertices=2*sides;
            // The paint coordinate is local to the prism. Periodic sine and
            // cosine profiles map both edges without a polar UV seam.
            var turnX=new float[sides];var turnZ=new float[sides];var shear=new float[sides];
            float phase=PI*2*R(151),rate=PI*2/sides;
            for(int j=0;j<sides;j++){
                float x=phase+(j+.31f*J(j+100))*rate;
                float step=1+.316f*J(j+180);
                turnX[j]=Cos(x)*step;turnZ[j]=Sin(x)*step;
                shear[j]=cut*(.64f*J(153+j)+turnX[j]*.531f+turnZ[j]*.317f);
            }
            int surface=frost?6:5;
            float tint=.044f+.191f*R(86);
            for(int i=0;i<rings.Count;i++){
                var layer=rings[i];
                float y=layer.x,span=layer.y;
                float shoulder=Fade(.19f,.838f,y);
                float stepOut=Fade(.616f,.992f,y);
                var heave=a*(r*J(74)*.532f*stepOut)+b*(w*.297f*J(825)*stepOut);
                for(int k=0;k<vertices;k++){
                    int j=k/2,neighbour=(j+(k%2==0?-1:1)+sides)%sides;
                    float t=bevel*(.87f+.37f*R(k+916));
                    float crown=1-Fade(.719f,1,y)*.37f*Fade(.509f,.947f,R(j+761));
                    float gain=span*crown*(1+.087f*Sin(y*9+phase+rate*j)+.063f*J(k+126));
                    gain*=1+.153f*J(j+525)*Sin(y*17+phase);
                    float x=Lerp(turnX[j],turnX[neighbour],t);
                    float z=Lerp(turnZ[j],turnZ[neighbour],t);
                    float slope=Lerp(shear[j],shear[neighbour],t)*(.38f+.62f*shoulder);
                    float rise=y+slope*(spike?Min(1,(1-y)*3.8f):1);
                    float line=(x*.681f+z*.726f);
                    var p=root+delta*rise+heave+(a*(x*r)+b*(z*w))*gain;
                    float driftMark=.032f*Sin(6*y+phase)+.068f*Cos(3*y+rate*j);
                    float tone=layer.z*(.859f+.141f*R(k+275));
                    float edge=layer.w*.427f+tint+.098f*(k%2);
                    int index=Add(p,(line+driftMark)*girth+R(924)*37f,
                        rise*height+.61f*key%34f,surface+edge,tone);
                    if(i>0&&k>0)Strip(index-vertices-1,index-vertices,index,index-1,true);
                }
                int last=v.Count-1,first=last-vertices+1;
                if(i!=0)Strip(last-vertices,first-vertices,first,last,true);
            }
            // Cap fans use the ring centre, keeping the bevel independent
            // of variations in neighbour width near a chipped corner.
            int lastRing=v.Count-vertices;
            int basePt=Add(root-.19f*delta,37f*R(924),-.19f*height+.61f*key%34f,surface+tint,.46f);
            int topPt=Add(root+delta+a*(r*J(74)*.532f)+b*(w*.297f*J(825)),37f*R(924),height+.61f*key%34f,surface+tint+.436f,.974f);
            for(int j=0;j<vertices;j++){
                int next=(j+1)%vertices;
                Tri(basePt,start+j,start+next,-Vector3.up);
                Tri(topPt,lastRing+j,lastRing+next,Vector3.up);
            }
        }

        // A shallow hanging fan of long basalt prisms, followed much lower
        // by the folded ice ridge. Both groups grow outside the walkable rim.
        public void Flutes(float at,bool ice){
            int mineral=ice?987:721;
            for(int side=-1;side<=1;side+=2){
                // Each bank fractures independently. Large faults leave wide
                // gaps, then splinter into a short fan with a shared dip.
                int salt=mineral+side*3917;
                float J(int n,int key)=>Random01(n+salt,key);
                float center=-41+J(33,511)*4.5f;
                for(int group=0;center<48;group++){
                    float slope=J(group,35)*2-1;
                    float rake=(ice?-.25f:.11f)+.42f*slope;
                    float mass=.71f+.42f*J(group,713);
                    float cut=J(group,171);
                    float width=3.13f+J(group,784)*5.37f;
                    int count=2+(int)(J(group,633)*5);
                    for(int j=0;j<count;j++){
                        int key=group*337+59*j;
                        float q=j==0?0:2*J(key,99)-1;
                        float ds=center+q*width*.72f;
                        float opening=Abs(ds-(ice?7:9));
                        if(side<0&&opening<(ice?3.4f:8.7f))continue;
                        float s=at+ds;
                        var a=Cross(s);
                        float crest=(.57f+.5f*J(key,414))*(1-.52f*Abs(q))*mass;
                        float fold=side>0?1:.43f+.57f*Fade(4,21,opening);
                        float tall=(ice?16.4f:26.5f)*crest*fold;
                        if(side<0)tall-=ice?2.42f:7.55f;
                        float depth=(ice?8.3f:20.1f)*(1+.46f*J(key,162));
                        float w=(j==0?1.41f:.72f)*(.81f+1.46f*J(key,783));
                        float reach=3.27f+4.66f*cut+q*slope*3.67f+J(key,976)*3.87f;
                        float u=side*((side==1?a.h:a.l)+Max(reach,2.5f+w*1.47f));
                        float lean=Clamp(rake+.12f*(J(key,47)-.5f)+q*.22f,-.72f,.64f);
                        float height=Max(depth*.47f,depth+tall);
                        var drift=(Out(s)*side*(.113f+.233f*J(key,102))+Along(s)*lean)*height;
                        float turn=43*slope+31f*(J(key,983)-.5f);
                        bool crown=ice&&J(key,927)>.24f;
                        float tip=crown?.059f+.16f*J(key,36):.59f+.29f*J(key,142);
                        Column(key+salt,Square(s,u,-depth),s,w*1.28f,w*(.69f+.61f*J(key,74)),height,
                            turn,drift,ice,tip,false);
                        if(!ice&&(j==0||J(key,814)>.43f)){
                            // Narrow companions share a buried root with
                            // the parent column. Upper flakes emerge only
                            // once the side of the larger stone wears away.
                            for(int splinter=0;splinter<(j==0?3:1);splinter++){
                                int num=key*19+909+splinter*31;
                                float dir=J(num,933)>.5f?-1:1;
                                float size=w*(.264f+.256f*J(num,561));
                                float reachTip=.536f+.39f*J(num,78);
                                Vector3 foot=Square(s,u,-depth)-Out(s)*(side*w*(.332f+.37f*J(num,134)))+
                                    Along(s)*(dir*w*(.213f+.71f*J(num,19)));
                                Vector3 span=drift*reachTip+Along(s)*(w*(.84f*dir+.84f*(J(num,121)-.5f)));
                                Column(num+salt,foot,s,size*.91f,size*1.198f,height*reachTip,
                                    turn+17*dir,span,false,.416f+.294f*J(num,872),true);
                            }
                        }
                        int shards=1+(int)(J(key,635)*3);
                        for(int part=0;part<shards;part++){
                            int p=key+part*20051;
                            float span=2*J(p,778)-1;
                            float h=height*(.58f+.37f*J(p,194));
                            float b=w*(.21f+.37f*J(p,892));
                            float offset=side*w*(.51f+.46f*J(p,613));
                            var foot=Square(s,u-offset,-depth)+Along(s)*span*w*1.25f;
                            var fall=drift*(h/height)+Along(s)*(span*h*.1f);
                            Column(p+salt+315,foot,s,b,b*(.54f+J(p,811)),h,
                                turn+span*21,fall,ice,ice?.098f:.83f,true);
                        }
                    }
                    center+=width+Lerp(1.7f,8.2f,J(group,673));
                }
            }
            Store(ice?"Glacier":"Pipes");
        }
        public void Shore(){
            // Each volume has a pale shelf and a steep lip. Small floes at
            // the waterline pick up spray without hiding the central basin.
            float span=1.4f;
            for(int j=0;span<240;j++){
                float s=Length-span;
                float size=.37f+.94f*Random01(j,77);
                span+=size*(1.74f+1.78f*Random01(j,112));
                var a=Cross(s);
                float u=-a.l-(1.89f+Random01(j,214)*.64f)*size;
                float h=Max(.1f,Rise(s,-a.l,a)+3024);
                float lip=.41f+.86f*Random01(j,595);
                float trough=Max(Near(s,SeaLip,7,12),Near(s,Length-16,6,13));
                float level=h-Lerp(1.37f,3.8f,Random01(j,421))-.9f*trough;
                float top=Max(.39f,level-1.45f*trough);
                Tooth(2067+j,Radial(s,u,-3027),s,3.29f*size,3.57f*size,3+top,-15+28*lip,Out(s)*.27f,2.62f,.88f,9);
                if(Random01(j,695)<.245f){
                    float r=2.1f+5.3f*Random01(j,522);
                    Tooth(j+7219,Radial(s,u-3.86f-r,-3026.9f),s,r,1.47f*r,2.86f+.62f*lip,53*lip,Along(s)*.42f,2.68f,.81f,10);
                }
                if(trough<.35f&&Random01(j,92)<.57f){
                    float t=1.16f+Random01(j,492);
                    Tooth(5432+j,Radial(s,u-.17f,-3025.8f),s,t*.62f,t*1.14f,h+t,76*lip-9,Out(s)*(-1.74f-1.28f*lip)+Along(s)*(1.3f-2.64f*Random01(j,918)),2.28f,.32f,6);
                }
            }
            // Erode the terminal bluff beyond the last walking position.
            for(int i=0;i<22;i++){
                float u=-4+i*1.23f+1.75f*(Random01(i,181)-.5f);
                float s=Length+1.92f+2.81f*Random01(i,802);
                float d=3+4.14f*Random01(i,373);
                Tooth(8157+i,Radial(s,u,-3026.21f),s,1.44f+1.51f*Random01(i,368),2.6f+Random01(i,870),d,63*Random01(i,297),Out(s)*.53f,2.66f,.86f,8);
            }
            Store("Brash");
        }
    }
    public static void Columns(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var work=new Cornice();
        work.Flutes(Curtain,false);
        work.Flutes(FrostRib,true);
        foreach(var part in new[]{"Glacier","Pipes"})
            AssetDatabase.SaveAssetIfDirty(AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Resources/Reach/"+part+".asset"));
    }
    public static void Ridges(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var work=new Cornice();
        work.Flutes(Curtain,false);
        work.Flutes(FrostRib,true);
        work.Shore();
        foreach(var part in new[]{"Glacier","Pipes","Brash"})
            AssetDatabase.SaveAssetIfDirty(AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Resources/Reach/"+part+".asset"));
        Transects();
    }
    public static void Carve(){
        CarveBanks();
        Check();
    }
    static void CarveBanks(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var work=new Cornice();
        work.Tunnel();
        work.Flutes(Curtain,false);
        work.Flutes(FrostRib,true);
        work.Shore();
        AssetDatabase.SaveAssets();
        var mat=Resources.Load<Material>("Reach/Bank");
        Need(!ShaderUtil.ShaderHasError(mat.shader),"Rim shader");
    }
}
