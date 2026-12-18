"""Verify matched CC0 sample transfers, geometry checks, and source provenance."""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Art'))
import RambleTransfer as solver

PACK='4c748767741a3e495d89667b9a218b690ba9810b9517a12e960780e3ca72c4e9'
CASES=[('Walk','RambleSourceWalk','Walk_Loop'),('Run','RambleSourceRun','Jog_Fwd_Loop'),
       ('Formal','RambleFormal','Walk_Formal_Loop')]
MESHES=['Traveler','TravelerWalk','TravelerHill']
VARS=['Base','Direct','Fit']


def require(v,msg):
    if not v:raise ValueError(msg)


@lru_cache(None)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def read(f):return json.loads(f.read_text(encoding='utf8'))


def checks(folder,table,variant):
    source={name:folder/name for name in ['ramble-poses.bin','ramble.csv']}
    source.update({name:ROOT/'Art'/name for name in ['Blocks.json','ArmCheck.py','Vale-sets.json']})
    model=ROOT/'Assets/Moss/Models'
    source['RambleSweep.py']=ROOT/'Tests/RambleSweep.py'
    source['Vale.meshbin']=model/'Vale.meshbin'
    results=[]
    for mesh in MESHES:
        ledger=folder/f'check-{mesh}-arms-body-ground.json'
        report=read(ledger)
        target={k:sha(path) for k,path in source.items()}
        for tail in ['.meshbin','Binding.bytes']:target[mesh+tail]=sha(model/(mesh+tail))
        require(report['inputs_sha256']==target,str(ledger)+' stale inputs')
        require(report['source_frames']==len(table) and report['step']==1 and report['rate']==60,
                'Need full-rate sweep for '+str(ledger))
        require(report['checks']==['arms','body','ground'],str(ledger)+' incomplete checks')
        frames=report['frames']
        require([f['frame'] for f in frames]==list(range(len(table))),str(ledger)+' sample coverage')
        ground=np.array([[f['gaps'][foot] for foot in ['foot.L','foot.R']] for f in frames])
        planted=ground[table[:,8:10].astype(bool)]
        min_tail=min(float(f['gaps']['tail']) for f in frames)
        marked=sum(bool(f['hits']) for f in frames)
        flipped=sum(any(key.startswith('reverse.') for key in f['hits']) for f in frames)
        if variant!='Direct':
            require(not report['summary'] and marked==0,str(ledger)+' unexpected intersection')
            require(ground.min()>=-2 and min_tail>=-2 and planted.max()<=3,str(ledger)+' ground fault')
        results.append(dict(mesh=mesh,samples=len(frames),marked=marked,flipped=flipped,
                            min_foot_mm=float(ground.min()),tail_min_mm=min_tail,
                            stance_min_mm=float(planted.min()),stance_max_mm=float(planted.max()),
                            check_sha256=sha(ledger)))
    return results


