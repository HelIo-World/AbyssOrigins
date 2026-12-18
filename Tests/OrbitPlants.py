"""Estimate submitted foliage triangles along an existing OrbitAtlas run.

Use the two actual visibility tests, LOD transitions and the captured mirror
switch. This is a CPU reconstruction, not a GPU counter or a timing forecast.
Requires NumPy and the matching OrbitSurvey trajectory.
"""
import csv
import math
from pathlib import Path
import re
import struct
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'Proof'/'OrbitSurvey'
MODELS=ROOT/'Assets'/'Moss'/'Models'


def plants():
    scene=(MODELS.parent/'Scenes'/'Dawn.unity').read_text(encoding='utf8')
    def parameter(name,fallback):
        r=re.search('^  '+name+': ([-.0-9]+)',scene,re.M)
        return float(r.group(1)) if r else fallback
    code=(MODELS.parent/'Planting.cs').read_text(encoding='utf8')
    spread=parameter('transition',float(re.search(r'float transition=([.0-9]+)f',code).group(1)))
    detail=parameter('detail',1.)
    for key in ('visible','grasses','blossoms','drifting','lichen','canopy'):
        if parameter(key,1)!=1:raise ValueError('Enable vegetation group '+key)
    seeds=[]
    ranges=[]
    moving=[]
    costs=[]
    titles=[]
    ids=[]
    for block in scene.split('  - title: '):
        if not re.match(r'^\w+\n    swath:',block):continue
        name=block.splitlines()[0]
        p=np.fromfile(MODELS/(name+'.bytes'),dtype='<f4').reshape(-1,12)
        stop=[float(v) for v in re.findall(r'[xyzw]: ([.0-9]+)',block.split('range: {')[1].split('}')[0])]
        triangles=[]
        for i in range(3):
            path=MODELS/(name+str(i)+'.meshbin')
            with path.open('rb') as src:tag,n,tris,stride=struct.unpack('<4sIII',src.read(16))
            if tag!=b'MSH1' or stride!=40:raise ValueError(path)
            triangles.append(tris)
        seeds.append(p)
        ranges.append(stop)
        moving.append('wandering: 1' in block)
        costs.append(triangles)
        ids.append(np.full(len(p),len(titles),'i'))
        titles.append(name)
    if len(titles)!=12:raise ValueError('Unexpected bed count')
    a,bed=np.vstack(seeds),np.concatenate(ids)
    stop=np.array(ranges,'f')[bed]
    radius=a[:,3]*stop[:,3]+.056
    jitter=.895+.21*np.mod(a[:,7]*.15915494,1)
    stops=stop[:,:3]/jitter[:,None]
    return (a,bed,titles,np.array(moving)[bed],np.array(costs,'i'),radius,
            (stops*(1-spread*.5))**2,(stops*(1+spread*.5))**2,detail)


def camera_data():
    by={}
    with (DEST/'trajectory.csv').open() as src:
        for row in csv.DictReader(src):
            by.setdefault(row['zone'],[]).append([float(row[k]) for k in ('x','y','z','dx','dy','dz','fov')])
    return {k:np.array(v,'f') for k,v in by.items()}


def frustum(path,t):
    # The 60 Hz exported frames are denser than the default timed sequence.
    u=np.clip(t/3,0,1)*(len(path)-1)
    i=int(u)
    c=path[i]+(path[min(i+1,len(path)-1)]-path[i])*(u-i)
    f=c[3:6]/np.linalg.norm(c[3:6])
    right=np.cross([0.,1.,0.],f)
    right/=np.linalg.norm(right)
    up=np.cross(f,right)
    v=math.tan(math.radians(float(c[6]))*.5)
    h=v*16/9
    basis=np.array([right,up,f],'f').T
    def inside(r,p):
        x,y,z=(p@basis).T
        return ((z>=.04-r)&(z<=150+r)&(np.abs(x)<=z*h+r*math.hypot(1,h))
                &(np.abs(y)<=z*v+r*math.hypot(1,v)))
    return c[:3],max(.5,min(2.6,.38386/v)),inside


