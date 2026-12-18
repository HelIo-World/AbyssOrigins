"""Compare slow draws to the same 60 Hz movement at identical wall times."""
from RambleCadenceBuild import (Route, Samples, ROOT, SRC, B, PROOF, EDITOR, drive, build, sha)
from pathlib import Path
import argparse
import csv
import json
import struct
import tempfile
import numpy as np

SPAWN=(-1.25,-.05,180,0)
SLOPE=(-13.549305,-3.665814,168,0)
CROSS=(-13.5642147,-3.4416215,-103,0)
BANK=(-12.785044,-6.2981944,0,0)
MODES=['60','30','mixed','irregular','stall80','stall100']
INTERVALS={'60':[5],'30':[10],'mixed':[5,10,5,5,10,10],
           'irregular':[5,10,5,5,10,5,24,6,5,5,10,5,5,10,5,10,5,5,10,5,5,10,5,30,5,5,5,10,5,10]}


def rest(n,g=False):return n,0,0,False,g
def go(n,x=0,z=-1,run=True,g=False):return n,x,z,run,g


def catalogue():
    yield Route('straight',SPAWN,[rest(15),go(93,run=False),go(93),rest(84)],2)
    yield Route('stop-walk',SPAWN,[rest(17),go(74,run=False),rest(92)],2)
    yield Route('stop-run',SPAWN,[rest(17),go(74),rest(92)],2)
    yield Route('start',SPAWN,[rest(18),go(118),rest(85)],1)
    yield Route('double',SPAWN,[rest(18),go(78),go(23,0,1),go(15),go(38,0,1),rest(95)],2)
    yield Route('rock',CROSS,[rest(20),go(18,1,0),go(14,-1,0),go(27,1,0),rest(96)],2)
    yield Route('bank',BANK,[rest(20),go(53,0,1),go(35),rest(96)],2)
    yield Route('switchback',SLOPE,[rest(32),go(51),go(42,1,0),go(42,-1,0),go(80,0,1),rest(96)],3)
    yield Route('tap',SPAWN,[rest(15),go(8),rest(8),go(7,0,1),rest(13),go(8),rest(15),go(7,1,0),rest(100)],3)
    for n in range(53,77,3):
        yield Route('turn-'+str(n),SPAWN,[rest(19),go(n),go(52,0,1),rest(95)],2)
    for n in (12,18,22,26,28,32,40,48,54,64,79,97,109,124,126,132,145,164,178,195,213,223,229,235,240):
        root=(SPAWN,CROSS,SLOPE,BANK)[n%4]
        # Stick is world-space here, with a fixed orbit yaw of zero.
        yield Route('cancel-'+str(n),root,[rest(24),rest(n,True),go(52,0,1,n%3!=0),rest(96)],2)
    yield Route('cue-brake',SPAWN,[rest(20),go(64),rest(142,True),go(47,1,0),rest(93)],2)
    yield Route('cue-held',SPAWN,[rest(20),go(54),go(10,g=True),rest(257,True),rest(82)],2)
    yield Route('cue-interrupted',CROSS,[rest(20),rest(117,True),go(3,-1,0),rest(7),go(44),rest(90)],2)
    yield Route('cue-complete',SLOPE,[rest(20),rest(270,True),rest(72)],1)


def schedule(route,mode):
    # 300 ticks/s exactly represent 16 2/3, 33 1/3, 80 and 100 ms. Never
    # straddle a command, which would confound display time and input delay.
    result=[]
    index=0
    for k,(frames,*_) in enumerate(route.segments):
        left=frames*5
        first=True
        while left:
            if mode.startswith('stall'):
                base=int(mode[5:])*3//10 if k==route.event and first else 5
            else:
                intervals=INTERVALS[mode]
                base=intervals[index%len(intervals)]
                index+=1
            dt=min(base,left)
            if dt==24 and 0<left-dt<5:dt=20
            if 0<left-dt<5:dt=left if left<=30 else base-5
            result.append((k,dt,first))
            left-=dt
            first=False
    return result


