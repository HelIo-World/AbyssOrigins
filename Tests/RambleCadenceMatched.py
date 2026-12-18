"""Inspect all former event poses missed by the new extrema, plus their neighborhoods."""
from pathlib import Path
import json
import struct
import tempfile

import numpy as np
import RambleCadence as cadence
from RambleCadenceBuild import PROOF, build, sha
from RambleCadenceCompare import CONTROL, FINAL

MATCH=PROOF/'RambleCadenceMatched'


def main():
    def trace(d):return np.loadtxt(d/'ramble.csv',delimiter=',',skiprows=1)
    def key(row):return int(row[1]),int(row[20])
    first,latest=trace(CONTROL),trace(FINAL)
    reports=list(CONTROL.glob('check-*-body.json'))
    if len(reports)!=3:raise ValueError('Missing control body checks')
    hits={j['frame'] for f in reports for j in json.loads(f.read_text(encoding='utf8'))['frames'] if j['hits']}
    old={key(row):i for i,row in enumerate(first)}
    current={key(row):i for i,row in enumerate(latest)}
    missing=set(old)-set(current)
    wanted=missing.copy()
    for i in hits:
        course,k=key(first[i])
        wanted.update((course,k+j) for j in range(-3,4) if (course,k+j) not in current)
    if not wanted:raise ValueError('No additional samples')
    final=json.loads((FINAL/'summary.json').read_text(encoding='utf8'))
    for folder in [CONTROL,FINAL]:
        manifest=json.loads((folder/'summary.json').read_text(encoding='utf8'))
        if sha(folder/'ramble.csv')!=manifest['sha256']['ramble.csv']:raise ValueError('Stale pose index')
    MATCH.mkdir(exist_ok=True)
    rows=[]
    poses=[]
    indices={}
    with tempfile.TemporaryDirectory(dir=MATCH) as tmp:
        driver=build(tmp)
        driver[2]['RambleCadence.py']=sha(Path(cadence.__file__))
        if driver[2]!=final['inputs_sha256']:raise ValueError('Refresh runtime capture')
        routes=list(cadence.catalogue())
        for course in sorted({k[0] for k in wanted}):
            ri,mi=divmod(course-3,len(cadence.MODES))
            mode=cadence.MODES[mi]
            a=cadence.replay(tmp,driver,routes[ri],[mode])[mode]
            anchors=a.slip()
            for i in sorted(t for j,t in wanted if j==course):
                if i<=0 or i>=len(a.t):continue
                if (course,i) in old and a.t[i]!=first[old[course,i],22]:raise ValueError('Different event time')
                frame=len(rows)
                rows.append([frame,course,a.t[i]/300,*a.root[i],a.yaw[i],a.speed[i],int(a.left[i]),int(a.right[i]),
                             a.liftL[i],a.liftR[i],*a.ankle[i].ravel(),a.ik[i],anchors[i].max(),i,round(300/a.dt[i]),
                             int(a.t[i]),int(a.dt[i]),a.greet[i],a.blend[i],a.blush[i]])
                poses.append(a.packed[i].copy())
                indices[(course,i)]=frame
    if not missing.issubset(indices):raise ValueError('Missing original events')
    if any(first[old[k],22]!=latest[current[k],22] for k in set(old)&set(current)):
        raise ValueError('Mismatched display timestamps')
    name='ramble-poses.bin'
    (MATCH/name).write_bytes(struct.pack('<IIf',len(poses),41,1.)+np.asarray(poses,dtype='<f4').tobytes())
    header=(FINAL/'ramble.csv').read_text(encoding='utf8').splitlines()[0]
    np.savetxt(MATCH/'ramble.csv',rows,delimiter=',',header=header,comments='',fmt='%.10g')
    pairs={}
    for i in sorted(hits):
        k=key(first[i])
        pairs[i]=dict(course=k[0],source_frame=k[1],tick=int(first[i,22]),
                      proof=FINAL.name if k in current else MATCH.name,frame=current.get(k,indices.get(k)))
    manifest=dict(control_reports={p.name:sha(p) for p in reports},control_index=sha(CONTROL/'ramble.csv'),
                  current_index=sha(FINAL/'ramble.csv'),restored_controls=len(missing),matched_controls=len(old),
                  prior_flags=pairs,additional_poses=len(rows),inputs_sha256=driver[2],script_sha256=sha(Path(__file__)),
                  outputs_sha256={file:sha(MATCH/file) for file in [name,'ramble.csv']})
    (MATCH/'matched.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print(len(rows),'additional poses, all',len(old),'control times matched;',len(hits),'original collision samples.')


if __name__=='__main__':main()
