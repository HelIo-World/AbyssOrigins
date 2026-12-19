using UnityEngine;
using static UnityEngine.Mathf;

// Same atlas and card lettering as the full FieldBook. Units in the plate
// are painter's points (the source bitmap is printed at double density).
public sealed partial class FieldBook {
    Texture2D dial;
    void Stamp(float x,float y,float sx,float sy,float w,float h){
        if(!dial)dial=Resources.Load<Texture2D>("FieldBook/Dial");
        GUI.DrawTextureWithTexCoords(At(x,y,w,h),dial,
            new Rect(sx/512,1f-(sy+h)/256,w/512,h/256));
    }
    void Margin(){
        k=Min(Screen.width/340f,Clamp(Screen.height/834f,.78f,1.9f));
        left=Round(21*k);top=Round(21*k);
    }
    public void Invite(float weight){
        var old=GUI.color;
        Margin();
        GUI.color=new Color(1,1,1,weight);
        Stamp(0,0,0,95,198,60);
        GUI.color=old;
    }
    public void Guide(float s,float angle,bool landed,float veil,float card,bool hidden,float depth){
        if(disposed||Screen.width<64||Screen.height<64)return;
        var old=GUI.color;var matrix=GUI.matrix;
        try{
            if(veil>0){
                GUI.color=new Color(.051f,.106f,.111f,.99f*veil);
                GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),Texture2D.whiteTexture);
            }
            if(hidden)return;
            Read();
            Margin();
            int label=54+Descent.Closest(s);
            float wide=plate[label].width*.5f;
            float opacity=1f-veil;
            if(card>0&&!landed){
                // Hold this near the upper edge once the landscape appears.
                GUI.color=new Color(1,1,1,card);
                left=Round(.5f*Screen.width-146*k);
                top=Round(.17f*Screen.height-44*k);
                Stamp(0,0,0,165,300,88);
                Art(label,146-wide*.455f,8,.91f);
                opacity*=1-card;
                Margin();
            }
            if(opacity<=0)return;
            // The left corner belongs to the party. Keep the atlas dial
            // and depth legend together on the opposite side.
            left=Round(Screen.width-333*k);
            if(Screen.width/k<755)top=Round(230*k);
            GUI.color=new Color(1,1,1,opacity);
            Stamp(44,0,0,0,268,81);
            Art(label,90,9,Min(.84f,198f/wide));
            Number(RoundToInt(depth),137,45,.8f);
            Stamp(0,-5,277,1,90,90);
            if(landed)Stamp(22,26,304,111,46,28);
            else{
                GUIUtility.RotateAroundPivot(angle,new Vector2(left+45*k,top+40*k));
                Stamp(5,0,393,6,80,80);
            }
        }finally{GUI.matrix=matrix;GUI.color=old;}
    }
}
