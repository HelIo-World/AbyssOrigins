using UnityEngine;
using static UnityEngine.Mathf;

public sealed partial class GalleryWalk {
    public PartyTrail Team=>OnLayer&&Exploring?outing.party:null;
    public Transform Member(int id)=>id==0?actor.transform:guests[id].transform;

    void ShowTeam(bool resume){
        for(int id=1;id<Members;id++)
            if(!EnsureGuest(id))throw new System.InvalidOperationException("Missing party member "+PartyPath(id));
        actor.gameObject.SetActive(true);
        for(int id=1;id<Members;id++)guests[id].gameObject.SetActive(true);
        outing.party??=new PartyTrail(outing.ground,Hero,outing.motor);
        if(!resume)Team.Arrive(Hero);
        else if(Team.Leader!=Hero)PassControl(Hero);
        for(int id=0;id<Members;id++){
            SetRoot(id);
            // Nanachi has a saved skeleton and the selected guest was ferried
            // intact. Only rebuild the newly instantiated companions.
            if(resume&&(id==0||id==Hero))continue;
            ResetMember(id);
            if(resume)PoseMember(id,0,0);
        }
        BindTeam();
        focus.Apply();
    }
    void BindTeam(){
        focus.subject=CurrentActor;
        focus.Companions(Member((Hero+1)%Members),Member((Hero+2)%Members),Hero);
    }
    void HideTeam(){
        focus.Companions();
        for(int id=0;id<Members;id++)Member(id).gameObject.SetActive(id==Hero);
        ReflectHero(CurrentActor);
    }
    void PassControl(int id){
        var last=outing.motor.Position;
        Team.TakeLead(id);
        Hero=id;
        guest=guests[id];
        outing.greet=-1;outing.blend=0;
        outing.motor=Team[id];
        BindTeam();
        outing.orbit.Height=ActorHeight;
        layer.BeforeOrbit(outing.motor.Position,focus.time);
        outing.orbit.Handoff(outing.motor.Position,!paused&&Team.CanPanFrom(last));
        focus.Apply();
        FrameLandscape();
    }
    void SetRoot(int id){
        var m=Team[id];
        Member(id).SetPositionAndRotation(m.Position,Quaternion.Euler(0,m.Yaw+180,0));
    }
    void ResetMember(int id){
        if(id==0)actor.ResetRoam();
        else guests[id].ResetPose();
    }
    void PoseMember(int id,float dt,float degrees){
        var m=Team[id];
        float turn=dt>0?degrees/dt:0;
        float cue=id==Hero?outing.greet:-1;
        if(id==0){
            actor.Roam(dt,m.Velocity,turn,outing.ground);
            if(cue>=0)actor.RambleGesture(cue,outing.blend);
        }else guests[id].Perform(dt,m.Velocity,turn,outing.ground,cue,cue>=0?Abs(outing.blend):0);
    }
    void MoveTeam(float dt,float rotation){
        if(dt>0)Team.Track(dt);
        for(int id=0;id<Members;id++){
            float turn=id==Hero?rotation:0;
            bool recalled=id!=Hero&&dt>0&&Team.Follow(id,dt,out turn);
            SetRoot(id);
            if(recalled){ResetMember(id);Summon(id);}
            PoseMember(id,recalled?0:dt,turn);
        }
    }
}
