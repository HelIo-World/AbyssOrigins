"""Compare direct line-of-sight depth through Vale on the same 16 OrbitSurvey
paths. Both sides use static triangles only, with no Brook or placed foliage.
The 9 m radius uses settled geometry with the moving selection hysteresis.
"""
import csv
import hashlib
import json
import struct
import numpy as np
from TerrainStreamCheck import decode,source,ROOT,OUT,PROOF
from TerrainStreamEnvelope import boxes,PATH
from TrailBake import tree


def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def write(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)


def prepare(bounds):
    path=table(PATH)
    probes=table(PATH.with_name('pixels.csv'))
    grid={}
    lenses=[]
    direction=[]
    kinds=[]
    requests={}
    # 33 by 19 central rays at five phases per path, matching OrbitCoverage.
    u,v=np.meshgrid(((np.arange(33)+.5)*2/33-1)*16/9,(np.arange(19)+.5)*2/19-1)
    for row in path:
        zone=row['zone'];k=int(row['frame'])
        p=np.array([float(row[a])for a in ('x','y','z','dx','dy','dz','fov')])
        eye=p[:3];aim=p[3:6]
        if not k:keep=np.zeros(len(bounds),bool)
        d=np.linalg.norm(np.maximum(np.maximum(bounds[:,:3]-.061-eye,eye-bounds[:,3:]-.061),0),axis=1)
        keep=d<=9+1.2*keep
        if k%45:continue
        side=np.cross([0.,1.,0.],aim);side/=np.linalg.norm(side)
        up=np.cross(aim,side)
        tangent=np.tan(np.deg2rad(p[6])*.5)
        def at(a,b):
            return aim+tangent*(a*side+b*up)
        first=len(direction)
        direction.extend(at(u.reshape(-1,1),v.reshape(-1,1)))
        grid.setdefault(zone,[]).extend(range(first,len(direction)))
        for i,q in enumerate(probes):
            if q['zone']!=zone or k!=int(q['frame']):continue
            requests[i]=len(direction)
            direction.append(at((float(q['pixel_x'])-319.5)/180,(179.5-float(q['pixel_y']))/180))
        count=len(direction)-first
        lenses.extend([eye]*count);kinds.extend([keep]*count)
    direction=np.array(direction);limit=np.linalg.norm(direction,axis=1)
    return np.array(lenses),direction/limit[:,None],150*limit,np.array(kinds),grid,probes,requests


def hit(e,d,inverse,limit,vertices,faces,nodes,root,mask):
    best=limit.copy()
    rid=np.flatnonzero(mask)
    nid=np.full(len(rid),root,np.int32)
    while len(nid):
        n=nodes[nid]
        lo=(n['lo']-e[rid])*inverse[rid]
        hi=(n['hi']-e[rid])*inverse[rid]
        enters=np.maximum(np.minimum(lo,hi).max(axis=1),.04)
        leaves=np.minimum(np.maximum(lo,hi).min(axis=1),best[rid])
        ok=enters<=leaves+1e-9
        end=ok&(n['count']>0)
        if end.any():
            p=n[end]
            count=p['count']
            owner=np.repeat(rid[end],count)
            index=np.repeat(p['start']-count.cumsum()+count,count)+np.arange(len(owner))
            a,b,c=vertices[faces[index]].transpose(1,0,2)
            f=d[owner]
            x=e[owner]-a;y=b-a;z=c-a
            m=np.cross(f,z);o=np.cross(x,y)
            dot=lambda a,b:np.einsum('ij,ij->i',a,b)
            den=dot(y,m)
            with np.errstate(divide='ignore',invalid='ignore'):
                u,v,t=dot(x,m)/den,dot(o,f)/den,dot(z,o)/den
            good=(u>=-1e-9)&(v>=-1e-9)&(u+v<=1.000000001)&(t>=.04)
            np.minimum.at(best,owner[good],t[good])
        branch=ok&(n['count']==0)
        left=nid[branch]+1
        right=np.where(nodes['count'][left]==0,nodes['start'][left],left+1)
        nid=np.r_[left,right];rid=np.tile(rid[branch],2)
    return best


