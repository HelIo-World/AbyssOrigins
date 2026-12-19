using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

internal sealed partial class Geode {
    // Shared ring builder for eroded lintels, slumped columns, small mineral
    // lodes and broken ribs. a,b are two independent section radii.
    void Rib(int count,int sides,Func<int,Vector3> centre,Func<int,Vector2> radius,
             Vector3 edge,int kind,float seed,float lit,float ragged,float indent=.24f){
        int begin=points.Count;
        var prev=centre(0);
        Vector3 across=edge;
        for(int i=0;i<=count;i++){
            Vector3 p=centre(i),next=centre(Min(i+1,count));
            Vector3 tangent=Unit(next-prev);
            if(Abs(Vector3.Dot(across,tangent))>.99f)across=Abs(tangent.y)>.63f?Vector3.right:up;
            Vector3 axis=Unit(Vector3.Cross(tangent,across));
            across=Unit(Vector3.Cross(axis,tangent));
            var r=radius(i);
            if(kind==2)floor=p;
            float v=i/(float)count;
            float ao=Min(1,.39f+v*1.78f);
            int start=points.Count;
            for(int j=0;j<sides;j++){
                float a=(j+seed*2)*2*PI/sides+.062f*Sin(4.7f*seed+v*2.38f);
                float x=Cos(a),y=Sin(a);
                float rough=1+ragged*(.397f*Sin(j*4.21f+seed*7.3f)+.571f*Noise(j+.731f,seed*16+i*.87f));
                var n=Unit(across*(x*r.y)+axis*(y*r.x));
                var delta=rough*(across*(x*r.x)+axis*(y*r.y));
                V(p+delta,n,new Vector4(kind,seed+j/(float)sides,v,ao),new Vector4(lit,seed,indent,v));
                if(i>0){
                    int a0=start+j,b=start+(j+1)%sides;
                    Quad(a0-sides,b-sides,b,a0);
                }
            }
            prev=p;
        }
        int end=points.Count-sides;
        for(int j=2;j<sides;j++){
            Tri(begin,begin+j,begin+j-1);Tri(end,end+j-1,end+j);
        }
    }
    Vector3 Tip(int start,int sides,Vector3 toward){
        Vector3 p=points[start];
        for(int j=1;j<sides;j++)if(Vector3.Dot(points[start+j]-p,toward)>0)p=points[start+j];
        return p;
    }
    void Buttresses(){
        int n=piece==0||piece==Hollow.Count-1?6:4;
        for(int side=-1;side<2;side+=2){
            for(int i=0;i<n;i++){
                float t=lo+(i+Rand(.2f,.82f))*Hollow.Chunk/n;
                Vector3 inward=Out(Cave+t)*(-side);
                Vector3 along=Along(Cave+t);
                float pivot=Rand(5.84f,7.83f);
                float j=side>0?32-pivot:pivot;
                var at=Seat(t,j);
                float h=at.y-DepthAt(t);
                float approach=Rand(1.35f,2.28f);
                float forward=Signed()*.74f;
                float extent=Rand(.8f,1.62f);
                float k=t*.51f;
                // Move from rock into air, then back into the spring line.
                Vector3 Centre(int m){
                    float phase=m/5f;
                    return at+up*((phase-.43f)*h*.98f)+along*((phase-.41f)*forward+Sin(1.86f*phase+k)*.44f)+
                        inward*(-1.21f+approach*Sin(PI*phase));
                }
                Vector2 Radius(int m){
                    float v=m/5f;
                    float r=extent*(.36f+.66f*Sin(PI*v));
                    return new Vector2(r*(.91f+.21f*Sin(k+1.054f*m)),r*(.89f+.22f*Cos(.32f*k+1.35f*m)));
                }
                int begin=points.Count;
                Rib(5,7,Centre,Radius,along,0,R(),Opening(t),.223f,.461f);
                // Pin at least one splinter to the swollen part of each column.
                var p=Tip(begin+14,7,inward)-.27f*inward;
                float size=Rand(.5f,1.34f);
                // The approach is downhill. Pull low aisle-side spurs back and
                // point their tips up where they meet the entrance ramp.
                float lip=side<0?Clamp01((-t-Hollow.Span+11)*.16f):0;
                var aim=inward*(size+.44f-.39f*lip)+up*(.341f*size+.36f*lip)+along*(.47f*forward);
                Rib(3,5,m=>p+aim*(m/3f),m=>new Vector2(.821f,.54f)*(1-.24f*m)*size,
                    along,0,R(),Opening(t),.113f);
            }
            for(int i=0;i<4;i++){
                float t=lo+(i+Rand(.07f,.94f))*Hollow.Chunk*.25f;
                Vector3 inward=Out(Cave+t)*(-side),along=Along(Cave+t);
                float v=Rand(.328f,.81f),k=Rand(1.21f,3.62f);
                Vector3 root=Seat(t,side<0?2.47f:29.53f);
                Vector3 dir=up*k+along*(Signed()*.62f);
                // At the foot small shale ribbons are embedded outboard.
                Rib(4,6,m=>root-inward*.23f+dir*(m*.25f)-up*.77f,
                   m=>new Vector2(v*1.968f,.423f*v)*(.51f+.511f*Cos((m-1.11f)*.832f)),along,0,R(),Opening(t),.233f);
            }
        }
        // Seaward outcrops. Make their long profiles visible to players
        // approaching on either of the two adjacent revolutions of the road.
        for(int i=0;i<4;i++){
            int t=lo+2+5*i;
            int j=3+(i+piece*2)%7;
            Vector3 p=Ridge(t,j,true),sea=-Out(t+Cave);
            Vector3 along=Along(t+Cave);
            float k=Rand(.92f,1.87f);
            Vector3 dir=Unit(sea*Rand(.31f,.78f)+up*Rand(.65f,1)+along*Signed()*.23f);
            Rib(6,8,m=>p+dir*((m-2)*2.34f*k)+sea*(2*Sin(.51f*m)),
                m=>new Vector2(2.25f,1.74f)*k*(1-.021f*m*m),along,1,R(),1,.27f);
        }
    }
    // Eroded strata spanning the hollow. A broad fault is left at the
    // abutments, with broken sections revealing a harder bed below it.
    readonly System.Collections.Generic.List<(Vector3 seat,Vector3 axis,float t,float span)> pendants=new();
    void Bridges(){
        int[] places={-131,-116,-46,-39,-18,31,38,99,127};
        foreach(int t in places){
            if(t<lo||t>=hi)continue;
            bool gate=Abs(t)>110,split=t==-39||t==38;
            float bend=1.8f*Sin(.143f*t),fall=1.3f*Cos(.31f*t);
            float height=gate?10.5f:split?16.9f:(t==-18?18.65f:12.95f);
            float breadth=gate?2.15f:split?1.35f:2.02f;
            const int steps=48,sides=12;
            float Seed(int i,float move)=>Noise(.434f*i+move,.57f*t+move);
            float Skirt(int i){
                float x=i/24f-1;
                return .83f*x*x+.23f*Sin(t*.592f+i*.323f)+.18f*Seed(i,.543f);
            }
            Vector3 P(int i){
                float x=i/24f-1;
                float s=t+bend*Sin(x*3.57f)+fall*Cos(x*5.73f)+x*(gate?.18f:3.16f)+.39f*Seed(i,17.52f);
                float u=x*(Side(s,x>0?1:-1)+6.8f);
                float arch=height*(1-.32f*x*x)-1.11f*Sin(6.14f*x+t)+.48f*Sin(14.72f*x-t);
                return Point(s,u,arch+.32f*Seed(i,23.51f)+.64f*Skirt(i));
            }
            Vector2 Radius(int i){
                float r=breadth*(.96f+Skirt(i)*.8f);
                return new Vector2(r*(1.53f+.31f*Seed(i,3)),r*(1.08f+.19f*Sin(.49f*i+.36f*t)));
            }
            var e=Along(Cave+t);
            var cross=Out(Cave+t);
            int keystone=points.Count;
            float tint=Opening(t);
            Rib(steps,sides,P,Radius,e,8,R(),tint,.345f);
            // Tilt the weaker stratum into the arch. It vanishes inside the
            // rock where pressure has bent the other layer over its edge.
            Rib(steps,8,i=>P(i)+e*((.51f+.406f*Sin(.279f*i+.31f*t))*Radius(i).x)+
                up*((.38f+.23f*Seed(i,.72f))*Radius(i).y),
                i=>Vector2.Scale(Radius(i),new Vector2(.583f,.42f)),e,8,R(),tint,.341f);
            // Each broken rock grows from a known part of the cross-section.
            // Interlocking skewed faces, with fewer hanging spurs in the middle.
            for(int j=0;j<2;j++){
                int side=j==0?-1:1;
                for(int i=4+j;i<steps-2;i+=2+(Seed(i,j+.87f)>.15f?1:0)){
                    float gr=Seed(i,.769f+j);
                    float s=Sin(.7f*t+2.393f*i+j);
                    float howFar=Abs(i/24f-1);
                    Vector2 r=Radius(i);
                    Vector3 lip=Tip(keystone+i*sides,sides,e*side-up*(.347f+.23f*gr));
                    Vector3 root=Vector3.Lerp(P(i),lip,.81f);
                    float span=(.71f+howFar*.57f)*(.84f+.24f*gr);
                    float length=Min(3.46f,(.67f+s*.42f+howFar*.88f)*r.y+.62f);
                    // At an entrance the uphill foot of a projecting chip can be
                    // metres higher than the floor below the middle of the sill.
                    float station=At(lip.x,lip.z,Cave+t);
                    var section=Cross(station);
                    float edge=Clamp(Sqrt(lip.x*lip.x+lip.z*lip.z)-section.r,-section.l,section.h);
                    float floorY=Max(section.y,Rise(station,edge,section));
                    float room=lip.y-floorY-(gate?4.97f:5.84f)-span*.72f;
                    if(room<.71f)continue;
                    Vector3 axis=e*(side*(.98f+.32f*s)*span)+cross*(span*(.41f+gr))-
                                 up*Min(room-.24f,length);
                    // Key the spall across the actual outline of the raised bed,
                    // avoiding fragments that would remain inside its core.
                    Vector3 Seat(int k)=>k==0?Vector3.Lerp(P(i),root,.43f):k==1?root:
                        lip+axis*((k-2)*.37f)+cross*(.17f*span*Sin(.68f*k));
                    float width=span*(1.52f+.35f*Sin(i*.8f));
                    Vector2 Cut(int k){
                        float v=k==0?.46f:k==1?1.1f:k==2?.96f:k==3?.64f:.28f+.21f*gr;
                        return new Vector2(width,(.63f+.297f*gr)*span)*v;
                    }
                    Rib(4,7,Seat,Cut,cross,8,.5f+.476f*s,tint,.346f);
                }
            }
            int num=gate?14:7;
            for(int i=0;i<num;i++){
                int ix=6+(int)Rand(0,36);
                var a=Tip(keystone+ix*sides,sides,-up+e*(Signed()*.53f))+up*.36f;
                float drop=Min(Rand(.95f,3.07f),a.y-DepthAt(t)-5.45f);
                Vector3 dir=-up*drop+cross*(.41f*Signed());
                float width=Rand(.32f,.91f),stone=R();
                if(drop<.56f)continue;
                Rib(4,6,m=>a+dir*(m/4f),m=>new Vector2(width,width*.73f)*(1-.229f*m),e,
                    8,stone,tint,.253f);
            }
            // Mineral blooms follow the underside of the fractured sill.
            for(int i=0;i<(gate?5:7);i++){
                int ix=7+(i*13+piece)%35;
                float phase=ix+1.9203f*t+1.731f*i;
                var start=Tip(keystone+ix*sides,sides,-up+e*(.21f*Cos(phase)))+up*.38f;
                float free=start.y-DepthAt(t)-5.78f;
                if(free<.813f)continue;
                var axis=Unit(-up+cross*(.421f*Sin(phase))+e*(.221f*Cos(phase)));
                float span=Min(1.86f+.91f*Cos(phase),free);
                Rib(4,6,k=>start+axis*(span*.129f*k),
                    k=>new Vector2(.72f,.531f)*(1-.203f*k),e,9,.491f,tint,.323f);
                pendants.Add((start,axis,t,span));
            }
        }
    }
    void MineralDrops(){
        foreach(var q in pendants){
            float hue=Rand(.057f,.846f),bright=Lerp(.19f,.71f,Glow(q.t));
            for(int k=0;k<5;k++){
                float bias=k==0?1:Rand(.41f,.83f);
                var dir=Unit(q.axis+new Vector3(Signed(),0,Signed())*(k==0?.07f:.604f));
                float size=Min(.352f,q.span*Rand(.121f,.217f))*bias;
                Prism(q.seat,dir*(q.span*bias),size,k==2?.781f:hue,bright,k==3,5);
            }
        }
    }
}
