"""Verify complete Ramble mesh reports and their capture fingerprints.

Run after the Unity routes and the three-level Blender sweeps, for example
    python -B Tests/RambleReport.py Ramble07 RamblePressure4 RambleCliff4 RambleGreeting2
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import struct

ROOT=Path(__file__).resolve().parents[1]
NAMES=('Traveler','TravelerWalk','TravelerHill')


def check(condition,what):
    if not condition:raise ValueError(what)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(tag,kind):
    check(re.fullmatch(r'Ramble[A-Za-z0-9_-]*',tag),tag)
    d=ROOT/'Proof'/tag
    with (d/'ramble.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    n=len(rows)
    raw=(d/'ramble-poses.bin').read_bytes()
    count,bones,rate=struct.unpack_from('<IIf',raw)
    check(count==n and bones==41 and len(raw)==12+1984*n,tag+' matrix count')
    check(all(int(row['frame'])==i for i,row in enumerate(rows)),tag+' frame IDs')
    courses=len({row['course'] for row in rows})
    check(courses==(3,90,20,8)[kind],tag+' routes')
    if kind==0:check(n==1623 and rate==60,tag+' paired route length')
    if kind==3:
        check(all(not float(r['blush']) or int(r['active']) for r in rows),tag+' blush')
        check(max(float(r['blush']) for r in rows)>.5,tag+' active greeting')
    run=(ROOT/'Logs'/(tag+'.log')).read_text(encoding='utf-8-sig',errors='replace')
    lines=[s for s in run.splitlines() if s.startswith('ORIGIN ramble ')]
    checkpoint=('matching Dawn + Study '+str(len(raw))+' bytes','stress 28800 frames','cliff 16800 frames','greeting 2023 frames')[kind]
    check(any(checkpoint in line for line in lines),tag+' Unity result')
    metrics=dict(tag=tag,samples=n,routes=courses,unity=list(dict.fromkeys(lines)),levels={})
    source={name:d/name for name in ('ramble-poses.bin','ramble.csv')}
    source.update({name:ROOT/'Art'/name for name in ('Blocks.json','ArmCheck.py','Vale-sets.json')})
    source['RambleSweep.py']=ROOT/'Tests/RambleSweep.py'
    model=ROOT/'Assets/Moss/Models'
    source['Vale.meshbin']=model/'Vale.meshbin'
    fingerprints={k:digest(v) for k,v in source.items()}
    for mesh in NAMES:
        report=json.loads((d/f'check-{mesh}-arms-body-ground.json').read_text(encoding='utf8'))
        target=fingerprints.copy()
        for suffix in ('.meshbin','Binding.bytes'):target[mesh+suffix]=digest(model/(mesh+suffix))
        check(report['inputs_sha256']==target,tag+' '+mesh+' stale inputs')
        check(not report['summary'] and report['name']==mesh,tag+' '+mesh+' mesh issues')
        frames=report['frames']
        check(len(frames)==n==report['source_frames'] and report['step']==1,tag+' incomplete scan')
        check(all(f['frame']==i and not f['hits'] for i,f in enumerate(frames)),tag+' contact')
        low=min(f['gaps'][side] for f in frames for side in ('foot.L','foot.R'))
        air=max(f['gaps'][side] for f,r in zip(frames,rows)
                for side,key in (('foot.L','left'),('foot.R','right')) if int(r[key]))
        tail=min(f['gaps']['tail'] for f in frames)
        check(low>=-2 and air<=3 and tail>=0,tag+' ground')
        metrics['levels'][mesh]=dict(min_mm=low,max_supported_mm=air,tail_mm=tail,
                                  tail_root_samples=report['tail_mount_samples'])
    metrics['capture_sha256']=fingerprints['ramble-poses.bin']
    return metrics


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('paired','pressure','cliff','greeting'):parser.add_argument(key)
    args=parser.parse_args()
    results=[inspect(tag,i) for i,tag in enumerate((args.paired,args.pressure,args.cliff,args.greeting))]
    output=dict(pose_samples=sum(r['samples'] for r in results),
                mesh_samples=len(NAMES)*sum(r['samples'] for r in results),captures=results)
    print(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False))
