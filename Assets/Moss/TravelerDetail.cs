using UnityEngine;
using UnityEngine.Rendering;

// The shot size, not the scene name, controls the resolution. All passes
// including the mirror and contour reference the same pair of filters.
[ExecuteAlways,DisallowMultipleComponent]
public sealed class TravelerDetail : MonoBehaviour{
    public Mesh close,walk,hill;
    public MeshFilter body,ink;
    [Range(-1,2)]public int test=-1;
    public int shown {get;private set;}
    int current=-1;
    void Swap(int level){
        if(!body||!ink)return;
        Mesh next=level==0?close:level==1?walk:hill;
        if(!next||body.sharedMesh==next&&ink.sharedMesh==next)return;
        body.sharedMesh=next;ink.sharedMesh=next;
    }
    public float Pixels(Camera cam){
        float dist=Mathf.Max(.05f,Vector3.Dot(cam.transform.forward,transform.TransformPoint(new Vector3(0,.604f,0))-cam.transform.position));
        float extent=cam.orthographic?cam.orthographicSize:Mathf.Tan(cam.fieldOfView*.5f*Mathf.Deg2Rad)*dist;
        return .605f*transform.lossyScale.y*cam.pixelHeight/extent;
    }
    // A prominent subject needs its silhouette even on a small screen.
    // On large targets an absolute pixel threshold still promotes finer detail.
    // Avoid chasing a vanishingly small target when a window is minimized.
    public static int SelectLevel(float pixels,int shortEdge,int last){
        float fine=Mathf.Clamp(.396f*shortEdge,196f,523f);
        float middle=Mathf.Clamp(.176f*shortEdge,84f,217f);
        if(pixels>=fine*(last==0?482f/523f:1f))return 0;
        if(pixels>=middle*(last==1?195f/217f:1f))return 1;
        return 2;
    }
    public int Level(Camera cam){
        if(test>=0)return test;
        int last=Application.isPlaying&&cam.cameraType==CameraType.Game?current:-1;
        return SelectLevel(Pixels(cam),Mathf.Min(cam.pixelHeight,cam.pixelWidth),last);
    }
    void Before(ScriptableRenderContext ctx,Camera cam){
        if(cam.cameraType==CameraType.Preview||cam.cameraType==CameraType.Reflection)return;
        shown=Level(cam);
        if(cam.cameraType==CameraType.Game)current=shown;
        Swap(shown);
    }
    void After(ScriptableRenderContext ctx,Camera cam){
        // Leave the serialized source untouched when working in the editor.
        if(!Application.isPlaying)Swap(0);
    }
    void OnEnable(){
        RenderPipelineManager.beginCameraRendering+=Before;
        RenderPipelineManager.endCameraRendering+=After;
    }
    void OnDisable(){
        RenderPipelineManager.beginCameraRendering-=Before;
        RenderPipelineManager.endCameraRendering-=After;
        Swap(0);
    }
}

