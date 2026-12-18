using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Two short extensions to the ancient trees. A knot contains a centre in
// Dawn world metres and its radius. The high ends merge with existing limbs.
// No camera-dependent placement, motion, lighting override or sky geometry.
public sealed class OrbitBackdropGrove {
    public readonly List<Vector3> points=new List<Vector3>(),normals=new List<Vector3>();
    public readonly List<Vector4> bark=new List<Vector4>();
    public readonly List<Vector2> ambient=new List<Vector2>();
    public readonly List<Color32> pigment=new List<Color32>();
    public readonly List<int> triangles=new List<int>();

    public static OrbitBackdropGrove West(){
        var g=new OrbitBackdropGrove();
        // The old buttress curves into Ancient 2 34. Its fluted waist is
        // visible between Ancient 2 32 and 1 27 from the playable bank.
        g.Limb(16,3,.81f,
            new Vector4(-58,1,27.3f,6.7f),new Vector4(-55.8f,7.6f,25.9f,5.9f),
            new Vector4(-54.8f,12.4f,24.6f,5.12f),new Vector4(-55.6f,17.3f,22.8f,5.05f),
            new Vector4(-55.8f,22.2f,21.4f,4.45f),new Vector4(-54,27.2f,22.8f,3.21f),
            new Vector4(-51,32.4f,25.1f,2.36f),new Vector4(-51.8f,37,26.2f,.87f));
        // A closer root crosses the lower left edge of the opening.
        g.Limb(11,3,2.48f,
            new Vector4(-47.6f,4.1f,14.5f,2.38f),new Vector4(-47.6f,8.7f,16.5f,1.92f),
            new Vector4(-48.8f,12.6f,17.2f,1.55f),new Vector4(-49.8f,16.2f,16.4f,1.21f),
            new Vector4(-49,19.4f,14.3f,1.05f),new Vector4(-48.2f,23.5f,15.6f,.92f));
        g.Limb(8,3,4.28f,
            new Vector4(-49.6f,13.1f,17.1f,.94f),new Vector4(-49.5f,15.6f,18.3f,.71f),
            new Vector4(-48.1f,17.7f,18.9f,.49f),new Vector4(-46.4f,20.7f,18.1f,.59f));
        g.Limb(6,3,1.1f,
            new Vector4(-47.2f,18.5f,18.8f,.22f),new Vector4(-47.1f,17,18.55f,.17f),
            new Vector4(-47.4f,15.6f,18.64f,.12f),new Vector4(-47.41f,13.7f,18.7f,.028f));

        // A bent buttress bridges the smaller western fork at Ancient 2 30.
        g.Limb(11,3,1.98f,
            new Vector4(-49.5f,1,-6.2f,4.8f),new Vector4(-52.5f,6.6f,-4.8f,4.32f),
            new Vector4(-54.3f,12.7f,-5.1f,4.12f),new Vector4(-53.2f,17.6f,-5.23f,3.93f),
            new Vector4(-50.4f,21.5f,-6.65f,3.32f),new Vector4(-45.1f,25.8f,-9.8f,1.73f));
        return g;
    }

    public static OrbitBackdropGrove North(){
        var g=new OrbitBackdropGrove();
        // Beyond the two overlapping trunks on the cliff, the crown bends
        // away from the light well and into the line of Ancient 2 38.
        g.Limb(16,3,3.71f,
            new Vector4(-29.9f,2.5f,64.3f,6.45f),new Vector4(-32.1f,8.6f,62.8f,5.9f),
            new Vector4(-33.6f,13.3f,61.5f,4.75f),new Vector4(-33,18.6f,61.8f,4.96f),
            new Vector4(-33.2f,23.4f,63.4f,4.31f),new Vector4(-36.1f,28.8f,63.4f,3.37f),
            new Vector4(-41.4f,32.7f,60.7f,2.84f),new Vector4(-47.1f,37.4f,59.7f,1.6f));
        g.Limb(11,3,1.53f,
            new Vector4(-23.1f,4.2f,56.4f,2.68f),new Vector4(-25.8f,9.3f,54.2f,1.89f),
            new Vector4(-29.8f,13.4f,54.6f,1.49f),new Vector4(-32.4f,17.1f,55.7f,1.24f),
            new Vector4(-32.1f,21.3f,57.5f,1.05f),new Vector4(-33.2f,23.7f,60.1f,.77f));
        g.Limb(9,3,5.84f,
            new Vector4(-29.7f,13.6f,54.7f,1.13f),new Vector4(-29.1f,16.6f,54.8f,.81f),
            new Vector4(-27.2f,18.7f,55.7f,.66f),new Vector4(-26.9f,21.5f,57.8f,.62f),
            new Vector4(-30.7f,26.1f,62.3f,.45f));
        g.Limb(6,3,.51f,
            new Vector4(-28.1f,17.97f,55.2f,.24f),new Vector4(-28.3f,16.4f,55.8f,.21f),
            new Vector4(-28.3f,14.7f,55.7f,.11f),new Vector4(-28.1f,13.3f,55.2f,.025f));

        // A single crooked stem continues the line of Ancient 2 37.
        g.Limb(12,3,2.42f,
            new Vector4(-40.8f,2.2f,35.3f,5.11f),new Vector4(-47.1f,8.6f,42.1f,4.62f),
            new Vector4(-51.9f,14.8f,45.5f,4.44f),new Vector4(-53.9f,20.3f,44.7f,3.86f),
            new Vector4(-53.5f,26.1f,41.7f,4.15f),new Vector4(-53.8f,32.8f,40.6f,4.2f),
            new Vector4(-54.8f,36.7f,44.5f,2.76f),new Vector4(-55.3f,39.7f,50.2f,1.43f));
        return g;
    }