def replay(tmp,driver,route,modes=MODES):
    tasks=[(route,schedule(route,mode)) for mode in modes]
    return {mode:Samples(a,spec[1]) for a,spec,mode in zip(drive(tmp,driver,tasks),tasks,modes)}


def vec(x):return np.linalg.norm(x,axis=-1)
def extreme(x):return np.max(x.reshape(len(x),-1),axis=1)


def align(ref,t):
    i=t//5
    u=(t%5).reshape((-1,)+(1,)*(ref.ndim-1))*.2
    return ref[i]*(1-u)+ref[np.minimum(i+1,len(ref)-1)]*u


def runbatches(tmp,runner,routes,modes=MODES):
    for first in range(0,len(routes),12):
        batch=routes[first:first+12]
        tasks=[(route,schedule(route,mode)) for route in batch for mode in modes]
        frames=iter(drive(tmp,runner,tasks))
        for i,route in enumerate(batch):
            yield route,{mode:Samples(next(frames),tasks[i*len(modes)+j][1]) for j,mode in enumerate(modes)}

def calibrate(tmp,driver):
    straight=next(catalogue())
    salute=Route('calib',(-13.549305,-3.665814,168,168),
                 [rest(24),rest(97,True),go(49,0,1,False),rest(43)],2)
    a=replay(tmp,driver,straight,['60'])['60']
    b=replay(tmp,driver,salute,['60'])['60']
    def read(tag):return np.fromfile(PROOF/tag/'ramble-poses.bin',dtype='<f4',offset=12).reshape(-1,496)
    index=np.loadtxt(PROOF/'RambleGreeting2/ramble.csv',delimiter=',',skiprows=1)
    use=(index[:,1]==5)&(index[:,20]<98)
    def delta(actual,recorded):
        m=(actual[:,:492].astype(float)-recorded[:,:492]).reshape(-1,41,3,4)
        err=vec((m[:,:,:,:3]@B[:,:,None])[:,:,:,0]+m[:,:,:,3])
        return dict(samples=len(m),joint_mm=float(err.max()*1000),
                    max_matrix=float(np.max(abs(m))),face=float(np.max(abs(actual[:,492:]-recorded[:,492:]))))
    return dict(straight=delta(a.packed[:202],read('Ramble07')[:202]),
                greeting=delta(b.packed[index[use,20].astype(int)+25],read('RambleGreeting2')[use]))


