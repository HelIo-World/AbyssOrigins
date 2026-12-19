using UnityEngine;

// A projected coverage test with a small transition zone for the reflected pass. The first
// plane holds low estimates, the next holds filtered surface heights. The bank points
// follow. Untracked cameras and invalid data always draw.
public static class Cove {
    public static float Estimate(Camera camera,TextAsset coverage,Vector3 origin=default){
        if(!camera||camera.orthographic||!coverage)return 1f;
        var t=camera.transform;
        Vector3 eye=t.position-origin,z=t.forward,x=t.right,y=t.up;
        // The field camera can see the little headwater from well past
        // the last surveyed bank. Estimate its projected size there too.
        // Close to the surface a thin sheet can still fill the whole image.
        float radius=Mathf.Max(Mathf.Abs(eye.x),Mathf.Abs(eye.z));
        if(radius<=24&&eye.y<.27f)return 1f;
        var a=coverage.GetData<float>();
        const int detail=256*256,water=detail+513*513;
        if(a.Length<water+4)return 1f;
        float fraction=0;
        float v=Mathf.Tan(camera.fieldOfView*.5f*Mathf.Deg2Rad),u=camera.aspect*v;
        for(int k=water;k+3<a.Length;k+=4){
            if(a[k+3]==0)continue;
            Vector3 b=new Vector3(a[k],a[k+1],a[k+2]);
            Vector3 delta=b-eye;
            float d=Vector3.Dot(delta,z);
            if(d<-.22f||d>camera.farClipPlane+1||
                Mathf.Abs(Vector3.Dot(delta,x))>d*u+.174f||
                Mathf.Abs(Vector3.Dot(delta,y))>d*v+.084f)continue;
            // Work from the viewer outwards. Only a definitely higher
            // patch of ground can reject a sample of the water footprint.
            bool blocked=false;
            Vector3 step=delta*(.311f/Mathf.Max(.25f,Mathf.Abs(delta.x)+Mathf.Abs(delta.z)));
            // Start at the pool when the viewer is outside the surveyed
            // square. Unknown terrain is never considered an occluder.
            bool inbound=radius<=24;
            Vector3 p=inbound?eye+step:b-step;
            for(int j=1;j<=105&&(inbound?Vector3.Dot(b-p,delta):Vector3.Dot(p-eye,delta))>0;j++,p+=inbound?step:-step){
                int ix=(int)(p.x*4+128),iz=(int)(p.z*4+128);
                if((uint)ix>255u||(uint)iz>255u)break;
                int fx=(int)(p.x*8+256.5f),fz=(int)(p.z*8+256.5f);
                if((uint)fx>512u||(uint)fz>512u)break;
                if(a[iz*256+ix]>p.y+.026f||a[detail+fz*513+fx]>p.y+.014f){blocked=true;break;}
            }
            if(!blocked){
                // Estimate the projected area of each sample, including foreshortening.
                float dz=Mathf.Max(.16f,d);
                fraction+=.246f*.18f*Mathf.Abs(eye.y-b.y)/(4*v*u*dz*dz*dz);
                if(fraction>=.0105f)return 1f;
            }
        }
        return Mathf.SmoothStep(0f,1f,Mathf.InverseLerp(.0042f,.0105f,fraction));
    }
}
