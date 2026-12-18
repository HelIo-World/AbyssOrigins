"""Location titles and seekable chapters for LayerReview.Journey's silent tour.
Run from the project root with the path to ffmpeg. No image assets required.
"""
import argparse
import csv
import subprocess
from pathlib import Path

def stamp(f):
    sec, centis = divmod(round(f*100/30),100)
    mins, secs = divmod(sec,60)
    return f'0:{mins:02}:{secs:02}.{centis:02}'

def press(path):
    data=path/'Journey'
    with (data/'route.tsv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.DictReader(fp, delimiter='\t'))
    ass=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1600
PlayResY: 900
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Ink,Microsoft YaHei,35,&H00E8F7FF,&H00E8F7FF,&H80242014,&H80242014,-1,0,0,0,100,100,2,0,1,0,0,7,0,0,0,1
Style: Map,Microsoft YaHei,22,&H0091D4F1,&H0091D4F1,&H80242014,&H80242014,0,0,0,0,100,100,1,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    meta=';FFMETADATA1\ntitle=巨人之杯　·　第四层实景行记\n'
    k=0
    end=0
    for row in rows:
        i,d=int(row['site']),int(row['depth'])
        assert end==int(row['frame'])
        a=end
        end+=int(row['count'])
        label=row['label']
        if i==8:
            label=('娜娜奇的隐居处','隐居处 · 前门','隐居处 · 药架','隐居处 · 后桥')[k]
            k+=1
        detail=f'{i+1:02}   /   27    ·    {d:,} m'
        meta+=f'[CHAPTER]\nTIMEBASE=1/30\nSTART={a}\nEND={end}\ntitle={label}  {d} m\n'
        def event(layer,style,x,y,value):
            return f'Dialogue: {layer},{stamp(a)},{stamp(end)},{style},,0,0,0,,{{\\an7\\pos({x},{y})\\fad(145,127)}}{value}\n'
        def ink(path,colour,alpha='00'):
            return event(0,'Ink',44,40,rf'{{\p1\c&H{colour}&\1a&H{alpha}&}}'+path)
        w=max(242,60+sum(36 if ord(c)>127 else 12 for c in label))
        ass+=ink(f'm 0 0 l {w-12} 0 {w} 12 {w} 95 0 95','292317','38')
        ass+=ink('m 0 0 l 3 0 3 95 0 95','9AD4EA')
        ass+=ink('m 29 17 l 34 24 29 31 24 24','9AD4EA')
        ass+=event(1,'Map',88,50,detail)
        ass+=event(1,'Ink',65,77,label)
    (data/'guide.ass').write_text(ass,encoding='utf8')
    (data/'chapters.ini').write_text(meta,encoding='utf8')
    print(len(rows), 'shots /',end,'frames',flush=True)
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('ffmpeg')
    parser.add_argument('--test',action='store_true')
    args=parser.parse_args()
    path=Path('Proof/Traverse')
    d=press(path)
    args1=[args.ffmpeg,'-nostdin','-loglevel','error','-y','-i',d/'Descent.mp4','-f','ffmetadata','-i',d/'chapters.ini','-map','0:v:0','-map_chapters','1','-map_metadata','1','-vf',f'ass={d.as_posix()}/guide.ass','-an']
    if args.test:args1+=['-ss','00:00:24.700','-frames:v','1','-update','1',d/'sample.png']
    else:args1+=['-c:v','libx264','-threads','4','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',path/'FourthLayer.next.mp4']
    subprocess.run(args1,check=True)
    if not args.test:(path/'FourthLayer.next.mp4').replace(path/'FourthLayer.mp4')
