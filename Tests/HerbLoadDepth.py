"""Compare actual split GPU counts to a reconstruction at Orbit poses.
Estimate the additional geometric benefit of a terrain depth reduction.
No timings. Static depth sampled at pixel centers only, not a visibility proof.
"""
from pathlib import Path
import ctypes as c
import os,shutil,subprocess
import numpy as np
from OrbitPlants import plants,camera_data,frustum,MODELS
from HerbLoadReport import table,dump,ROOT
import sys
sys.path.insert(0,str(ROOT/'Art'))
from TerrainStreamBake import source

OUT=ROOT/'Proof/HerbLoadSurvey'


def compiler():
    src=ROOT/'Tests/HerbLoadDepth.cpp'
    tool=shutil.which('cl.exe')
    if not tool:raise RuntimeError('MSVC x64 cl.exe is required')
    compiler=Path(tool)
    msvc=compiler.parents[3]
    sdk=Path(os.environ['ProgramFiles(x86)'])/'Windows Kits/10'
    versions=sorted(x.name for x in (sdk/'Include').iterdir() if (x/'ucrt').is_dir())
    if not versions:raise RuntimeError('Windows SDK not found')
    version=versions[-1]
    dll=OUT/'depth.dll'
    subprocess.run([tool,'/nologo','/std:c++17','/O2','/EHsc','/LD','/MT','/W4','/WX',
        '/I'+str(msvc/'include'),'/I'+str(sdk/'Include'/version/'ucrt'),
        str(src),'/Fo:depth.obj','/Fe:depth.dll','/link','/LIBPATH:'+str(msvc/'lib/x64'),
        '/LIBPATH:'+str(sdk/'Lib'/version/'ucrt/x64'),'/LIBPATH:'+str(sdk/'Lib'/version/'um/x64')],
        cwd=OUT,check=True)
    lib=c.CDLL(str(dll))
    op=lib.estimate
    op.argtypes=[c.c_void_p,c.c_int,c.c_void_p,c.c_int,c.c_void_p,c.c_int,
                 c.c_int,c.c_int,c.c_double,c.c_int,c.c_void_p]
    op.restype=c.c_int
    return op


def mirror(v):
    p=v.copy()
    gap=2*(p[:,1]-.00713*p[:,2])
    p[:,1]-=gap*.999949;p[:,2]+=gap*.00712964
    return p


def radii(data,bed,titles,moving,radius):
    # Under the authored basis every rotation has operator norm at most
    # max(1,|up|). The sum of absolute wind coefficients is 0.167. This bound
    # covers all phases and all leaves, including partially blended levels.
    result=[]
    for i,name in enumerate(titles):
        take=bed==i
        axis=max(1.,float(np.linalg.norm(data[take,4:7].astype('d'),axis=1).max()))
        strength=0. if moving[take].all() else float(np.max(np.abs(data[take,11])))
        for j in range(3):
            b=(MODELS/(name+str(j)+'.meshbin')).read_bytes()
            count=int.from_bytes(b[4:8],'little')
            p=np.frombuffer(b,np.uint8,count*40,16).reshape(count,40)[:,:12].copy().view('<f4').astype('d')
            wind=.167*strength*np.linalg.norm([.974,-.092,.511])
            limit=np.max(axis*np.linalg.norm(p,axis=1)+wind*np.maximum(p[:,1],0)*np.clip(p[:,1]*7,0,1))
            gap=radius[take].astype('d')+.036-limit*data[take,3].astype('d')
            row=dict(bed=name,lod=j,vertices=count,instances=len(gap),axis_bound=round(axis,7),
                     wind_factor=round(strength,7),minimum_margin_m=round(float(gap.min()),7),
                     violations=int((gap<=0).sum()))
            result.append(row)
    dump(OUT,'radius',result)
    assert all(not r['violations'] for r in result)
    print('Wind envelope',sum(r['instances']for r in result),'seed / LOD combinations, min margin',
          min(r['minimum_margin_m']for r in result))


