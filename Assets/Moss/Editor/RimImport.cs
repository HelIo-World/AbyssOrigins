using UnityEditor;
using UnityEngine;

// Preserve the exact duration of the cyclic master and decode as it plays.
// This effect is intentionally restricted to the one stereo music file.
sealed class RimImport : AssetPostprocessor {
    void OnPreprocessAudio(){
        if(assetPath!="Assets/Resources/"+RimMusic.Path+".wav")return;
        var track=(AudioImporter)assetImporter;
        var settings=track.defaultSampleSettings;
        settings.loadType=AudioClipLoadType.CompressedInMemory;
        settings.compressionFormat=AudioCompressionFormat.Vorbis;
        settings.sampleRateSetting=AudioSampleRateSetting.PreserveSampleRate;
        settings.quality=.81f;
        settings.preloadAudioData=true;
        track.defaultSampleSettings=settings;
        track.forceToMono=false;
        track.ambisonic=false;
    }
}
