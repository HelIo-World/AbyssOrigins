"""Verify the generated Unity prefab references the current Reg master.

Read-only. Requires a successful RegBuild.Build after changing a pivot.
"""
from pathlib import Path
import re, json, hashlib
import numpy as np
from Measure import read, ROOT, OUT, MESH
SOURCE=ROOT/'Art'/'Reg'
MOSS=ROOT/'Assets'/'Moss'
PREFAB=ROOT/'Assets'/'Resources'/'Party'/'Reg'/'Reg.prefab'
def guid(path):
    return re.search(r'^guid: (\w+)$',Path(str(path)+'.meta').read_text(),flags=re.M)[1]
def run():
    master=hashlib.sha256((SOURCE/'Reg.blend').read_bytes()).hexdigest()
    source=json.loads((OUT/'source.json').read_text(encoding='utf8'))
    model=json.loads((SOURCE/'Bind.json').read_text(encoding='utf8'))
    assert source['sha256']==master
    assert source['mesh']==model['meshes']
    p=PREFAB.read_text(encoding='utf8')
    assert p.count('::RegActor')==1 and p.count('::TravelerDetail')==1
    required=[MOSS/'Reg'/'Fringe.tint',MOSS/'Actor.mat',MOSS/'Line.mat']
    required.extend(MESH/('TravelerReg'+suffix+'.meshbin') for suffix in ('','Walk','Hill'))
    for path in required:
        assert path.exists() and guid(path) in p, str(path)
    block=p.split('::RegActor',1)[1].split('--- !',1)[0]
    ids=[int(n) for n in re.findall(r'{fileID: (\d+)}',block.split('joints:')[1].split('bind:')[0])]
    assert len(set(ids))==len(ids)==41 and 0 not in ids
    parents=np.frombuffer(bytes.fromhex(re.search(r'parents: ([a-fA-F0-9]+)',block)[1]),'<i4')
    positions=np.asarray(re.findall(r'{x: ([-+.\deE]+), y: ([-+.\deE]+), z: ([-+.\deE]+)}',
                                    block.split('bind:')[1].split('parents:')[0]),float)
    assert positions.shape==(41,3)
    joints=model['joints']
    assert np.array_equal(parents,[j['parent'] for j in joints])
    errors=np.linalg.norm(positions-np.asarray([j['at'] for j in joints]),axis=1)
    for i in np.where(errors>1e-6)[0]:
        print('Stale pivot',joints[i]['label'],round(errors[i]*1e3,3),'mm')
    for level,tag in enumerate(('','Walk','Hill')):
        v,b,f=read('TravelerReg'+tag)
        record=model['meshes'][level]
        assert record['triangles']==len(f) and record['vertices']==len(v)
        assert record['binding']==hashlib.sha256(v.tobytes()).hexdigest()
        assert set(b['j'].ravel())==set(range(41))
        assert set(b['morph'][:,3].astype(int))=={0,1,2}
        print(tag or 'Near','triangles',len(f),'vertices',len(v))
    assert errors.max()<1.e-6,'RegBuild.Build required to refresh pivots'
    print('Reg master + prefab + all meshes in sync',master[:16])
if __name__=='__main__':run()
