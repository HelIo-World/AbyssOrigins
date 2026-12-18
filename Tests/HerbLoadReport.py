"""Matched, offscreen comparison of the explicit HerbLoad batch modes.

Positive paired_gain_ms means fewer editor wall-clock milliseconds. Frames
include a synchronous GPU readback. These are not GPU-only or player timings.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import csv
import json
from PIL import Image
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def table(root,key):
    with (root/(key+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def dump(root,name,rows):
    if not rows:return
    with (root/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)


def read(path):
    with Image.open(path) as im:return np.asarray(im.convert('RGB'),dtype=np.int16)


def difference(a,b):
    assert a.shape==b.shape
    d=np.abs(a-b)
    per_pixel=d.max(axis=2)
    planes=d.sum(axis=2,dtype=np.int32)
    peak=np.pad(planes.cumsum(0,dtype=np.int64).cumsum(1,dtype=np.int64),((1,0),(1,0)))
    block=peak[8:,8:]-peak[8:,:-8]-peak[:-8,8:]+peak[:-8,:-8]
    y,x=np.unravel_index(block.argmax(),block.shape)
    return dict(mean=round(float(d.mean()),8),max_channel=int(per_pixel.max()),
                nonzero=int(np.count_nonzero(per_pixel)),above2=int((per_pixel>2).sum()),
                above12=int((per_pixel>12).sum()),above40=int((per_pixel>40).sum()),
                worst_8x8=round(float(block.max()/192.),5),x=int(x),y=int(y))


def measured(root):
    timings=table(root,'timing')
    data=defaultdict(dict)
    for row in timings:
        key=row['shot'],int(row['sample']),int(row['round'])
        mode=row['mode']
        assert mode not in data[key] and float(row['ms'])>0
        data[key][mode]=row
    if not data:return []
    modes=list(next(iter(data.values())))
    assert 'original' in modes
    for k,d in data.items():
        assert d.keys()==set(modes)
        assert len({(v['phase'],v['time'],v['mirror'])for v in d.values()})==1
        assert sorted(int(v['slot']) for v in d.values())==list(range(len(modes)))
    shots=list(dict.fromkeys(k[0] for k in data))
    if (root/'settle.csv').exists():
        # The warm-up mode is also the first measured mode, so this directly
        # estimates the cost of changing pose, independent of shader choice.
        lead=table(root,'settle')
        seen=set();cold=defaultdict(list);overheads=[]
        for r in lead:
            k=r['shot'],int(r['sample']),0
            assert k not in seen
            seen.add(k)
            q=data[k][r['mode']]
            assert int(q['slot'])==0 and all(q[t]==r[t]for t in ('phase','time','mirror'))
            cold[r['shot'],r['mode']].append((float(r['ms']),float(q['ms'])))
        assert seen=={k for k in data if k[2]==0}
        for (shot,mode),values in cold.items():
            initial,again=np.array(values).T
            extra=initial-again
            overheads.append(dict(shot=shot,mode=mode,poses=len(initial),
                median_extra_ms=round(float(np.median(extra)),5),
                mean_extra_ms=round(float(extra.mean()),5),slower=int((extra>0).sum())))
        dump(root,'pose_cost',overheads)
    out=[];stress=[];samples=[];slots=[];candidate=[]
    for shot in shots:
        keys=[k for k in data if k[0]==shot]
        sample=sorted({k[1]for k in keys});rounds=sorted({k[2]for k in keys})
        assert len(keys)==len(sample)*len(rounds)
        def values(mode):return np.array([[float(data[shot,i,j][mode]['ms']) for j in rounds] for i in sample])
        base=values('original')
        if {'live','allMain'}<=set(modes):
            # Compare the production path against the specialized reference
            # directly, without subtracting medians from independent groups.
            delta=(values('allMain')-values('live')).mean(axis=1)
            candidate.append(dict(shot=shot,poses=len(sample),live_faster=int((delta>0).sum()),
                live_vs_allMain_ms=round(float(np.median(delta)),5),
                mean_live_vs_allMain_ms=round(float(delta.mean()),5)))
        for j in rounds:
            for slot in range(len(modes)):
                ms=[float(q['ms']) for i in sample for q in data[shot,i,j].values() if int(q['slot'])==slot]
                assert len(ms)==len(sample)
                slots.append(dict(shot=shot,round=j,slot=slot,poses=len(ms),
                    median_ms=round(float(np.median(ms)),5),mean_ms=round(float(np.mean(ms)),5)))
        for mode in modes:
            alt=values(mode)
            diff=base-alt
            paired=diff.mean(axis=1)
            mid=float(np.median(paired))
            # Rank expensive poses by the average of both modes, keeping
            # either side's isolated hitch from defining the sample alone.
            load=(base+alt).mean(axis=1)*.5
            hot=np.argsort(load,kind='stable')[-max(1,(len(sample)+3)//4):]
            sign=np.array([[int(data[shot,i,j]['original']['slot'])<int(data[shot,i,j][mode]['slot'])
                            for j in rounds]for i in sample])
            reflected=np.array([int(data[shot,i,rounds[0]]['original']['mirror'])>0 for i in sample])
            def med(z):return round(float(np.median(z)),5) if z.size else ''
            if mode!='original':
                stress.append(dict(shot=shot,mode=mode,poses=len(sample),heaviest=len(hot),
                    heavy_gain_ms=med(paired[hot]),heavy_faster=int((paired[hot]>0).sum()),
                    p95_gain_ms=round(float(np.quantile(base,.95)-np.quantile(alt,.95)),5),
                    first_base_ms=med(diff[sign]),first_alt_ms=med(diff[~sign]),
                    after_round0_ms=med(diff[:,1:].mean(axis=1)) if len(rounds)>1 else '',
                    after_round0_faster=int((diff[:,1:].mean(axis=1)>0).sum()) if len(rounds)>1 else '',
                    mirror_poses=int(reflected.sum()),mirror_gain_ms=med(paired[reflected]),
                    direct_poses=int((~reflected).sum()),direct_gain_ms=med(paired[~reflected])))
                for r,i in enumerate(sample):
                    samples.append(dict(shot=shot,sample=i,mode=mode,mirror=int(reflected[r]),
                        heavy=int(r in hot),original_ms=round(float(base[r].mean()),6),
                        tested_ms=round(float(alt[r].mean()),6),gain_ms=round(float(paired[r]),6)))
            out.append(dict(shot=shot,mode=mode,frames=int(alt.size),poses=len(sample),
                median_ms=round(float(np.median(alt)),5),p95_ms=round(float(np.quantile(alt,.95)),5),
                max_ms=round(float(alt.max()),5),paired_gain_ms=round(mid,5),
                median_gain_pct=round(float(np.median(100*paired/base.mean(axis=1))),3),
                mean_gain_ms=round(float(paired.mean()),5),faster_poses=int((paired>0).sum()),
                mirror_poses=sum(int(data[shot,i,rounds[0]]['original']['mirror']) for i in sample)))
    dump(root,'measure',out)
    dump(root,'candidate',candidate)
    dump(root,'slots',slots)
    dump(root,'stress',stress)
    dump(root,'pairs',samples)
    return out


def visual(root):
    commands=table(root,'commands')
    images=table(root,'images')
    views=defaultdict(dict)
    by={}
    tiles={}
    for row in commands:
        pose=row['pose'];mode=row['mode']
        view=int(row['reflection'])
        key=(pose,mode,view,row['bed'],int(row['lod']))
        assert key not in by
        n=int(row.get('tiles',0))
        assert tiles.setdefault((pose,mode),n)==n
        by[key]=[int(row[k]) for k in ('instances','triangles','reserved')]+[int(row.get('solid_instances',0))]
    for row in images:
        pose=row['pose'];mode=row['mode']
        assert mode not in views[pose]
        assert int(row['trail'])==int(pose.startswith('walk-'))
        views[pose][mode]=row
    out=[]
    for pose,modes in views.items():
        assert 'original' in modes and 'repeat' in modes
        assert len({(q['phase'],q['time'],q['fov'],q['mirror'])for q in modes.values()})==1
        ref=read(root/(pose+'-original.png'))
        mirror=int(modes['original']['mirror'])
        baseline={k[2:]:v for k,v in by.items() if k[:2]==(pose,'original')}
        assert len(baseline)>0 and len(baseline)%(3*(1+mirror))==0
        for mode in modes:
            active={k[2:]:v for k,v in by.items() if k[:2]==(pose,mode)}
            assert baseline.keys()==active.keys()
            for k,v in active.items():
                assert v[0]<=baseline[k][0]
                if mode not in ('screen','tiled') and (mode not in ('split','both','full') or not mirror):
                    assert v[0]==baseline[k][0]
                if mode=='noLeaves':assert v[1]==0
                if mode in ('depth','full','early'):assert v[1]==v[2]
                assert 0<=v[3]<=v[0] and (v[3]==0 or (mode=='solid' and k[0]==0))
                if mode in ('screen','allMain','live'):assert (v[1] if k[0]==0 else 0)==v[2]
                if mode=='balanced' and k[0]==1:assert v[2]==0
                if mode not in ('early','earlyNear','depth','near','full','both','balanced','screen','allMain','live'):assert v[2]==0
            if mode=='original':continue
            d=difference(ref,read(root/(pose+'-'+mode+'.png')))
            main_seeds=sum(v[0]for k,v in active.items()if not k[0])
            solid=sum(v[3]for v in active.values())
            direct=sum(v[1]for k,v in active.items()if not k[0])
            reflected=sum(v[1]for k,v in active.items()if k[0])
            extra=sum(v[2]for v in active.values())
            issued=sum(v[1]for v in baseline.values())
            dropped=issued-direct-reflected
            assert dropped>=0
            out.append(dict(pose=pose,mode=mode,pixels=ref.shape[0]*ref.shape[1],mirror=mirror,
                original_tris=issued,direct=direct,reflected=reflected,depth_extra=extra,
                tiles=tiles[pose,mode],main_instances=main_seeds,solid_instances=solid,solid_pct=round(100*solid/max(1,main_seeds),3),
                omitted=dropped,omitted_pct=round(dropped*100/max(1,issued),3),**d))
    dump(root,'differences',out)
    return out


def viewer(root,result):
    if not result['differences']:return
    template=Path(__file__).with_name('HerbLoadCompare.html').read_text('utf-8-sig')
    payload=dict(tag=root.name,timing=result['timing'],differences=result['differences'])
    text=json.dumps(payload,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
    (root/'compare.html').write_text(template.replace('@@RESULTS@@',text),encoding='utf8')


def report(tag):
    if Path(tag).name!=tag or not tag.startswith('HerbLoad'):raise ValueError('Use a HerbLoad* tag')
    root=ROOT/'Proof'/tag
    setup=(root/'setup.txt').read_text('utf-8-sig')
    assert 'Experiment scope released.' in setup
    measured_rows=measured(root)
    if any(r['mode']=='live'for r in measured_rows):
        assert 'Default plant depth setting' in setup
        if 'separately True.' in setup:assert (root/'settle.csv').exists()
    diffs=visual(root)
    modes=list(dict.fromkeys([r['mode']for r in measured_rows+diffs]))
    summary=[]
    print('mode             paired gain in ms (positive = faster)                    worst output channel / >12 / 8x8')
    print('                 '+' '.join(f"{r['shot']:>8s}" for r in measured_rows if r['mode']=='original'))
    for mode in modes:
        delta=[r['paired_gain_ms']for r in measured_rows if r['mode']==mode]
        tests=[r for r in diffs if r['mode']==mode]
        values=' '.join('%8.3f'%x for x in delta)
        row=dict(mode=mode,timed_poses=sum(r['poses']for r in measured_rows if r['mode']==mode),
                 faster_poses=sum(r['faster_poses']for r in measured_rows if r['mode']==mode),
                 shots=len(delta),images=len(tests))
        if tests:
            row.update(max_rgb=max(r['max_channel']for r in tests),above12=sum(r['above12']for r in tests),
                   above40=sum(r['above40']for r in tests),worst_patch=max(r['worst_8x8']for r in tests))
        print(f"{mode:<16} {values:<54}",*(row.get(k,'') for k in ('max_rgb','above12','worst_patch')))
        summary.append(row)
    result=dict(configuration=setup.splitlines(),summary=summary,timing=measured_rows,differences=diffs)
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    viewer(root,result)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tag')
    report(p.parse_args().tag)
