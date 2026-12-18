using UnityEngine;
// Sample the stratum of the active walker. 0 stone/water, 1 fault, 2 cups,
// 3 shelter, 4 graves, 5 crystal, 6 ice, 7 garden, 8 forest, 9 frost, 10 sea.
public interface IFourthSoil {
    int Soil(float x,float z,out float y,out float fertility);
    Vector3 Up(float x,float z);
}
