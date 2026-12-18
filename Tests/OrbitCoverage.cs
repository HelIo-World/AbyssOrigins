using System;
using System.IO;
using System.Globalization;
using System.Text.RegularExpressions;
using UnityEngine;
using static UnityEngine.Mathf;
using static OrbitSurvey;

// This offline instrument casts through all of Vale and the main Brook sheet.
// No actor, procedural sky, drifting petals, spray, or instanced foliage in the
// sightline mesh. An open ray is a place to inspect in the matching render.
public static class OrbitCoverage {
    const string Output="Proof/OrbitSurvey/";
    const float Far=150;
    static readonly TrailGround ground=new TrailGround();

    static bool Outside(Vector3 p)=>Abs(p.x)>22||p.y< -2||p.y>20||p.z< -14||p.z>30;

    // Use Dawn's loaded planting groups and the same coarse bounds as Sieve.
    // This is a clearance screen for the lens only, not a pixel visibility test.
    static float[] PlantMargins(){
        string scene=File.ReadAllText("Assets/Moss/Scenes/Dawn.unity");
        var margins=new float[Paths.Length];
        for(int i=0;i<Paths.Length;i++)margins[i]=999;
        int rows=0,points=0;
        foreach(var section in scene.Split(new[]{"  - title: "},StringSplitOptions.None)){
            var match=Regex.Match(section,@"^(\w+)\r?\n\s+swath:[\s\S]*?\brange: [^\r\n]*w: ([.0-9]+)\}\s+wandering: (\d)");
            if(!match.Success||match.Groups[3].Value!="0")continue;
            string group=match.Groups[1].Value;
            float radius=float.Parse(match.Groups[2].Value,CultureInfo.InvariantCulture);
            using var seeds=new BinaryReader(File.OpenRead("Assets/Moss/Models/"+group+".bytes"));
            if(seeds.BaseStream.Length%48!=0)throw new InvalidDataException("Bad bed "+group);
            rows++;
            while(seeds.BaseStream.Position<seeds.BaseStream.Length){
                var root=new Vector3(seeds.ReadSingle(),seeds.ReadSingle(),seeds.ReadSingle());
                float r=radius*seeds.ReadSingle()+.056f;
                seeds.BaseStream.Position+=32;
                points++;
                for(int i=0;i<Paths.Length;i++){
                    var path=Paths[i];
                    Vector3 offset=root-path.start;
                    var span=path.end-path.start;
                    float u=Clamp01(Vector3.Dot(offset,span)/span.sqrMagnitude);
                    margins[i]=Min(margins[i],(offset-u*span).magnitude-r);
                }
            }
        }
        if(rows!=11)throw new InvalidDataException("Missing stationary bed data: "+rows);
        Console.WriteLine($"Stationary planting {rows} beds, {points} bounding spheres.");
        return margins;
    }

    static float Clearance(Crossing path){
        Vector3 move=path.end-path.start;
        float a=0,b=2;
        for(int i=0;i<12;i++){
            float r=.5f*(a+b);
            float d=ground.CameraDistance(path.start,move.normalized,move.magnitude,r);
            if(d>=move.magnitude-.00001f)a=r;
            else b=r;
        }
        return a;
    }

