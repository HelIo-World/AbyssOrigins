using UnityEditor;
using UnityEngine;
using System;
public static class RimReview {
    public static void Check(){
        var clip=Resources.Load<AudioClip>(RimMusic.Path);
        var imp=(AudioImporter)AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(clip));
        Debug.Log($"MUSIC {clip.frequency} Hz {clip.channels} ch {clip.samples} frames {clip.loadType} {imp.defaultSampleSettings.compressionFormat}");
        if(clip.samples!=RimMusic.Frames||clip.channels!=2||clip.frequency!=48000||clip.loadType!=AudioClipLoadType.CompressedInMemory)
            throw new Exception("Music source diverged from the score.");
    }
}
