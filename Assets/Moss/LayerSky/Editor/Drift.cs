using UnityEngine;
using static UnityEngine.Mathf;
using RNG=System.Random;

public static partial class LayerSkyBuild {
    static void Rains(Shape rain){
        var rng=new RNG(319791);
        // Each vein is a thin family of parallel streams. The relative phase
        // and width change, the anchor remains fixed in the world.
        for(int j=0;j<43;j++){
            float angle=j*2.39996323f+Draw(rng,-.137f,.137f);
            float r=Draw(rng,18,134);
            Vector3 axis=Pole(angle,0,r);
            int count=rng.Next(1,4);
            for(int k=0;k<count;k++) {
                Vector3 centre=axis+Pole(Draw(rng,0,Tau),0,k*Draw(rng,.66f,3.83f));
                float width=k==0?Draw(rng,.365f,1.21f):Draw(rng,.24f,.59f);
                float phase=Draw(rng,-.971f,-.021f);
                for(int h=0;h<=48;h++){
                    float along=16.5f*(h-24);
                    rain.Vertex(centre,new Vector4(-1,along,width,phase));
                    rain.Vertex(centre,new Vector4( 1,along,width,phase));
                    int i=rain.Count-1;
                    if(h>0)rain.Quad(i-3,i-2,i,i-1);
                }
            }
        }
        for(int j=0;j<16;j++){
            // The same per-particle seed in every slot. Changing the order
            // in which sectors supply cups cannot make a spray pulse.
            var droplets=new RNG(91682);
            for(int k=0;k<42;k++){
                float seed=(k+.5f)/42;
                float angle=Draw(droplets,0,Tau),d=Draw(droplets,.091f,.69f);
                float size=k<13?Draw(droplets,.351f,.711f):k<27?Draw(droplets,.067f,.234f):Draw(droplets,.0091f,.038f);
                rain.Quad(Pole(angle,Draw(droplets,.11f,.93f),d),size,j+seed);
            }
        }
    }
    static partial void Drift(){
        Shape rain=new Shape(),wind=new Shape();
        Rains(rain);
        Piece("Shower",rain.Finish(534));
        var rng=new RNG(761287);
        for(int j=0;j<4;j++){
            int count=j==0?1078:j==1?228:j==2?138:419;
            for(int k=0;k<count;k++) {
                float size=j==0?Draw(rng,.0067f,.026f):
                    j==1?Draw(rng,.052f,.151f):j==2?Draw(rng,.041f,.076f):Draw(rng,.006f,.019f);
                Vector3 pos=new Vector3(Draw(rng,0,1),Draw(rng,0,1),Draw(rng,0,1));
                wind.Quad(pos,size,j+Draw(rng,.0007f,.999f));
            }
        }
        Piece("Spindrift",wind.Finish(38));
    }
}
