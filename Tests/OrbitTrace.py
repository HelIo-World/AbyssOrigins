"""Localise a pixel on the OrbitAtlas sheets in static Vale and Brook.
Coordinates use the upper left of each 640 by 360 panel. Instancing, moving
spray and the lighting model are outside this test. A miss may show sky.
"""
import csv
import json
import math
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Art'))
import ArmCheck as arm
FOLDER=ROOT/'Proof'/'OrbitSurvey'


class Surface:
    def __init__(self,name):
        vertices,_,faces,_=arm.read_mesh(name)
        groups=json.loads((ROOT/'Art'/(name+'-sets.json')).read_text(encoding='utf8'))
        if name=='Brook':groups=groups[:1]
        end,_,self.names=zip(*groups)
        self.end=np.array(end)
        t=vertices[faces[:end[-1]]].astype('d')
        self.lo=t.min(axis=1)
        self.hi=t.max(axis=1)
        self.a,self.b,self.c=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]

    def hit(self,eye,d,limit):
        # Reject boxes first, then intersect both sides of mesh triangles.
        near=np.full(len(self.a),.04)
        far=np.full(len(self.a),limit)
        for k in range(3):
            s=d[k] if abs(d[k])>1e-12 else 1e-12
            a=(self.lo[:,k]-eye[k])/s
            b=(self.hi[:,k]-eye[k])/s
            near=np.maximum(near,np.minimum(a,b))
            far=np.minimum(far,np.maximum(a,b))
        i=np.flatnonzero(near<=far)
        if not len(i):return None
        e=eye-self.a[i]
        p=np.cross(d,self.c[i])
        q=np.cross(e,self.b[i])
        dot=lambda a,b:np.einsum('ij,ij->i',a,b)
        det=dot(self.b[i],p)
        with np.errstate(divide='ignore',invalid='ignore'):
            u=dot(e,p)/det
            v=(q@d)/det
            t=dot(self.c[i],q)/det
        keep=np.flatnonzero((u>=-2e-6)&(v>=-2e-6)&(u+v<=1.000002)&(t>=.04)&(t<=limit))
        if not len(keep):return None
        best=keep[t[keep].argmin()]
        surface=self.names[np.searchsorted(self.end,i[best],side='right')]
        return surface,t[best],eye+d*t[best]


def line(lens,x,y):
    row=np.array([float(lens[k]) for k in ('x','y','z','dx','dy','dz','fov')])
    f=row[3:6]
    side=np.cross([0,1,0],f)
    side/=np.linalg.norm(side)
    up=np.cross(f,side)
    d=f+math.tan(math.radians(row[6]/2))/180*((x-319.5)*side+(179.5-y)*up)
    length=np.linalg.norm(d)
    return row[:3],d/length,150*length


def audit(queries):
    with (FOLDER/'trajectory.csv').open() as src:
        camera={(v['zone'],int(v['frame'])):v for v in csv.DictReader(src)}
    land,stream=Surface('Vale'),Surface('Brook')
    fields=['zone','frame','pixel_x','pixel_y','yaw','elevation','solid','range_m','world_x','world_y','world_z','water_m','water_z']
    yield fields
    for name,frame,pixels in queries:
        for x,y in pixels:
            eye,d,limit=line(camera[name,frame],x,y)
            solid=land.hit(eye,d,limit)
            water=stream.hit(eye,d,limit)
            values=[name,frame,x,y,round(math.degrees(math.atan2(d[0],d[2]))%360,3),round(math.degrees(math.asin(d[1])),3)]
            values+=([solid[0],round(solid[1],3)]+[round(float(v),3) for v in solid[2]]) if solid else ['open','','','','']
            values+=[round(water[1],3),round(float(water[2][2]),3)] if water else ['','']
            yield values


if __name__=='__main__':
    # The threshold samples on either side of the cyan contour locate the
    # near and far silhouettes, not just the open part of the sightline.
    requests=[
        ('west',0,[(x,131) for x in (205,215,225,235,245,255,265)]),
        ('crest',0,[(x,146) for x in (335,345,355,365,375,385,395,405)]),
        ('crest',0,[(x,y) for y in (174,190) for x in (344,354,364,374,384,394)]),
        ('outer',90,[(x,180) for x in (292,304,316,328,340,352,364)]),
        ('air',90,[(320,180)]),
        ('bend',0,[(x,y) for x in (330,420,480) for y in (257,262,309,312,314,317)]),
    ]
    if len(sys.argv)>1:
        zone,frame,x,y=sys.argv[1:]
        requests=[(zone,int(frame),[(int(x),int(y))])]
    csv.writer(sys.stdout,lineterminator='\n').writerows(audit(requests))
