using UnityEngine;

// One musical clock for the main garden, the atlas, the road and the return
// from Study. No character or biome owns the clip. Leave the OS mixer alone.
public sealed class RimMusic : MonoBehaviour {
    public const string Path="Score/RainOnTheRim";
    public const int Frames=7376896;
    static RimMusic player;
    GalleryWalk home;
    AudioSource stream,foley;
    bool soundRunning;
    // Effects only. Keep the continuous music clock independent of any
    // cinematic replay and allow pauses without losing the contact cues.
    void FaultSound(){
        if(!home.InPrologue){
            if(foley&&soundRunning)foley.Stop();
            soundRunning=false;
            return;
        }
        if(!foley){
            foley=gameObject.AddComponent<AudioSource>();
            foley.playOnAwake=false;foley.spatialBlend=0;foley.dopplerLevel=0;
            foley.loop=false;foley.priority=24;foley.bypassReverbZones=true;
            foley.clip=Resources.Load<AudioClip>("Score/FaultFoley");
        }
        if(!foley.clip)return;
        float t=home.PrologueTime;
        bool playing=Application.isFocused&&t>0&&!home.ProloguePaused;
        foley.volume=quiet?0f:1f;
        if(!playing){
            if(soundRunning)foley.Pause();
            soundRunning=false;
        }else if(!soundRunning||Mathf.Abs(foley.timeSamples/(float)foley.clip.frequency-t)>.095f){
            if(t>foley.clip.length-.045f)return;
            foley.timeSamples=Mathf.Clamp(Mathf.RoundToInt(t*foley.clip.frequency),0,foley.clip.samples-1);
            if(!soundRunning)foley.Play();
            soundRunning=true;
        }
    }
    bool quiet;
    float level;
    public static void Follow(GalleryWalk camera){
        if(!Application.isPlaying)return;
        if(!camera.TryGetComponent<AudioListener>(out _))camera.gameObject.AddComponent<AudioListener>();
        if(!player){
            var music=new GameObject("Rain on the Rim");
            DontDestroyOnLoad(music);
            player=music.AddComponent<RimMusic>();
            player.stream=music.AddComponent<AudioSource>();
            var src=player.stream;
            src.playOnAwake=false;
            src.loop=true;
            src.volume=0;
            src.spatialBlend=0;
            src.dopplerLevel=0;
            src.priority=32;
            src.bypassReverbZones=true;
            src.clip=Resources.Load<AudioClip>(Path);
            if(!src.clip){Debug.LogError("Missing music at "+Path);return;}
            if(!Application.isBatchMode)src.Play();
        }
        player.home=camera;
    }
    public static bool Toggle(){
        if(!player)return false;
        return player.quiet=!player.quiet;
    }
    public static bool Bound => player && player.stream && player.stream.clip &&
        player.stream.clip.samples==Frames && player.stream.clip.channels==2 &&
        player.stream.clip.frequency==48000 && player.stream.loop &&
        player.stream.spatialBlend==0 && player.home && player.home.GetComponent<AudioListener>();
    void Update(){
        if(Application.isBatchMode||!home||!stream)return;
        FaultSound();
        float target=quiet||!Application.isFocused?0f:home.InPrologue?.24f:home.studio?.10f:home.MapOpen?.225f:.39f;
        float seconds=quiet?.16f:target<level?.64f:1.5f;
        level=Mathf.MoveTowards(level,target,Time.unscaledDeltaTime*.39f/seconds);
        stream.volume=level;
    }
    void OnDestroy(){if(player==this)player=null;}
}