def run(tag,trial=None):
    if not tag.startswith("HerbLoad") or Path(tag).name!=tag:raise ValueError(tag)
    OUT.mkdir(parents=True,exist_ok=True)
    paired={}
    if trial:
        if not trial.startswith("HerbLoad") or Path(trial).name!=trial:raise ValueError(trial)
        compare=ROOT/'Proof'/trial
        measured={q['pose']:q for q in table(compare,'differences') if q['mode']=='tiled'}
        for q in table(compare,'images'):
            if q['mode']=='tiled':
                pairs=measured[q['pose']]
                if int(pairs['tiles'])!=120*68:raise ValueError('Need 1080p tile measurements')
                paired[q['pose']]=(q,int(pairs['direct']))
    rows=table(ROOT/'Proof'/tag,'images')
    ledger=table(ROOT/'Proof'/tag,'commands')
    commands={(q['pose'],int(q['reflection']),q['bed'],int(q['lod'])):int(q['instances'])
              for q in ledger if q['mode']=='split'}
    op=compiler()
    _,positions,faces,_=source()
    world=positions.astype('d')
    above=np.all((world[:,1]-.00713*world[:,2]>=-.013)[faces],axis=1)
    batches=[(world,faces),(mirror(world),faces[above])]
    paths=camera_data()
    data,bed,titles,moving,costs,radius,low,high,detail=plants()
    radii(data,bed,titles,moving,radius)
    leaves=data[moving];roll=leaves[:,7]
    results=[];checks=[]
    for row in rows:
        pose=row['pose']
        zone=pose.rsplit('-',1)[0]
        if row['mode']!='split' or zone not in paths:continue
        u=float(row['phase']);clock=float(row['time'])
        lens=paths[zone]
        camera=lens[int(round(u*(len(lens)-1)))]
        eye,s,inside=frustum(lens,3*u)
        f=camera[3:6].astype('d');f/=np.linalg.norm(f)
        r=np.cross([0,1,0],f);r/=np.linalg.norm(r)
        basis=np.stack((r,np.cross(f,r),f),axis=1)
        p=data[:,:3].copy()
        x,y,z=leaves[:,:3].T
        phase=x*.875+z*1.328+np.sin(clock*.231+z*.626)
        p[moving,0]=x+.854*np.sin(clock*.348+phase)+.296*np.sin(clock*.742+roll)
        p[moving,1]=.257+np.mod(y-.25-clock*.226*1.25*leaves[:,11],10.68)
        p[moving,2]=z+.728*np.sin(clock*.424+phase*.87)
        delta=p-eye
        d2=np.einsum('ij,ij->i',delta,delta)/((s*detail)**2)
        for view in range(1+int(row['mirror'])):
            q=mirror(p) if view else p
            valid=inside(radius,q-eye)&(d2<high[:,2])
            if view:valid&=(p[:,1]+.32>-radius)
            k=np.flatnonzero(valid)
            short=d2[k]<high[k,0]
            mid=(d2[k]>=low[k,0])&(d2[k]<high[k,1])
            far=d2[k]>=low[k,1]
            category=bed[k]
            triangles=sum(costs[category,j]*m for j,m in enumerate((short,mid,far)))
            mismatch=0
            for j,m in enumerate((short,mid,far)):
                counts=np.bincount(category[m],minlength=len(titles))
                mismatch+=sum(abs(int(counts[i])-commands[pose,view,title,j]) for i,title in enumerate(titles))
            if mismatch>3:raise ValueError(f'{pose} camera or seeds differ, {mismatch} instance count delta')
            points,tri=batches[view]
            cast=np.ascontiguousarray((points-eye)@basis)
            probes=np.ascontiguousarray(np.column_stack(((q[k]-eye)@basis,radius[k])),dtype='d')
            mask=np.zeros(len(probes),'u1')
            width,height=(922,519) if view else (1920,1080)
            focal=height*.5/np.tan(np.deg2rad(float(row['fov']))*.5)
            for tile in (8,16,32):
                ok=op(cast.ctypes.data,len(cast),tri.ctypes.data,len(tri),probes.ctypes.data,
                      len(probes),width,height,focal,tile,mask.ctypes.data)
                if ok!=1:raise RuntimeError('Raster test failed')
                hidden=mask.astype(bool)
                omitted=int(triangles[hidden].sum())
                direct=int(triangles.sum())
                r=dict(pose=pose,mirror=view,tile_px=tile,seeds=len(k),command_delta=mismatch,
                       triangles=direct,covered=int(hidden.sum()),covered_tris=omitted,
                       covered_pct=round(omitted*100/max(1,direct),3))
                results.append(r)
                if tile==16:print(r)
            if view==0 and pose in paired:
                # The prototype leaves projected radii over 52 px untouched.
                # Shrink the offline estimate with that exact guard and add
                # its 36 mm envelope. MSAA and triangle clipping still differ.
                picture,actual=paired[pose]
                assert all(picture[q]==row[q] for q in ('phase','time','fov','mirror'))
                probes[:,3]+=.036
                near=probes[:,2]-probes[:,3]
                use=(near>=.25)&(probes[:,3]*focal<=52.*near)
                ok=op(cast.ctypes.data,len(cast),tri.ctypes.data,len(tri),probes.ctypes.data,
                      len(probes),width,height,focal,16,mask.ctypes.data)
                if ok!=1:raise RuntimeError('Bounded raster test failed')
                blocked=(mask>0)&use
                predicted=int(triangles[~blocked].sum())
                check=dict(pose=pose,split_direct=direct,guarded=int((~use).sum()),
                           estimated_direct=predicted,gpu_direct=actual,
                           delta=actual-predicted,pct_of_split=round(100*(actual-predicted)/direct,4))
                checks.append(check)
                print(check)
    if not results:raise ValueError("Need split pictures with OrbitSurvey pose data")
    dump(OUT,tag+'-potential',results)
    if trial:
        if not checks:raise ValueError('No shared tiled and split shots.')
        dump(OUT,trial+'-bounded',checks)


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else 'HerbLoad01',sys.argv[2] if len(sys.argv)>2 else None)

