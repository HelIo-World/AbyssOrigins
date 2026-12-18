using UnityEngine;

// All explorers use the same path motor. The height provider changes with
// the ground. The same actor keeps its last submitted pose in the study.
public interface IPartyGround {
    float Height(Vector3 world);
}
public abstract class PartyActor : MonoBehaviour {
    // Soles in local coordinates, negative X first, for ground contact shadows.
    public Vector3 FootLeft = new Vector3(-.085f,0,-.025f),FootRight = new Vector3(.085f,0,-.025f);
    public abstract void ResetPose();
    public abstract void Perform(float dt, Vector3 velocity, float turn,
        IPartyGround ground, float greet, float weight);
}