def measure(route,mode,a,ref):
    if a.t[-1]!=ref.t[-1] or a.dt.max()>30 or a.dt[1:].min()<5:raise ValueError('Bad schedule')
    j=np.flatnonzero(a.segment==route.event)[0]
    end=a.t[j-1]+150
    root_err=vec(a.root-align(ref.root,a.t))*1000
    # Detect complete swings between observed frames from the internal clock.
    # Do not infer them from the displayed planted flags or a slip threshold.
    elapsed=np.column_stack([a.elapsedL,a.elapsedR])
    span=np.column_stack([a.spanL,a.spanR])
    settled=elapsed>=span
    raw=settled[1:]&settled[:-1]&a.new[1:]
    world_step=vec(np.diff(a.ankle_world,axis=0))*1000
    skip=raw&(world_step>20)
    visible=np.column_stack([a.heelL,a.heelR])[1:]*1000
    missed=skip&(visible<4)
    lift=a.samples[:,7:9]
    dyaw=(np.diff(a.yaw)+180)%360-180
    direction=np.deg2rad(a.yaw[1:])[:,None]
    disp=np.diff(a.ankle_world,axis=0)
    back=(disp[:,:,0]*np.sin(direction)+disp[:,:,2]*np.cos(direction))*1000
    # Near-flat touchdown in a fast brake. Exclude a turning foot, contact
    # intervals containing another step, and starts from a loaded stance.
    finishing=(~settled[:-1])&settled[1:]&~a.new[1:]&(lift[:-1]<.008)
    braking=finishing&(abs(dyaw[:,None])<3)&(a.speed[1:,None]<.7)&(a.ankle[:-1,:,2]<-.042)
    pull=np.where(braking,np.maximum(0,back),0)
    ordinary=pull*(a.dt[1:,None]<=5)
    mm=1000.
    gap=vec(a.ankle[:,0]-a.ankle[:,1])*mm
    drift=a.slip()*mm
    row=dict(route=route.name,mode=mode,frames=len(a.t)-1,ticks=int(a.t[-1]),event_tick=int(a.t[j-1]),event_ms=a.dt[j]/.3,
             long_frames=int(np.sum(a.dt>=24)),within_frame=int(skip.sum()),invisible=int(missed.sum()),
             hidden_mm=float(np.max(world_step*missed)),heel_mm=float(visible[skip].min()) if skip.any() else None,
             slip_mm=float(drift.max()),miss_mm=float(a.ik.max()*mm),min_span_mm=float(gap.min()),
             root_error_mm=float(root_err.max()),brake_mm=float(pull.max()),brake_60_mm=float(ordinary.max()),
             settled=bool(a.loaded[-1].all() and a.greet[-1]<0 and a.blush[-1]==0),
             leftover=int(np.sum((a.greet<0)&(a.blush!=0))),grin_max=float(a.blush.max()),
             delay_ms=0., max_gesture_rate=0.)
    if route.name.startswith('cancel-') or route.name=='cue-interrupted':
        if a.greet[j-1]<0 or not (a.greet[j:]<0).any():raise ValueError('Missing cancellation')
        finish=j+int(np.flatnonzero(a.greet[j:]<0)[0])
        row['delay_ms']=float((a.t[finish]-a.t[j-1])/.3)
        travel=np.minimum(a.greet[j-1:finish],4.2-a.greet[j-1:finish])
        if len(travel)>1:
            rate=-np.diff(travel)*300/a.dt[j:finish]
            if rate.min()<-.001:raise ValueError('Non-monotone release')
            row['max_gesture_rate']=float(rate.max())
    choose=set(np.flatnonzero(skip.any(axis=1))+1)
    if pull.max()>10:choose.add(int(np.argmax(extreme(pull))+1))
    if mode.startswith('stall'):choose.add(j)
    if route.name.startswith('cancel-') and a.dt[j]>=10:choose.add(j)
    for field in ['ankle','pad','paw','claw','ankle_world']:
        current=getattr(a,field)
        ideal=align(getattr(ref,field),a.t)
        step=extreme(vec(np.diff(current,axis=0)))*mm
        equivalent=extreme(vec(np.diff(ideal,axis=0)))*mm
        offset=extreme(vec(current-ideal))*mm
        # The frame displacement and the excess over the same interval are
        # separate metrics. A 100 ms gap naturally skips six 60 Hz poses.
        row[field+'_step_mm']=float(step.max())
        row[field+'_excess_mm']=float(max(0,np.max(step-equivalent)))
        row[field+'_peak_mm']=float(offset.max())
        row[field+'_event_mm']=float(offset[j])
        row[field+'_half_sec_mm']=float(offset[j:np.searchsorted(a.t,end+1)].max())
        if field in ('ankle','claw'):
            if step.max()>(130 if field=='ankle' else 115):choose.add(int(np.argmax(step)+1))
            if (step-equivalent).max()>40:choose.add(int(np.argmax(step-equivalent)+1))
    if gap.min()<145:choose.add(int(np.argmin(gap)))
    if mode in ('60','mixed') and route.name in ('turn-74','double','cancel-26','cue-brake','rock','tap'):
        choose.add(j)
        choose.add(int(np.argmax(extreme(world_step))+1))
    return row,sorted({i+k for i in choose for k in (-1,0,1) if 0<i+k<len(a.t)})


