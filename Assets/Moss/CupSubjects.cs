using UnityEngine;
using UnityEngine.Rendering.RenderGraphModule;

// Water-only submissions use the streamed instances and visibility bounds.
// No duplicate scene, lights, animators or physics objects.
public sealed partial class FourthWorld {
    internal void CastBank(RasterGraphContext ctx,Plane[] planes,Vector3 eye,float level,Material wash,int pass){
        if(disposed)return;
        landmarks.CastBank(ctx,planes,eye,level,wash,pass);
        forest.CastBank(ctx,planes,eye,level,wash,pass);
    }
}
public sealed partial class Ornaments {
    internal void CastBank(RasterGraphContext ctx,Plane[] sides,Vector3 eye,float level,Material wash,int pass){
        if(!awake||disposed||center<0)return;
        foreach(var page in pages){
            if(page==null||page.id<0||page.count==0||page.box.SqrDistance(eye)>85*85)continue;
            for(int j=0;j<page.count;j++){
                ref var t=ref page.items[j];
                if(t.art.id is not ("Elder" or "Vault" or "Lichen" or "Slate" or "Crooked"))continue;
                if(t.box.max.y<=level||t.box.SqrDistance(eye)>85*85||!GeometryUtility.TestPlanesAABB(sides,t.box))continue;
                var mesh=t.art.far.mesh;
                if(mesh)ctx.cmd.DrawMesh(mesh,t.matrix,wash,0,pass);
            }
        }
    }
}
public sealed partial class GobletForest {
    internal void CastBank(RasterGraphContext ctx,Plane[] sides,Vector3 eye,float level,Material wash,int pass){
        if(!ready||disposed)return;
        // A single stable crown LOD per species. Their reflected canopies
        // break up before the last 85 metres of mist.
        for(int form=0;form<9;form+=3){
            int n=0;
            foreach(var tree in trees){
                if(tree.form!=form||tree.box.max.y<level||tree.box.SqrDistance(eye)>85*85||
                    !GeometryUtility.TestPlanesAABB(sides,tree.box))continue;
                batch[n++]=tree.matrix;
                if(n==Packet){
                    ctx.cmd.DrawMeshInstanced(assets[form+2],0,wash,pass,batch,n);
                    n=0;
                }
            }
            if(n>0)ctx.cmd.DrawMeshInstanced(assets[form+2],0,wash,pass,batch,n);
        }
    }
}

public sealed partial class Wildlife {
    readonly MaterialPropertyBlock school=new MaterialPropertyBlock();
    int submerged=-2;
    internal void Below(RasterGraphContext ctx){
        if(creek||disposed)return;
        int n=0;
        // Draw() has already submitted the visible portion to the normal
        // pass, so the instance scratch space is free for the lower half.
        for(int i=0;i<Count;i++){
            ref var fish=ref live[i];
            if(fish.species!=FaunaKind.Demon||fish.inBrook||bucket[i]<0)continue;
            var rot=Quaternion.LookRotation(fish.head,fish.up)*Quaternion.AngleAxis(-fish.bank,Vector3.forward);
            matrices[n]=Matrix4x4.TRS(fish.at,rot,Vector3.one*fish.size);
            wave[n]=fish.cycle;
            pigment[n++]=fish.scent;
        }
        if(n==0)return;
        if(submerged==-2)submerged=assets.gouache.FindPass("Submerged");
        if(submerged<0)return;
        school.SetVectorArray(Motion,wave);
        school.SetVectorArray(Flair,pigment);
        ctx.cmd.DrawMeshInstanced(assets.near[(int)FaunaKind.Demon],0,assets.gouache,submerged,matrices,n,school);
    }
}