    static void Crossings(){
        var margins=PlantMargins();
        using var trajectory=new StreamWriter(Output+"trajectory.csv");
        using var coverage=new StreamWriter(Output+"regions.csv");
        trajectory.WriteLine("zone,frame,t,x,y,z,dx,dy,dz,fov,center_m,walkable_xz");
        coverage.WriteLine("zone,edge_test,clearance_m_cap2,plant_margin_m,gaze_min_m,walkable_xz_count,poses,rays,open,open_y_nonpositive,hit_outside_bake,hit_over31m,hit_depth_over78m,max_hit_m");
        const int frames=180,width=33,height=19;
        float least=99,plant=99,focus=99;
        int holes=0,rays=0;
        for(int index=0;index<Paths.Length;index++){
            var path=Paths[index];
            float clearance=Clearance(path),front=Far,longest=0;
            int walkable=0,total=0,sky=0,low=0,far=0,deep=0,outside=0;
            for(int j=0;j<=frames;j++){
                path.At((float)j/frames,out var p,out var f);
                float gaze=ground.CameraDistance(p,f,Far,.04f);
                int valid=ground.CanStand(p)?1:0;
                walkable+=valid;
                front=Min(front,gaze);
                trajectory.WriteLine($"{path.name},{j},{Seconds*j/frames:F6},{p.x:F6},{p.y:F6},{p.z:F6},{f.x:F7},{f.y:F7},{f.z:F7},{path.vertical},{gaze:F4},{valid}");
                if(j%(frames/4)!=0)continue;
                var right=Vector3.Cross(Vector3.up,f).normalized;
                var up=Vector3.Cross(f,right);
                float tan=Tan(path.vertical*Deg2Rad*.5f);
                for(int y=0;y<height;y++)for(int x=0;x<width;x++){
                    float u=((x+.5f)*2/width-1)*16f/9;
                    float v=(y+.5f)*2/height-1;
                    Vector3 ray=f+tan*(u*right+v*up);
                    float limit=ray.magnitude*Far;
                    float d=ground.CameraDistance(p,ray.normalized,limit,0);
                    total++;
                    if(d>=limit-.0001f){sky++;if(ray.y<=0)low++;continue;}
                    longest=Max(longest,d);
                    if(d>31)far++;
                    if(d/ray.magnitude>78)deep++;
                    if(Outside(p+ray.normalized*d))outside++;
                }
            }
            coverage.WriteLine($"{path.name},{(index>=EdgeStart?1:0)},{clearance:F4},{margins[index]:F4},{front:F4},{walkable},{frames+1},{total},{sky},{low},{outside},{far},{deep},{longest:F3}");
            least=Min(least,clearance);plant=Min(plant,margins[index]);focus=Min(focus,front);
            if(index<EdgeStart)holes+=low;
            rays+=total;
            if(least<.18f||plant<.18f||focus<1.25f)throw new InvalidDataException("Blocked survey path "+path.name);
        }
        Console.WriteLine($"{Paths.Length} moves / {(frames+1)*Paths.Length} poses / {rays} frustum rays. First {EdgeStart} paths have {holes} open rays at or below the horizon.");
        Console.WriteLine($"Minimum geometry clearance {least:F3} m, static plant margin {plant:F3} m, center sightline {focus:F3} m.");
    }

    static void Horizon(){
        using var groups=new StreamWriter(Output+"horizon.csv");
        using var open=new StreamWriter(Output+"open-rays.csv");
        groups.WriteLine("band,stations,rays,open_down3,open_level,open_up3,hits_over31m,hits_outside_bake,hits_over78m,longest_hit_m");
        open.WriteLine("band,x,y,z,yaw,elevation");
        void Scan(string band,float x0,float x1,float z0,float z1,float grid,float height,bool playable=false){
            int n=0,below=0,flat=0,above=0,far=0,deep=0,outside=0;
            float longest=0;
            for(float x=x0;x<=x1;x+=grid)for(float z=z0;z<=z1;z+=grid){
                var p=new Vector3(x,Max(0,ground.Height(x,z))+height,z);
                if(playable&&!ground.CanStand(p))continue;
                if(ground.CameraDistance(p,Vector3.up,.01f,.4f)<.0099f)continue;
                n++;
                for(int j=0;j<48;j++)for(int angle=-3;angle<=3;angle+=3){
                    float yaw=j*7.5f*Deg2Rad,elevation=angle*Deg2Rad;
                    var f=new Vector3(Sin(yaw)*Cos(elevation),Sin(elevation),Cos(yaw)*Cos(elevation));
                    float d=ground.CameraDistance(p,f,Far,0);
                    if(d>=Far-.0001f){
                        if(angle<0)below++;
                        else if(angle==0)flat++;
                        else above++;
                        open.WriteLine($"{band},{x:F3},{p.y:F4},{z:F3},{j*7.5f:F1},{angle}");
                        continue;
                    }
                    if(d>31)far++;
                    if(d>78)deep++;
                    if(Outside(p+f*d))outside++;
                    longest=Max(longest,d);
                }
            }
            if(n==0)throw new InvalidDataException("No valid stations in "+band);
            groups.WriteLine($"{band},{n},{144*n},{below},{flat},{above},{far},{outside},{deep},{longest:F3}");
            Console.WriteLine($"{band}: {144*n} rays, open at -3 / 0 / +3 degrees {below} / {flat} / {above}, longest solid hit {longest:F2} m.");
        }
        Scan("bank_low",-14,3,-9,7,.75f,1.4f,true);
        Scan("bank_high",-14,3,-9,7,.75f,5,true);
        Scan("detail_low",-17,17,-10,24,2,1.6f);
        Scan("detail_high",-17,17,-10,24,2,6);
        Scan("rim_low",-21,21,-13,29,3,1.6f);
        Scan("rim_high",-21,21,-13,29,3,8);
        Scan("rim_aerial",-21,21,-13,29,3,16);
        Scan("outside",-32,32,-24,38,5,1.6f);
    }

    public static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        Directory.CreateDirectory(Output);
        Crossings();
        Horizon();
    }
}
