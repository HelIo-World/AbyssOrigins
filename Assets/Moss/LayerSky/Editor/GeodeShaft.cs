using UnityEngine;
using static UnityEngine.Mathf;
using static Descent;

internal sealed partial class Geode {
    void Lightwell(){
        // Opaque rock is missing at these windows on both sides of the vault.
        // Three skewed, ragged ribbons fall through each aperture. Their
        // intersection with the opaque depth buffer continues onto the road.
        int t=piece==2?-77:piece==6?11:77;
        Vector3 x=Out(Cave+t),z=Along(Cave+t);
        var p=Point(t,LightOffset(t),Crown(t)+1.62f);
        float height=Crown(t)+11.6f;
        float width=piece==6?2.86f:2.21f;
        float span=piece==6?9.42f:piece==2?7.22f:6.31f;
        // A single convex box. Evaluate all three sub-beams inside it in
        // view space and avoid double contribution when entering the shaft.
        Vector3 tilt=-up-.147f*x+.096f*z;
        int k=points.Count;
        for(int j=0;j<8;j++){
            float h=(j&4)==0?-2f:height;
            var corner=p+tilt*h+x*((j&1)==0?-width*1.86f:width*1.86f)+z*((j&2)==0?-span*1.37f:span*1.37f);
            V(corner,x,new Vector4(p.x,p.y,p.z,width),new Vector4(span,height,piece,piece==6?1:.72f));
        }
        // vertex basis X, Z, down is right handed
        Quad(k,k+2,k+3,k+1);Quad(k+4,k+5,k+7,k+6);
        Quad(k,k+1,k+5,k+4);Quad(k+2,k+6,k+7,k+3);
        Quad(k,k+4,k+6,k+2);Quad(k+1,k+3,k+7,k+5);
    }
}
