using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

internal sealed partial class Geode {
    // Shared ring builder for eroded lintels, slumped columns, small mineral
    // lodes and hanging roots. a,b are two independent section radii.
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
                var aim=inward*(size+.44f)+up*(.341f*size)+along*(.47f*forward);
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
    void Bridges(){
        int[] places={-131,-116,-46,-39,-18,31,38,99,127};
        foreach(int t in places){
            if(t<lo||t>=hi)continue;
            bool gate=Abs(t)>110,split=t==-39||t==38;
            float bend=1.8f*Sin(.143f*t),fall=1.3f*Cos(.31f*t);
            float height=gate?9.12f:split?14.3f:(t==-18?16.35f:10.67f);
            float breadth=gate?2.44f:split?1.14f:1.55f;
            int steps=24;
            Vector3 P(int i){
                float x=i/(float)steps*2-1;
                float s=t+bend*Sin(x*3.57f)+fall*Cos(x*5.73f)+x*(gate?.18f:3.16f);
                float u=x*(Side(s,x>0?1:-1)+6.8f);
                float arch=height*(1-.53f*x*x)-.92f*Sin(6.14f*x+t)+.38f*Sin(14.72f*x-t);
                return Point(s,u,arch);
            }
            Vector2 Radius(int i){
                float x=i/(float)steps*2-1;
                float r=breadth*(.719f+.438f*x*x+.17f*Noise(i*.43f,13+t));
                return new Vector2(r*1.52f,r*(.91f+.18f*Sin(.76f*i+.36f*t)));
            }
            var e=Along(Cave+t);
            int keystone=points.Count;
            Rib(steps,9,P,Radius,e,8,R(),Opening(t),.22f);
            // A secondary thin lip and detached-looking teeth remain anchored
            // to the main rib. No elevated collision surface is added.
            Rib(steps,5,i=>P(i)+e*(.657f*Radius(i).x)+up*.41f,
                i=>Radius(i)*.423f,e,8,R(),Opening(t),.17f);
            int num=gate?14:7;
            for(int i=0;i<num;i++){
                int ix=3+(int)Rand(0,18);
                var a=Tip(keystone+ix*9,9,-up+e*(Signed()*.53f))+up*.27f;
                float drop=Max(.64f,Min(Rand(.85f,2.56f),a.y-DepthAt(t)-5.45f));
                Vector3 dir=-up*drop+Out(Cave+t)*(.25f*Signed());
                float width=Rand(.28f,.72f);
                Rib(3,5,m=>a+dir*(m/3f),m=>new Vector2(width,width*.83f)*(1-.327f*m),e,
                    8,R(),Opening(t),.232f);
            }
            // Hang knotted roots directly from the lower corners. Clumps hug
            // the first sunlit spans and thin to a few brittle central roots.
            int clumps=gate?7:3;
            for(int i=0;i<clumps;i++){
                int ix=5+(i*7+piece)%15;
                float phase=ix+1.9203f*t+1.731f*i;
                var start=Tip(keystone+ix*9,9,-up+e*(.21f*Cos(phase)))+up*.31f;
                float free=start.y-DepthAt(t)-5.78f;
                if(free<.813f)continue;
                var x=Out(Cave+t);
                float span=Min((gate?4.17f:6.83f)*(.71f+.27f*Cos(phase)),free);
                Vector3 Root(int k){
                    float h=k/7f;
                    return start-up*(span*h)+
                        x*(h*(.238f*Sin(1.15f*k+phase)+.453f*Cos(phase)))+
                        e*(h*(.147f*Cos(2.87f*h+phase)+.114f));
                }
                float width=gate?.212f:.17f;
                Rib(7,5,Root,k=>Vector2.one*(width*(1-k*.136f)),x,5,.491f,Opening(t),.211f);
                for(int j=0;j<3;j++){
                    int ix2=j+2;
                    var p=Root(ix2);
                    float h=(5-j)*.191f;
                    var w=Unit(x*(.81f*Sin(j*2.73f+phase))-up*(1.051f-.08f*j)+e*(.374f*Cos(phase+j)));
                    Rib(3,4,k=>p+w*(k*h*.411f)-up*(.123f*k*k*h*.241f),
                        k=>new Vector2(.087f,.053f)*(1-.31f*k),e,gate?6:5,.327f,Opening(t),.206f);
                }
            }
        }
    }
}