def inspect(pace,source,expected):
    fn,rest,desc=solver.read(source,{},0,None)
    require(desc['source_sha256']==PACK and desc['action']==expected,source+' sample changed')
    require(desc['root_mode']=='in-place' and len(desc['mapping'])==21 and desc['bones_source']==65,source+' mapping changed')
    run=pace=='Run'
    base,rows,phase,stride,ref=solver.reference(run)
    h=fn(phase)
    measurements={}
    original=solver.orient(h)[2]
    for variant in VARS:
        folder=solver.proof('Ramble'+pace+variant)
        f=folder/'ramble-poses.bin'
        meta=read(folder/'mapping.json')
        require(meta['source']['extract_sha256']==desc['extract_sha256'],source+' changed skeleton extract')
        require(meta['source']['mapping']==desc['mapping'] and meta['source']['action']==expected,source+' mapping')
        require(meta['target']['solver_sha256']==sha(Path(solver.__file__)) and
                meta['target']['reference_sha256']==ref['reference_sha256'] and
                meta['target']['bind_sha256']==sha(solver.BIND),source+' stale driver')
        require(sha(f)==meta['matrices_sha256'] and sha(folder/'ramble.csv')==meta['rows_sha256'],str(f)+' capture mismatch')
        require(struct.unpack_from('<IIf',f.read_bytes())==(len(base),41,60.),str(f)+' matrix header')
        data=np.fromfile(f,dtype='<f4',offset=12).reshape(-1,496)
        recomputed=base if variant=='Base' else solver.retarget(base,rows,h,rest,desc['meters_per_source_unit']['leg'],run,variant=='Fit')
        require(np.max(abs(recomputed-data))<1.e-6,str(f)+' different from current solver')
        require(np.array_equal(data[:,492:],base[:,492:]),source+' altered facial performance')
        table,m=solver.explain(data,base,h,rows,stride,variant)
        require(np.allclose(table,np.loadtxt(folder/'ramble.csv',delimiter=',',skiprows=1),rtol=1.e-7,atol=1.e-8),
                str(f)+' ground sample mismatch')
        require(m==meta['metrics'],str(f)+' metrics differ')
        if variant=='Fit':
            require(m['swing_only_ankle_rms_mm']>1 and m['rms_vs_base_mm']['paw']>1,source+' no transfer')
            require(min(m['shoulder_correlation'])>(.5 if pace=='Formal' else .95),source+' lost arm phase')
        levels=checks(folder,table,variant)
        coverage=sum(i['samples'] for i in levels)
        marked=sum(i['marked'] for i in levels)
        m['meshes']=levels
        m['total_mesh_checks']=coverage
        m['flagged_mesh_checks']=marked
        m['stance_min_mm']=min(i['stance_min_mm'] for i in levels)
        m['stance_max_mm']=max(i['stance_max_mm'] for i in levels)
        m['best_height_offset_residual_mm']=(m['stance_max_mm']-m['stance_min_mm'])*.5
        m['min_foot_mm']=min(i['min_foot_mm'] for i in levels)
        measurements[variant]=m
        print(folder.name,'flags',f'{marked}/{coverage}','horizontal mm',round(m['max_horizontal_support_drift_mm'],5),
              'stance mm',m['stance_min_mm'],m['stance_max_mm'])
    excursions=[]
    for s,k,vol,word in solver.SIDES:
        v=solver.mul(solver.inv(original),h[k+5]-h[k+4])
        excursions.append(float(np.ptp(np.unwrap(np.arctan2(-v[:,2],-v[:,1])))/solver.D))
    return dict(pace=pace,source=desc,source_upper_arm_sweep_deg=excursions,reference=ref,results=measurements)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--plates',help='Unity Plate.RambleRetarget output proof tag')
    args=cli.parse_args()
    dest=solver.proof('RambleTransfer')
    dest.mkdir(exist_ok=True)
    report={'gaits':[inspect(*case) for case in CASES]}
    if args.fixture:
        fn,rest,fixture=solver.read('RambleFixture',{},0,None)
        v=fixture['leg_scaled_cycle_root_m']
        require(fixture['root_mode']=='travel' and -.39<v[2]<-.38 and abs(v[0])<.001,'Synthetic travel extraction')
        require(np.ptp(fn(np.arange(30)/30)[0][:,2])<.02,'Incomplete synthetic root removal')
        report['synthetic_travel_fixture_only']=fixture
    if args.plates:
        folder=solver.proof(args.plates)
        log=(ROOT/'Logs'/(args.plates+'.log')).read_text(encoding='utf-8-sig',errors='replace')
        require('ORIGIN offline retarget plates 2 matched gaits' in log,'Incomplete Unity run')
        images={}
        for pace in ['walk','run']:
            for suffix,size in [('',(2040,1524)),('-views',(1616,1758))]:
                f=folder/('retarget-'+pace+suffix+'.png')
                require(struct.unpack_from('>II',f.read_bytes(),16)==size,str(f)+' image dimensions')
                require(f'ORIGIN plate {f.stem} {size[0]}x{size[1]} peak' in log,'Missing Unity plate '+f.name)
                images[f.name]=sha(f)
        report['study_plates']={'folder':args.plates,'sha256':images}
    solver.write(dest/'verification.json',report)
    print('Verified all matrix streams and complete three-level sweeps.')


if __name__=='__main__':main()