def record(tag,driver,tmp,modes=MODES):
    folder=PROOF/tag
    folder.mkdir(exist_ok=True)
    summary=dict(inputs_sha256=driver[2],calibration=calibrate(tmp,driver),modes=modes)
    records=[]
    poses=[]
    rows=[]
    routes=list(catalogue())
    for ri,(route,results) in enumerate(runbatches(tmp,driver,routes,modes)):
        ref=results['60']
        for k,(mode,a) in enumerate(results.items()):
            row,choose=measure(route,mode,a,ref)
            records.append(row)
            anchors=a.slip()
            for i in choose:
                frame=len(rows)
                rows.append([frame,3+ri*len(modes)+k,a.t[i]/300,*a.root[i],a.yaw[i],a.speed[i],int(a.left[i]),int(a.right[i]),
                    a.liftL[i],a.liftR[i],*a.ankle[i].ravel(),a.ik[i],anchors[i].max(),i,round(300/a.dt[i]),
                    int(a.t[i]),int(a.dt[i]),a.greet[i],a.blend[i],a.blush[i]])
                poses.append(a.packed[i].copy())
    f=folder/'ramble-poses.bin'
    f.write_bytes(struct.pack('<IIf',len(poses),41,1.)+np.asarray(poses,dtype='<f4').tobytes())
    cols='frame,course,t,x,y,z,yaw,speed,left,right,liftL,liftR,ankleLx,ankleLy,ankleLz,ankleRx,ankleRy,ankleRz,ik,slip,sourceFrame,hz,ticks,dtTicks,greet,blend,blush'
    np.savetxt(folder/'ramble.csv',rows,delimiter=',',header=cols,comments='',fmt='%.10g')
    with (folder/'routes.csv').open('w',encoding='utf8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    summary['sha256']={name:sha(folder/name) for name in ['ramble-poses.bin','ramble.csv','routes.csv']}
    summary['mesh_poses']=len(poses)
    summary['routes']=len(routes)
    summary['replays']=len(records)
    summary['frames']=sum(r['frames'] for r in records)
    summary['ticks_per_second']=300
    summary['profiles']={}
    for mode in modes:
        group=[r for r in records if r['mode']==mode]
        aggregate={}
        for key in ['frames','long_frames','within_frame','invisible','leftover']:
            aggregate[key]=sum(r[key] for r in group)
        aggregate['unsettled']=sum(not r['settled'] for r in group)
        for key in group[0]:
            if not key.endswith('_mm') and key not in ('delay_ms','max_gesture_rate'):continue
            valid=[r for r in group if r[key] is not None]
            if not valid:continue
            best=min if key in ('min_span_mm','heel_mm') else max
            r=best(valid,key=lambda r:r[key])
            aggregate[key]=[round(r[key],6),r['route']]
        for key in ['claw_event_mm','paw_event_mm','claw_half_sec_mm']:
            cancel=[r for r in group if r['route'].startswith('cancel-')]
            r=max(cancel,key=lambda r:r[key])
            aggregate['cancel_'+key]=[round(r[key],6),r['route']]
        summary['profiles'][mode]=aggregate
        print(mode,aggregate['frames'],'draws, support mm',aggregate['slip_mm'][0],
              'invisible',aggregate['invisible'],'/',aggregate['within_frame'],'heel',aggregate.get('heel_mm'),
              'brake',aggregate['brake_60_mm'],'claw',aggregate['cancel_claw_event_mm'])
    (folder/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf8')
    print('Calibration',summary['calibration'])
    print(summary['frames'],'draws',len(poses),'selected mesh samples')
    return summary


def validate(summary):
    failed=[]
    def expect(ok,msg):
        if not ok:failed.append(msg)
    for name,r in summary['calibration'].items():
        expect(r['joint_mm']<.15 and r['max_matrix']<.001 and r['face']<.001,name+' Unity calibration')
    tested=0
    for k,p in summary['profiles'].items():
        tested+=p['within_frame']
        expect(p['leftover']==p['unsettled']==0,k+' unfinished gesture or stance')
        expect(p['invisible']==0,k+' flat-to-flat jump between contact points')
        expect(p['slip_mm'][0]<.25 and p['miss_mm'][0]<.25,k+' planted paw or IK drift')
        expect(p['min_span_mm'][0]>110,k+' crossed ankles')
        expect(p['delay_ms'][0]<720 and p['max_gesture_rate'][0]<6.21,k+' greeting release')
        expect(p['root_error_mm'][0]<4,k+' root mismatch vs 60')
        expect(p['cancel_claw_event_mm'][0]<10,k+' cancellation departed from baseline')
        expect(p['brake_60_mm'][0]<30 and p['brake_mm'][0]<45,k+' near-ground retract during braking')
        if k=='60':
            expect(p['ankle_step_mm'][0]<70 and p['paw_step_mm'][0]<115,'60 Hz discontinuity')
    expect(tested>=10,'No coverage of complete sub-frame pivots')
    if failed:raise ValueError('; '.join(failed))


def verify_files(folder,pressure):
    summary=json.loads((folder/'summary.json').read_text(encoding='utf8'))
    validate(summary)
    folders=[folder]
    if pressure:folders.extend([PROOF/(folder.name+x) for x in ('Pressure','Cliff')])
    ledger={}
    for d in folders:
        info=json.loads((d/('summary.json' if d==folder else 'check.json')).read_text(encoding='utf8'))
        for name,checksum in info['inputs_sha256'].items():
            candidates=[SRC/name,ROOT/'Tests'/name,ROOT/'Art'/name,ROOT/'Assets/Resources'/name]
            if not any(x.is_file() and sha(x)==checksum for x in candidates):raise ValueError('Stale input '+name)
        if d!=folder and info['pressure_sha256']!=sha(SRC/'Editor/RamblePressure.cs'):
            raise ValueError('Stale route source')
        expected=info['sha256' if d==folder else 'outputs_sha256']
        if not all(sha(d/file)==value for file,value in expected.items()):raise ValueError('Stale capture '+str(d))
        n=struct.unpack_from('<I',(d/'ramble-poses.bin').read_bytes())[0]
        mesh={}
        for name in ['Traveler','TravelerWalk','TravelerHill']:
            report=d/f'check-{name}-arms-body-ground.json'
            obj=json.loads(report.read_text(encoding='utf8'))
            if obj['summary'] or obj['checks']!=['arms','body','ground'] or obj['step']!=1 or obj['source_frames']!=n:
                raise ValueError('Incomplete or failed mesh check '+str(report))
            if len(obj['frames'])!=n or any(v['hits'] or v['frame']!=i for i,v in enumerate(obj['frames'])):
                raise ValueError('Review collisions '+str(report))
            for file,checksum in obj['inputs_sha256'].items():
                paths=[d/file,ROOT/'Assets/Moss/Models'/file,ROOT/'Art'/file,ROOT/'Tests'/file]
                if not any(x.is_file() and sha(x)==checksum for x in paths):raise ValueError('Changed mesh input '+file)
            limits=obj['limits_mm_and_frame']
            if any(g['min'][0]<-2 or g.get('max_planted',[0])[0]>3 for g in limits.values()):
                raise ValueError('Ground gap '+str(report))
            mesh[name]=dict(check_sha256=sha(report),frames=n,limits=limits)
        ledger[d.name]=mesh
    (folder/'verified.json').write_text(json.dumps(ledger,indent=2),encoding='utf8')
    print('All sampled mesh results current and clean.')


def main():
    import re
    from RambleCadenceBuild import regress
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--editor-data',type=Path,default=EDITOR)
    parser.add_argument('--tag',default='RambleCadence')
    parser.add_argument('--pressure',action='store_true',help='Replay existing 90 stress and 20 steep-ground routes too')
    parser.add_argument('--verify',action='store_true',help='Check existing manifests and complete mesh reports, without resimulation')
    parser.add_argument('--observe',action='store_true',help='Record a failing control for diagnosis only')
    args=parser.parse_args()
    if not re.fullmatch('RambleCadence[A-Za-z0-9]*',args.tag):parser.error('Require RambleCadence proof tag')
    folder=(PROOF/args.tag).resolve()
    if folder.parent!=PROOF:parser.error('Unsafe proof folder')
    if args.verify:
        verify_files(folder,args.pressure)
        return
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        driver=build(tmp,args.editor_data,pressure=args.pressure)
        driver[2][Path(__file__).name]=sha(Path(__file__))
        result=record(args.tag,driver,tmp)
        if args.pressure:regress(driver,args.tag)
        if args.observe:print('Diagnostic capture only, thresholds not enforced.')
        else:validate(result)


if __name__=='__main__':main()