def run(tag):
    if Path(tag).name!=tag or not tag.startswith('Orbit'):raise ValueError(tag)
    src=ROOT/'Proof'/tag
    with (src/'samples.csv').open() as data:samples=list(csv.DictReader(data))
    paths=camera_data()
    if not samples:raise ValueError('No timing samples')
    a,bed,titles,moving,costs,radius,low,high,detail=plants()
    p=a[:,:3].copy()
    leaves=a[moving]
    roll=leaves[:,7]
    raw=DEST/(tag+'-plants.csv')
    fields=['region','frame','ms','mirror','instances','submissions','triangles',
            'direct_triangles','mirror_triangles','unneeded_triangles','handoffs']+titles
    with raw.open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(fields)
        for row in samples:
            name=row['region']
            t=float(row['scene_second'])
            eye,scale,inside=frustum(paths[name],t)
            clock=t+7.55
            x,y,z=leaves[:,:3].T
            phase=x*.875+z*1.328+np.sin(clock*.231+z*.626)
            p[moving,0]=x+.854*np.sin(clock*.348+phase)+.296*np.sin(clock*.742+roll)
            p[moving,1]=.257+np.mod(y-.25-clock*.226*1.25*leaves[:,11],10.68)
            p[moving,2]=z+.728*np.sin(clock*.424+phase*.87)
            delta=p-eye
            d2=np.einsum('ij,ij->i',delta,delta)/((scale*detail)**2)
            direct=inside(radius,delta)
            reflected=np.zeros(len(a),bool)
            mirror=int(row['mirror'])
            if mirror:
                gap=2*(p[:,1]-.00713*p[:,2])
                delta[:,1]-=gap*.999949
                delta[:,2]+=gap*.00712964
                reflected=inside(radius,delta)&(p[:,1]+.32>-radius)
            k=np.flatnonzero((direct|reflected)&(d2<high[:,2]))
            short=d2[k]<high[k,0]
            mid=(d2[k]>=low[k,0])&(d2[k]<high[k,1])
            far=d2[k]>=low[k,1]
            count=int(short.sum()+mid.sum()+far.sum())
            group=bed[k]
            triangles=costs[group,0]*short+costs[group,1]*mid+costs[group,2]*far
            main=int(triangles[direct[k]].sum())
            water=int(triangles[reflected[k]].sum())
            issued=int(triangles.sum())*(1+mirror)
            each=np.bincount(group,triangles,minlength=len(titles)).astype('i')*(1+mirror)
            writer.writerow([name,row['frame'],row['ms'],mirror,len(k),count*(1+mirror),issued,
                             main,water,issued-main-water,count-len(k)]+list(each))
    with raw.open() as stream:rows=list(csv.DictReader(stream))
    with (DEST/(tag+'-plants-summary.csv')).open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['region','frames','mirror_frames','median_ms','median_triangles','peak_triangles','median_unneeded',
                         'extra_share','median_handoffs','largest_bed','mean_bed_share','corr_ms_triangles'])
        def report(title,selected):
            col=lambda k:np.array([float(r[k]) for r in selected])
            ms=col('ms')
            tris=col('triangles')
            means=[col(k).mean() for k in titles]
            share=max(means)/max(1,tris.mean())
            corr=float(np.corrcoef(ms,tris)[0,1]) if tris.std() and ms.std() else 0
            extra=float(col('unneeded_triangles').sum()/max(1,tris.sum()))
            data=[title,len(ms),int(col('mirror').sum()),round(float(np.median(ms)),3),round(float(np.median(tris))),int(tris.max()),
                  round(float(np.median(col('unneeded_triangles')))),round(extra,5),round(float(np.median(col('handoffs')))),
                  titles[np.argmax(means)] if tris.sum() else '-',round(float(share),3),round(corr,3)]
            writer.writerow(data)
            print(*data)
        for title in paths:
            group=[r for r in rows if r['region']==title]
            if group:report(title,group)
        report('all',rows)
        reflected=[r for r in rows if r['mirror']=='1']
        if reflected:report('all_mirrored',reflected)


if __name__=='__main__':
    run(sys.argv[1])