    static Vector4 Curve(Vector4[] p,int index,float t){
        var a=p[Max(0,index-1)];var b=p[index];
        var c=p[index+1];var d=p[Min(index+2,p.Length-1)];
        return b+.5f*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));
    }

    void Limb(int sides,int cuts,float phase,params Vector4[] path){
        int first=points.Count,rows=(path.Length-1)*cuts;
        var side=Vector3.forward;
        var last=Vector3.zero;
        float span=0;
        for(int j=0;j<=rows;j++){
            int k=Min(j/cuts,path.Length-2);
            float f=(float)j/cuts-k;
            var knot=Curve(path,k,f);
            Vector3 center=knot;
            Vector3 line=Curve(path,k,f+.01f)-Curve(path,k,f-.01f);
            line.Normalize();
            // Transport each ring along the last one so the bark grain does
            // not spin at vertical tangencies or flip at a change of bend.
            side=(side-Vector3.Dot(line,side)*line).normalized;
            Vector3 across=Vector3.Cross(line,side);
            if(j>0)span+=(center-last).magnitude;
            last=center;
            for(int i=0;i<sides;i++){
                float u=(float)i/sides,a=2*PI*u;
                float wave=Sin(a*3+phase+.095f*span);
                float rib=Cos(a*5-.124f*span+phase*.381f);
                float r=knot.w*(1+.048f*wave+.039f*rib+.051f*Cos(2*a-phase));
                points.Add(center+r*(Cos(a)*side+Sin(a)*across));
                // Use the same pigment range, axial UVs, material ID and
                // contact channels measured on Vale's distant trees.
                float moss=.46f+.23f*wave+.17f*Sin(a+span*.39f);
                pigment.Add(new Color32((byte)(41+9*moss),(byte)(81+22*moss),(byte)(62+12*moss),255));
                bark.Add(new Vector4(u,span,35,.97f+.03f*rib));
                ambient.Add(new Vector2(1,.71f+.28f*moss));
                if(j==0)continue;
                int lo=first+(j-1)*sides;
                int x=lo+i,y=lo+(i+1)%sides;
                Add(x,y,x+sides);Add(y,y+sides,x+sides);
            }
        }
        // The cut ends are embedded. Smooth normals follow both longitudinal
        // bends and the slight ridges round the trunk without duplicating UVs.
        for(int j=0;j<=rows;j++)for(int i=0;i<sides;i++){
            int row=first+j*sides;
            var ring=points[row+(i+1)%sides]-points[row+(i+sides-1)%sides];
            var axial=points[first+Min(rows,j+1)*sides+i]-points[first+Max(0,j-1)*sides+i];
            normals.Add(Vector3.Cross(ring,axial).normalized);
        }
        Seal(first,path[0],path[1],sides,false);
        Seal(first+rows*sides,path[path.Length-1],path[path.Length-2],sides,true);
    }

    void Seal(int first,Vector4 knot,Vector4 other,int sides,bool top){
        int peak=points.Count;
        Vector3 direction=(Vector3)knot-(Vector3)other;
        direction.Normalize();
        points.Add((Vector3)knot+direction*(knot.w*.28f));
        normals.Add(direction);
        bark.Add(bark[first]);ambient.Add(ambient[first]);pigment.Add(pigment[first]);
        for(int i=0;i<sides;i++){
            int a=first+i,b=first+(i+1)%sides;
            if(top)Add(peak,a,b);else Add(peak,b,a);
        }
    }

    void Add(int a,int b,int c){
        triangles.Add(a);triangles.Add(b);triangles.Add(c);
    }
}
