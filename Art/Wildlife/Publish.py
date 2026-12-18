"""Finish the in-engine film from its shot list. Original score with CC0 notes documented in Art/Music/VSCO/sources.json."""
from pathlib import Path
import argparse, csv, json, os, subprocess
p = argparse.ArgumentParser()
p.add_argument('encoder', help="ffmpeg or a path to it with ffprobe alongside")
p.add_argument('--credits-only', action='store_true')
opt = p.parse_args()
home = Path(__file__).resolve().parents[2] / "Proof/Wildlife"
os.chdir(home)
def run(*args, **kw):
    return subprocess.run(args, check=True, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0), **kw)
def probe(name):
    exe = str(Path(opt.encoder).with_name('ffprobe'+Path(opt.encoder).suffix))
    return json.loads(run(exe,'-v','error','-show_streams','-show_chapters','-of','json',name,stdout=subprocess.PIPE).stdout)
def clock(seconds):
    n = round(seconds * 100)
    return "%d:%02d:%02d.%02d" % (n // 360000, n//6000 % 60, n//100 % 60, n % 100)
with open('Footage/encounters.tsv',encoding='utf-8-sig') as f:
    shots=list(csv.DictReader(f,delimiter='\t'))
n = 0
for i,r in enumerate(shots):
    assert int(r['cut']) == i and int(r['frame'])==n
    n += int(r['count'])
assert len(shots)==27 and n==4611
ch = [
 (0,"红色裂颚蛇","Crimson Splitjaw"), (2,"锤嘴鸟","Hammerbeak"), (4,"扁蔓鱿","Kazura Squid"),
 (6,"蘑菇熊","Shroombear"), (8,"穿弹兽","Orb Piercer"), (11,"蘑菇熊","Shroombear"),
 (13,"魔鱼","Demonfish"), (16,"拟花虫","Amaranthine-Deceptor"), (19,"蘑菇熊","Shroombear"),
 (21,"锤嘴鸟","Hammerbeak"), (23,"亡骸之海","Hamashirama"),
]
subs=r"""[Script Info]
Title: 晨间水路 · 生物观察
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
YCbCr Matrix: TV.709
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Name,Microsoft YaHei,52,&H00EEF8FF,&H00FFFFFF,&H70110F06,&H50110F06,0,0,0,0,100,100,5,0,1,1.4,1.7,1,0,0,0,1
Style: Place,Microsoft YaHei,25,&H00DBEDFA,&H00FFFFFF,&H60110F06,&H50110F06,0,0,0,0,100,100,3,0,1,1.2,1.4,1,0,0,0,1
Style: Latin,Georgia,31,&H00EBF3F4,&H00FFFFFF,&H60110F06,&H50110F06,0,-1,0,0,100,100,1,0,1,1.1,1.5,1,0,0,0,1
Style: Key,Arial,30,&H00A8D5EF,&H00FFFFFF,&H90110F06,&H50110F06,0,0,0,0,100,100,0,0,1,1,1,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def letter(style,x,y,s):
    global subs
    pos = r'{\pos(%d,%d)\fad(540,740)\blur0.55}' % (x,y)
    subs += f'Dialogue: 1,{clock(a)},{clock(b)},{style},,0,0,0,,{pos}{s}\n'
meta=';FFMETADATA1\ntitle=晨间水路 · 深渊生物观察\nalbum=杯沿落雨\n'
for j,(i,name,latin) in enumerate(ch):
    r = shots[i]
    start = int(r['frame'])
    end = int(shots[ch[j+1][0]]['frame']) if j+1<len(ch) else n
    place = r["station"]
    if i==23: place='第五层 · 海岸'
    a,b = start/30+(.52 if not j else .12), (start+int(r['count']))/30-.16
    if b-a>5: b=a+5
    meta+=f"[CHAPTER]\nTIMEBASE=1/30\nSTART={start}\nEND={end}\ntitle={place}  /  {name} · {latin}\n"
    letter("Place",100,877,place)
    letter("Name",98,943,name)
    letter("Latin",102,981,latin)
    letter("Key",76,849,r"{\p1}m 0 0 l 3 0 3 127 0 127{\p0}")
a,b = 146.3,152.2
letter("Place",100,877,"第四层   /   原创配乐")
letter("Name",98,943,"杯沿落雨")
letter("Latin",102,981,"Rain on the Rim")
letter("Key",76,849,r"{\p1}m 0 0 l 3 0 3 127 0 127{\p0}")
Path("Footage/Chapters.txt").write_text(meta, encoding="utf-8")
Path("Footage/Folio.ass").write_text(subs, encoding="utf-8-sig")
if opt.credits_only: raise SystemExit(0)
orig=probe('Footage/Encounters.mp4')['streams'][0]
assert int(orig['nb_frames'])==n and orig['avg_frame_rate']=='30/1' and orig['width']==1920 and orig['height']==1080
# Keep the three contiguous cuts together and use their true musical time.
# Work from the clean master to keep the field notes off the close-up.
first=int(shots[8]['frame'])
last=int(shots[11]['frame'])
duration=(last-first)/30
short='Thorncall/Encounter.mp4'
Path(short).parent.mkdir(exist_ok=True)
run(opt.encoder,'-hide_banner','-v','error','-nostdin','-y','-threads','2',
    '-ss',f'{first/30:.7f}','-i','Footage/Encounters.mp4','-i','RimFloat.wav',
    '-map','0:v:0','-map','1:a:0','-t',f'{duration:.7f}',
    '-vf',f'fade=t=in:d=0.17,fade=t=out:st={duration-.45:.6f}:d=0.43',
    '-af',f'atrim=start_sample={first*1600}:end_sample={last*1600},asetpts=PTS-STARTPTS,afade=t=in:d=0.09,afade=t=out:st={duration-.69:.6f}:d=0.68',
    '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-c:v','libx264','-threads','4','-crf','16','-preset','fast','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','256k','-metadata','title=穿弹兽 · 棘刺带与巨人之杯','-movflags','+faststart',short)
short_v,short_a=probe(short)['streams'][:2]
assert int(short_v['nb_frames'])==last-first and abs(float(short_a['duration'])-duration)<.035
print('Encounter',last-first,'frames',short_v['duration'],'seconds',flush=True)

run(opt.encoder,'-hide_banner','-v','error','-nostdin','-y','-i','Footage/Encounters.mp4','-i','RimFloat.wav','-f','ffmetadata','-i','Footage/Chapters.txt',
    '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
    '-vf','ass=Footage/Folio.ass,fade=t=in:d=0.55,fade=t=out:st=152.03:d=1.65',
    '-af','afade=t=in:d=0.12,afade=t=out:st=151.11:d=2.56,apad=whole_len=7377600',
    '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-c:v','libx264','-threads','4','-crf','18','-preset','faster','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','256k','-movflags','+faststart','FieldNotes.mp4')
test=probe('FieldNotes.mp4')
v,m=test['streams'][:2]
assert int(v['nb_frames'])==n and v['avg_frame_rate']=='30/1'
assert m['channels']==2 and int(m['sample_rate'])==48000 and abs(float(v['duration'])-float(m['duration']))<.035
assert len(test['chapters'])==len(ch)
print('OK', n, 'frames',v['duration'],'seconds',len(ch),'chapters',m['codec_name'],m['duration'],'seconds')
