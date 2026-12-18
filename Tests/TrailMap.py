"""Draw a metre grid from the measured field and continuous Mono test runs."""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Art'))
from TrailBake import PROOF,source,grid,clearance,CELL,X0,Z0,START

def main():
    survey=json.loads((PROOF/'survey.json').read_text('utf8'))
    v,f,groups=source('Vale')
    w,b,channels=source('Brook')
    raw,good=clearance(v,f,groups,grid(w,b[:channels[0][0]]),for_map=True)
    assert abs(good.sum()*CELL*CELL-survey['area'])<1e-5
    tracks={}
    with (PROOF/'routes.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            tracks.setdefault(row['path'],[]).append([float(row[k]) for k in ('x','y','z','gap')])
    font_dir=Path(os.environ['WINDIR'])/'Fonts'
    scale=2
    W,H=1520,1090
    sheet=Image.new('RGB',(W*scale,H*scale),'#f5f6ef')
    g=ImageDraw.Draw(sheet,'RGBA')
    ink='#1e3936'
    muted='#546c65'
    def pt(x,y):
        return round(x*scale),round(y*scale)
    def text(x,y,label,size=20,color=ink,bold=False,anchor='lm',halo=0):
        face=ImageFont.truetype(str(font_dir/('msyhbd.ttc' if bold else 'msyh.ttc')),size*scale)
        g.text(pt(x,y),label,fill=color,font=face,anchor=anchor,
               stroke_width=round(halo*scale),stroke_fill='#213433')
    def line(points,color,width=1):
        g.line([pt(x,y) for x,y in points],fill=color,width=round(width*scale),joint='curve')
    def dot(x,y,r,fill,edge='white',width=2):
        g.ellipse((pt(x-r,y-r),pt(x+r,y+r)),fill,edge,round(width*scale))
    def world(x,z):
        return 86+(x+15)*50,176+(7-z)*50
    def worldLabel(x,z,name,size=20):
        text(*world(x,z),name,size,'white',True,'mm',2)
    def square(x,y,fill):
        g.rounded_rectangle((pt(x,y-10),pt(x+26,y+10)),radius=4*scale,fill=fill,
                            outline='#54665c',width=scale)

    patch=raw[:round((-Z0+7)/CELL)+1,round((-15-X0)/CELL):][::-1]
    sheet.paste(Image.fromarray(patch).resize(pt(950,800),Image.Resampling.NEAREST),pt(86,176))
    for x in range(-15,5):
        u,_=world(x,0)
        line([(u,176),(u,976)],(240,250,231,55 if x%2==0 else 25))
        if x%2==0:text(u,1002,str(x),17,muted,False,'mm')
    for z in range(-9,8):
        _,v0=world(-15,z)
        line([(86,v0),(1036,v0)],(240,250,231,55 if z%2==0 else 25))
        if z%2==0:text(62,v0,str(z),17,muted,False,'mm')

    text(84,62,'溪岸通行图',42,ink,True)
    text(86,123,'晨间水路    /    花园入口      ·      世界坐标以米计，每格 1 米。向上为 +Z，向右为 +X。',21,muted)
    line([(1078,50),(1078,1014)],'#bdc9bd',1)
    text(1120,60,'连通区域',20,muted,True)
    text(1118,116,f"{survey['area']:.2f} m²",44,ink,True)
    text(1120,178,'起点  X −1.25    Z −0.05',20)
    text(1120,212,'高度  %.2f 至 %.2f 米'%tuple(survey['y']),20)
    line([(1120,251),(1464,251)],'#bdc9bd')
    text(1120,289,'八向输入实测',24,ink,True)
    text(1120,328,'三条路线都从同一地点出发。',19,muted)

    routes=[('upstream','上游弯道','#036250'),('water','水边空地','#1d57b4'),('roots','绕过树根','#c6561f')]
    for i,(key,name,color) in enumerate(routes):
        coords=np.array(tracks[key])
        xyz=coords[:,:3]
        path=[world(*START)]+[world(p[0],p[2]) for p in xyz]
        full=np.vstack(([START[0],.492,START[1]],xyz))
        length=np.linalg.norm(np.diff(full,axis=0),axis=1).sum()
        line(path,'#f9f8ee',8)
        line(path,color,4.5)
        tip=path[-1]
        dot(*tip,16,color,'#f9f8ee',2.5)
        text(*tip,str(i+1),17,'white',True,'mm')
        yy=385+i*58
        dot(1136,yy,15,color,color)
        text(1136,yy,str(i+1),16,'white',True,'mm')
        text(1165,yy,name,21,ink,True)
        text(1455,yy,f'{length:.2f} 米',20,ink,False,'rm')
    dot(*world(*START),10,'#202e2a','white',3)
    worldLabel(-.79,.25,'起点',18)
    worldLabel(-10.2,3.7,'树干与根系',21)
    worldLabel(2.55,2.2,'溪水',19)
    worldLabel(-11.1,-4.2,'林下空地',18)
    roots=np.array(tracks['roots'])
    q=roots[roots[:,3].argmin()]
    ux,vy=world(q[0],q[2])
    dot(ux,vy,8,None,'#fff1b7',3)
    line([(ux,vy-8),(ux,vy-59),(ux-31,vy-59)],'#fff1b7',1.5)
    text(ux-37,vy-59,'窄段',17,'#fff1b7',True,'rm',2)
    line([(1120,550),(1464,550)],'#bdc9bd')
    text(1120,592,'通行条件',24,ink,True)
    for i,(color,name) in enumerate([('#bce2a4','可走区域，越浅余量越大'),
                 ('#292925','树、根、石块等固定物'),
                 ('#6d5c47','陡坡及落脚缓冲区'),('#4796ae','水面'),('#4c7282','岸边缓冲区')]):
        yy=647+i*47
        square(1120,yy,color)
        text(1164,yy,name,19)
    text(1120,897,'灰色部分为障碍物周围留出的',19,muted)
    text(1120,930,'身体空间或与起点不连通的地面。',19,muted)
    line([(86,1033),(1464,1033)],'#bdc9bd')
    text(86,1060,'地形以 2 厘米间隔采样。曲线记录 60 Hz 下的控制器路径，包含步行、跑步和转向。',18,muted)
    sheet.resize((W,H),Image.Resampling.LANCZOS).save(PROOF/'routes.png')

if __name__=='__main__':
    main()