def depth_jumps(grid,full,mixed,limit):
    # Large depth differences may be a silhouette flipping from foreground
    # to background. Probe the unmodified source on the 640x360 Orbit sheets
    # to localise, rather than averaging across a discontinuity.
    from OrbitTrace import Surface,line
    cameras={(q['zone'],int(q['frame'])):q for q in table(PATH)}
    land=Surface('Vale')
    records=[]
    for zone,k in grid.items():
        ix=np.asarray(k)
        both=(full[ix]<limit[ix])&(mixed[ix]<limit[ix])
        for slot in np.flatnonzero((np.abs(full[ix]-mixed[ix])>1)&both):
            j=ix[slot]
            frame=(slot//(33*19))*45
            lens=cameras[zone,frame]
            x=(slot%33+.5)*640/33-.5
            y=(18-slot//33%19+.5)*360/19-.5
            center=land.hit(*line(lens,x,y))
            assert center and abs(center[1]-full[j])<.005
            row=dict(zone=zone,frame=frame,x=round(x,3),y=round(y,3),source=center[0],
                     original_m=round(full[j],4),hlod_m=round(mixed[j],4),
                     neighbour_px='',dx='',dy='',neighbour_m='',neighbour_surface='')
            for radius in (.25,.5,1.,2.,4.):
                for dx,dy in ((radius,0),(-radius,0),(0,radius),(0,-radius)):
                    adjacent=land.hit(*line(lens,x+dx,y+dy))
                    if adjacent and abs(adjacent[1]-mixed[j])<.25:
                        row.update(neighbour_px=radius,dx=dx,dy=dy,neighbour_m=round(adjacent[1],4),neighbour_surface=adjacent[0])
                        break
                if row['neighbour_px']:break
            records.append(row)
    if records:write(PROOF/'depth-jumps.csv',records)
    return len(records),sum(1 for r in records if r['neighbour_px'] and r['neighbour_px']<=1)


def main():
    raw,pos,original,digest=source()
    vertices=pos.astype('d')
    ids={v.tobytes():i for i,v in enumerate(raw)}
    index=(OUT/'regions.idx').read_bytes()
    mark,sha,n,size=struct.unpack_from('<4s32sii',index)
    assert mark==b'VSR1' and digest==sha
    bounds=boxes(index,n)[0]
    eyes,dirs,limit,detail,grid,probes,requests=prepare(bounds)
    assert len(requests)==len(probes)
    inv=1/np.where(np.abs(dirs)<1e-15,1e-15,dirs)
    full=limit.copy();mixed=limit.copy()
    dtype=np.dtype([('lo','<f4',(3,)),('hi','<f4',(3,)),('start','<i4'),('count','<i4')])
    for i in range(n):
        first=44+108*i
        count=struct.unpack_from('<i',index,first+24)[0]
        far=decode(ids,raw,OUT/('%03d.far'%i),struct.unpack_from('<ii32s',index,first+28),1)
        near=decode(ids,raw,OUT/('%03d.near'%i),struct.unpack_from('<ii32s',index,first+68),count)
        data,root,faces=tree(pos,np.concatenate((near,far)),len(near))
        nodes=np.frombuffer(data,dtype)
        current=np.maximum(full,mixed)
        original_hit=hit(eyes,dirs,inv,current,vertices,faces,nodes,0,np.ones(len(full),bool))
        proxy_hit=hit(eyes,dirs,inv,mixed,vertices,faces,nodes,root,~detail[:,i])
        full=np.minimum(full,original_hit)
        mixed=np.minimum(mixed,np.where(detail[:,i],original_hit,proxy_hit))
    changed=(full==limit)!=(mixed==limit)
    delta=np.abs(full-mixed)
    assert np.all(delta[np.minimum(full,mixed)<=9]<=1e-7)
    rows=[]
    for zone,k in grid.items():
        ix=np.array(k)
        old=full[ix]==limit[ix];new=mixed[ix]==limit[ix]
        down=dirs[ix,1]<=0
        stable=~old&~new
        near=(full[ix]<=9)&stable
        rows.append(dict(zone=zone,rays=len(k),near_9m=int(near.sum()),near_changed=int((delta[ix][near]>1e-7).sum()),
            original_open=int(old.sum()),hlod_open=int(new.sum()),added_open=int((new&~old).sum()),
            closed=int((old&~new).sum()),added_look_down_open=int((new&~old&down).sum()),
            original_look_down_open=int((old&down).sum()),hlod_look_down_open=int((new&down).sum()),
            p95_depth_delta_m=round(float(np.quantile(delta[ix][stable],.95)),5),
            over_1m=int(((delta[ix]>1)&stable).sum())))
    write(PROOF/'sight.csv',rows)
    markers=[]
    for i,r in enumerate(probes):
        j=requests[i]
        assert (r['solid']=='open')==(full[j]==limit[j])
        if r['range_m']:assert abs(full[j]-float(r['range_m']))<.003
        markers.append(dict(zone=r['zone'],frame=r['frame'],x=r['pixel_x'],y=r['pixel_y'],source=r['solid'],
            near_depth=round(full[j],5) if full[j]<limit[j] else '',
            hlod_depth=round(mixed[j],5) if mixed[j]<limit[j] else '',changed_open=int(changed[j])))
    write(PROOF/'probe-sight.csv',markers)
    result=dict(source=digest.hex(),index=hashlib.sha256(index).hexdigest(),
        trajectory=hashlib.sha256(PATH.read_bytes()).hexdigest(),notes='Vale only. No Brook, foliage, characters or timing.',
        probes=len(probes),probe_changed_open=sum(r['changed_open'] for r in markers))
    for key in rows[0]:
        if key not in ('zone','p95_depth_delta_m'):result[key]=sum(r[key]for r in rows)
    count,matched=depth_jumps(grid,full,mixed,limit)
    assert count==result['over_1m']
    result['alternate_depth_within_1px']=matched
    result['regular_added_look_down_open']=sum(r['added_look_down_open'] for r in rows[:12])
    (PROOF/'sight.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(result)


if __name__=='__main__':main()
