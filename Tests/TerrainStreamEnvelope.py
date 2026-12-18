"""Measure potential data demand along real OrbitSurvey camera coordinates.
This is a geometry-only capacity check. It contains no timing estimates.
"""
import csv
import hashlib
import json
from pathlib import Path
import struct
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'Proof/TerrainStreamBake'
DATA=ROOT/'TempBuild/TerrainStream'
PATH=ROOT/'Proof/OrbitSurvey/trajectory.csv'


def boxes(index,n):
    bounds,near,far,full,approx=[],[],[],[],[]
    for i in range(n):
        offset=44+i*108
        *b,count=struct.unpack_from('<6fi',index,offset)
        bs,nt,hs=struct.unpack_from('<ii32s',index,offset+28)
        bx,nx,hx=struct.unpack_from('<ii32s',index,offset+68)
        bounds.append(b)
        near.append(bx-4-32*count)
        far.append(bs-36)
        full.append(nx)
        approx.append(nt)
    return np.array(bounds),np.array(near),np.array(far),np.array(full),np.array(approx)


def metrics(data,dist,range_m,near,far,full,approx):
    # Match TerrainStream.Select including the .122 m expansion in the reader.
    shown,keep,parents=[],[],[]
    proxy=np.ones(len(full),bool)
    previous=np.zeros(len(full),bool)
    resident=np.zeros(len(full),bool)
    for d in dist:
        previous=d<=range_m+1.2*previous
        resident=d<=range_m+np.where(resident,3.,1.7)
        assert not np.any(previous & ~resident)
        proxy=d>=range_m-np.where(proxy,2.,1.)
        assert np.all(previous | proxy)
        parents.append(proxy)
        shown.append(previous)
        keep.append(resident)
    selected=np.asarray(shown)
    cache=np.asarray(keep)
    parent=np.asarray(parents)
    reloaded=parent[1:]&~parent[:-1]
    released=~parent[1:]&parent[:-1]
    changes=selected[1:]!=selected[:-1]
    loaded=cache[1:]&~cache[:-1]
    dropped=~cache[1:]&cache[:-1]
    tri=np.where(selected,full,approx).sum(axis=1)
    resident=far.sum()+cache@near
    trim=parent@far+cache@near
    # Distance to any off-proxy AABB is a lower bound on the distance to
    # its triangles, regardless of how far the visible topology actually lies.
    far_dist=np.where(selected,np.inf,dist).min(axis=1)
    assert (far_dist>=range_m-1e-5).all()
    return dict(zone=data[0]['zone'],radius=range_m,frames=len(data),
        active_peak=int(selected.sum(axis=1).max()),resident_peak=int(cache.sum(axis=1).max()),
        switch_count=int(changes.sum()),loads_after_start=int(loaded.sum()),
        evictions=int(dropped.sum()),start_near_B=int(cache[0]@near),
        later_load_B=int((loaded@near).sum()),live_min_B=int(resident.min()),
        live_max_B=int(resident.max()),live_mean_B=int(resident.mean()),
        trim_max_B=int(trim.max()),trim_mean_B=int(trim.mean()),trim_start_saved_B=int((~parent[0])@far),
        trim_reloads=int(reloaded.sum()),trim_releases=int(released.sum()),trim_extra_read_B=int((reloaded@far).sum()),
        active_mean_faces=int(tri.mean()),active_max_faces=int(tri.max()),
        closest_proxy_box_m=float(far_dist.min()))


def main():
    index=(DATA/'regions.idx').read_bytes()
    tag,digest,n,original=struct.unpack_from('<4s32sii',index)
    assert tag==b'VSR1'
    assert hashlib.sha256((ROOT/'Assets/Moss/Models/Vale.meshbin').read_bytes()).digest()==digest
    bounds,near,far,full,proxy=boxes(index,n)
    paths={}
    with PATH.open(encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            paths.setdefault(row['zone'],[]).append(row)
    out=[]
    for data in paths.values():
        eye=np.array([[float(row[c]) for c in 'xyz'] for row in data])
        diff=np.maximum(np.maximum(bounds[:,:3]-.061-eye[:,None],eye[:,None]-bounds[:,3:]-.061),0.)
        dist=np.linalg.norm(diff,axis=2)
        for r in (6.,8.,9.,10.,12.,15.):
            out.append(metrics(data,dist,r,near,far,full,proxy))
    with (PROOF/'capacity.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,out[0].keys())
        w.writeheader();w.writerows(out)
    rows=[]
    for r in sorted(set(q['radius'] for q in out)):
        parts=[q for q in out if q['radius']==r]
        row=dict(radius_m=r,samples=sum(q['frames'] for q in parts),
             paths=len(parts),closest_proxy_box_m=min(q['closest_proxy_box_m'] for q in parts),
             switches=sum(q['switch_count'] for q in parts),
             reported_original_B=original-16,
             min_live_B=min(q['live_min_B'] for q in parts),
             peak_live_B=max(q['live_max_B'] for q in parts),
             mean_live_B=int(np.mean([q['live_mean_B'] for q in parts])),
             trim_peak_live_B=max(q['trim_max_B'] for q in parts),
             trim_mean_live_B=int(np.mean([q['trim_mean_B'] for q in parts])),
             trim_extra_proxy_reads=sum(q['trim_reloads'] for q in parts),
             trim_extra_read_B=sum(q['trim_extra_read_B'] for q in parts),
             mean_triangles=int(np.mean([q['active_mean_faces'] for q in parts])))
        rows.append(row)
        print(row)
    (PROOF/'capacity.json').write_text(json.dumps(dict(
        meaning='Steady required geometry only. Excludes staging and original held in editor. No frame-time estimates.',
        input_sha256=hashlib.sha256(PATH.read_bytes()).hexdigest(),
        index_sha256=hashlib.sha256(index).hexdigest(),radii=rows),indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
