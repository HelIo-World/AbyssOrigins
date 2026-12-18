"""Compare source, exact region splits, and HLOD in one TerrainStreamReview run.
The synchronized editor timings are not estimates of player frame rate.
"""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def table(root,name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def difference(a,b):
    a,b=[np.array(Image.open(p).convert('RGB'),dtype='i2') for p in (a,b)]
    assert a.shape==b.shape
    dist=np.abs(a-b)
    largest=dist.max(axis=2)
    intensity=dist.mean(axis=2)
    integral=np.pad(intensity.cumsum(0).cumsum(1),((1,0),(1,0)))
    patch=(integral[8:,8:]-integral[:-8,8:]-integral[8:,:-8]+integral[:-8,:-8])/64
    y,x=np.unravel_index(np.argmax(patch),patch.shape)
    return dict(width=a.shape[1],height=a.shape[0],mean=float(np.mean(dist)),
                rmse=float(np.sqrt((dist.astype(float)**2).mean())),peak=int(largest.max()),
                changed=int((largest>0).sum()),above12=int((largest>12).sum()),
                above40=int((largest>40).sum()),worst_8x8=float(patch.max()),top_left=[int(x),int(y)])


def stats(values):
    v=np.asarray(list(values),float)
    if not len(v):return None
    return dict(samples=len(v),median=float(np.median(v)),p95=float(np.quantile(v,.95)),maximum=float(np.max(v)))


def group(rows,key,mode):
    return [r for r in rows if r[key]==mode]


def inspect(root):
    info=(root/'configuration.txt').read_text('utf-8-sig')
    assert 'Dawn renderer, children, source mesh, mirror list and depth hook restored.' in info
    fixed=table(root,'views')
    motion=table(root,'motion')
    jobs=table(root,'loads')
    totals=table(root,'totals')
    assert set(r['mode'] for r in fixed)=={'source','exact','hlod'}
    views=[r['view'] for r in fixed if r['mode']=='source']
    assert len(set(views))==len(views)>0
    bypose={}
    for view in views:
        modes={r['mode']:r for r in fixed if r['view']==view}
        a,b,c=(modes[k] for k in ('source','exact','hlod'))
        assert len({r['mirror'] for r in modes.values()})==1
        assert int(a['tris'])==int(b['tris'])>=int(c['tris'])
        assert all(int(r['view_tris'])<=int(r['tris']) and int(r['missing'])==0 and int(r.get('awaiting_parent',0))==0 for r in modes.values())
        assert all(int(r['view_meshes'])>0 for r in modes.values())
        assert int(a['original_held_B'])==int(b['original_held_B'])==int(c['original_held_B'])
        source,exact,hlod=[root/(mode+'-'+view+'.png') for mode in ('source','exact','hlod')]
        bypose[view]=dict(split=difference(source,exact),lod=difference(exact,hlod),
                    total=difference(source,hlod),
                    ms=[float(row['p50_ms']) for row in (a,b,c)],
                    view_tris=[int(row['view_tris']) for row in (a,b,c)],
                    view_meshes=[int(row['view_meshes']) for row in (a,b,c)],
                    reflected_tris=[int(row['reflected_tris']) for row in (a,b,c)],
                    mirror_enabled=bool(int(c['mirror'])),
                    settle_ms=[float(row['settle_ms']) for row in (a,b,c)],
                    shadow_enabled_tris=[int(row['tris']) for row in (a,b,c)],
                    streaming_payload=int(c['proxy_B'])+int(c['detail_B']),
                    original_held_B=int(c['original_held_B']))
    restored=difference(root/('source-'+views[0]+'.png'),root/('restored-'+views[0]+'.png'))
    restored["pixel_identical"]=restored['changed']==0
    if not restored['pixel_identical']:
        print("Warning: camera image differs after restoring original Dawn renderer",restored)
    switches={}
    for p in sorted(root.glob('handoff-*-from.png')):
        switches[p.stem.split('-')[1]]=difference(p,p.with_name(p.name.replace('-from.','-to.')))
    assert set(switches)=={p.stem.split('-')[1] for p in root.glob('handoff-*-to.png')}
    summary={}
    for mode in ('exact','hlod'):
        rows=group(jobs,'mode',mode)
        reads=[r for r in rows if not r['operation'].startswith('evict')]

        measure=next(r for r in totals if r['mode']==mode)
        assert int(measure['submitted'])==int(measure['finished'])==len(reads)
        assert int(measure['io_B'])==sum(int(r['file_B']) for r in reads)
        assert int(measure['evicted'])==len(rows)-len(reads)
        assert int(measure.get('evicted_parents',0))==sum(r['operation']=='evict_far' for r in rows)
        assert int(measure['reserve_calls'])>0
        assert int(measure['stale'])==sum(r['operation']=='stale' for r in reads)
        # Replay main-thread events independently to bound the resident
        # high-water mark and both per-tick budgets (including setup).
        buffers={}
        peak=0
        bursts={}
        for row in rows:
            tick=int(row['tick'])
            op=row['operation']
            slot=int(row['region'])
            size=int(row['file_B'])
            if op=="stale":continue
            frame=bursts.setdefault(tick,[0,0,0])
            if op in ("evict","evict_far"):
                discard,retain=("far","near") if op=="evict_far" else ("near","far")
                assert (slot,retain) in buffers, 'Premature eviction before replacement'
                assert buffers.pop((slot,discard))==size
                frame[2]+=1
            else:
                assert op in ('near','far') and (slot,op) not in buffers
                buffers[slot,op]=size
                frame[0]+=size
                frame[1]+=1
            assert frame[0]<=840*1024 and frame[1]<=2 and frame[2]<=2
            peak=max(peak,sum(buffers.values()))
        # Stream file sizes also include a header (4 bytes + 32 per mesh).
        # The HLOD vertex/index payload must fit under this bound.
        assert int(measure['peak_payload_B'])<=peak
        live=[r for r in reads if r['operation']!='stale']
        summary[mode]=dict(total=measure,
            max_uploaded_file_B_per_tick=max(r[0] for r in bursts.values()),
            total_raw_buffers_peak_B=int(measure["peak_payload_B"])+int(measure["original_held_B"]),
            load_worker_ms=stats(r['worker_ms'] for r in reads),
            load_queue_to_drain_ms=stats(r['queue_to_drain_ms'] for r in reads),
            upload_ms=stats(r['main_ms'] for r in live),
            evict_ms=stats(r['main_ms'] for r in rows if r['operation'].startswith('evict')),
            static_payload_B=stats(int(r['proxy_B'])+int(r['detail_B']) for r in group(fixed,'mode',mode)))
    moving={}
    if motion:
        for name in ('source','hlod'):
            samples=group(motion,'mode',name)
            moving[name]=dict(camera_ms=stats(r['ms'] for r in samples),
                management_ms=stats(r['stream_ms'] for r in samples),
                resident_B=stats(r['resident_B'] for r in samples),
                max_staging_bytes=max(int(r['staging_limit_B']) for r in samples),
                late_frames=sum(int(r['missing'])>0 for r in samples),
                critical_frames=sum(int(r['critical'])>0 for r in samples),
                waiting_for_parent_frames=sum(int(r.get('awaiting_parent',0))>0 for r in samples),
                changed_frames=sum(int(r['switched']) for r in samples))
        assert len(group(motion,'mode','hlod'))==len(group(motion,'mode','source'))
        assert max(int(r['upload_B']) for r in motion)<=840*1024 and max(int(r['inflight']) for r in motion)<=3
        src=group(motion,'mode','source')
        alt=group(motion,'mode','hlod')
        for a,b in zip(src,alt):
            assert all(a[k]==b[k] for k in ('sample','seconds','mirrored'))
        active={r['sample'].zfill(4) for r in alt if int(r['switched'])}
        assert set(switches)<=active, 'Handoff images from a different run'
        moving['handoff_frames']=sorted(active)
        moving['handoff_images']=len(switches)
        moving['one_to_one_capture']=set(switches)==active
        moving['timing_note']='Pairs insert extra synchronized renders outside timing. Use PAIRS=0 for a timing run.'
        moving['delta_hlod_minus_source_ms']=stats(float(b['ms'])-float(a['ms']) for a,b in zip(src,alt))
        moving['hlod']['max_payload_with_source_B']=int(summary['hlod']['total']['original_held_B'])+int(moving['hlod']['resident_B']['maximum'])
    data=dict(views=bypose,identical_pose_switches=switches,restored=restored,
              loading=summary,moving=moving,configuration=info.splitlines())
    (root/'measurements.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('view       ms source / split / HLOD       split mean   HLOD mean  >12   >40  8x8 peak    resident MiB')
    for key,r in bypose.items():
        t=' / '.join('%6.2f'%x for x in r['ms'])
        print('%-10s %s %10.4f %11.4f %5d %5d %8.3f %12.2f'%(key,t,r['split']['mean'],r['total']['mean'],
              r['total']['above12'],r['total']['above40'],r['total']['worst_8x8'],r['streaming_payload']/1048576))
    print('restore',restored)
    print('motion',{k:v for k,v in moving.items() if k!='handoff_frames'})
    print('stream',summary['hlod'])
    print('switches',len(switches),'worst',max(switches.items(),key=lambda kv:kv[1]['worst_8x8'],default=None))
    return data


def compare(first,second,current):
    """Compare matching camera poses. Do not combine runs with different lighting,
    source meshes or animation paths into an estimate of frame-rate gain.
    """
    previous=json.loads((first/'measurements.json').read_text(encoding='utf8'))
    views=sorted(previous['views'].keys() & current['views'].keys())
    if not views:raise ValueError("No common camera poses")
    old=[r.split()[1] for r in previous['configuration'] if r.startswith('hlod ')]
    new=[r.split()[1] for r in current['configuration'] if r.startswith('hlod ')]
    if old!=new or not old:raise ValueError('Vale source meshes differ')
    images={}
    for view in views:
        row={}
        for mode in ('source','exact','hlod'):
            name=mode+'-'+view+'.png'
            row[mode]=difference(first/name,second/name)
        row['over40']=[p['views'][view]['total']['above40'] for p in (previous,current)]
        images[view]=row
    graph={}
    for key in sorted(previous['identical_pose_switches'].keys() & current['identical_pose_switches'].keys()):
        graph[key]=[{field:p['identical_pose_switches'][key][field] for field in
                       ('peak','above12','above40','worst_8x8')} for p in (previous,current)]
    streams=[]
    for p in (previous,current):
        measures=p['loading']['hlod']['total']
        streams.append({name:int(measures.get(name,0)) for name in
                        ('submitted','evicted','evicted_parents','stale','io_B','peak_payload_B','original_held_B')})
    replay={}
    a,b=[group(table(root,'motion'),'mode','hlod') for root in (first,second)]
    if a and b:
        key=lambda row:(row['sample'],row['seconds'],row['mirrored'])
        matches=[key(row) for row in a]==[key(row) for row in b]
        replay=dict(samples=[len(a),len(b)],matching_schedule=matches)
        if matches:
            fields=('displayed','tris','view_tris','reflected_tris','switched')
            replay['layout_differences']={f:sum(x[f]!=y[f] for x,y in zip(a,b)) for f in fields}
            replay['resident_B_delta']=stats(int(y['resident_B'])-int(x['resident_B']) for x,y in zip(a,b))
            replay['combined_median_ms']=[p['moving']['hlod']['camera_ms']['median'] for p in (previous,current)]
            replay['source_median_ms']=[p['moving']['source']['camera_ms']['median'] for p in (previous,current)]
            replay['capture_pairs']=[len(p['identical_pose_switches']) for p in (previous,current)]
        else:
            # A handoff with the same numeric frame id can have a different pose.
            graph={}
    out=dict(runs=[first.name,second.name],source_digest=old[0],views=images,handoffs=graph,
             loading=streams,motion=replay,
             note='Arrays follow run order. Deltas are second minus first. Editor measurements include readback.')
    path=second/('against-'+first.name+'.json')
    path.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    print('Compared runs',first.name,second.name,'max RGB difference across common views',
          {m:max(r[m]['peak'] for r in images.values()) for m in ('source','exact','hlod')})
    print('stream comparison',streams,'motion',replay)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tag',help='Proof/TerrainStream* directory name without Proof/')
    p.add_argument('--compare',help='Optional prior run with measurements.json')
    args=p.parse_args()
    def folder(tag):
        if Path(tag).name!=tag or not tag.startswith('TerrainStream'):p.error('Expected a TerrainStream* folder name')
        return ROOT/'Proof'/tag
    root=folder(args.tag)
    current=inspect(root)
    if args.compare:compare(folder(args.compare),root,current)


if __name__=='__main__':
    main()
