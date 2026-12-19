using UnityEngine;
public sealed class FourthPlants : ScriptableObject {
    public Mesh[] varieties,beacons,fliers;
    public Material creeper;
    public ComputeShader divide;
    public Material dye;
    [System.Serializable] public struct Crown {
        public int kind,family;
        public float x,y,z,yaw,sx,sy,sz;
    }
    [System.Serializable] public struct Landing {
        public int source,lane,deck;
        public float depth,x,y,z,radius;
    }
    public Crown[] cups;
    public Landing[] rain;
    public Mesh[] table,stems,principal;
    public Material crownPaint;
    public Mesh[] rime;
    public byte[] frost;
    public Material rimePaint;
    public const int Count=11;
}