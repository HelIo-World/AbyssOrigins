"""Offline integrity and surface audit for editable and exported pairs.
Run with Blender's bundled Python. Does not open Unity, rewrite geometry or
touch production assets. Optional --prefabs verifies Unity YAML references.
"""
from pathlib import Path
import argparse, json, hashlib, struct, re
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
MODELS=ROOT/'Art'/'Goblet'
ASSET=ROOT/'Assets'/'Moss'/'Goblet'
PREFABS=ROOT/'Assets'/'Resources'/'Goblet'
PROOF=ROOT/'Proof'/'Goblet'
NAMES=re.findall(r'"([A-Za-z]+)"',(ASSET/'Editor'/'GobletBuild.cs').read_text('utf-8-sig').split('string[] Names =')[1].split('};')[0])
fmt=np.dtype([('position','<f4',3),('normal','<f4',3),('rgba','u1',4),('paint','<f2',4),('ao','<f2',2)])
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(value,tag):
    if not value: raise ValueError(tag)
def header(path):
    with path.open('rb') as f:
        magic,n,m,stride=struct.unpack('<4sIII',f.read(16))
        require(magic==b'MSH1' and n>0 and m>0 and stride==fmt.itemsize,path)
        require(path.stat().st_size==16+stride*n+12*m,path)
        return np.fromfile(f,fmt,n),np.fromfile(f,'<i4',3*m).reshape(-1,3)
def check(path,entry):
    v,f=header(path)
    require(len(v)==entry['vertices'] and len(f)==entry['triangles'],path)
    require(int(f.min())>=0 and int(f.max())<len(v),path)
    require(np.isfinite(v['paint']).all() and np.isfinite(v['ao']).all(),path)
    require(v['ao'].min()>=0 and v['ao'].max()<=1 and v['rgba'][:,3].min()==255,path)
    require(np.abs(np.linalg.norm(v['normal'],axis=1)-1.).max()<.00005,path)
    types=v['paint'][:,2].astype(np.int32)
    require(types.min()>=101 and types.max()<=119 and np.all(types==v['paint'][:,2]),path)
    require((np.ptp(types[f],axis=1)==0).all(),path)
    p=v['position'].astype(np.float64)
    require(np.isfinite(p).all(),path)
    require(np.allclose(p.min(0),entry['low'],atol=1.e-5) and np.allclose(p.max(0),entry['high'],atol=1.e-5),path)
    A=p[f[:,0]];B=p[f[:,1]];C=p[f[:,2]]
    twice=np.linalg.norm(np.cross(B-A,C-A),axis=1)
    return dict(filename=path.name,sha256=digest(path),bytes=path.stat().st_size,
                vertices=len(v),triangles=len(f),minFaceArea=float(twice.min()*.5),collapsed=int((twice==0.).sum()),
                surfaceTypes=[int(k) for k in np.unique(types)],bounds=np.stack([p.min(0),p.max(0)]).round(5).tolist())
def guid(path):
    return re.search(r'guid: ([0-9a-f]+)',Path(str(path)+'.meta').read_text('utf-8-sig')).group(1)
def check_prefab(name):
    file=PREFABS/(name+'.prefab')
    txt=file.read_text('utf-8-sig')
    require(txt.count('MeshRenderer:')==2 and txt.count('LODGroup:')==1,name+' LOD')
    for suffix in ('','Far'):
        ref=guid(ASSET/'Mesh'/(name+suffix+'.meshbin'))
        require(txt.count(ref)==1,name+' mesh GUID')
    require(txt.count(guid(ASSET/'Watershed.mat'))==2,name+' material GUID')
    return digest(file)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--prefabs',action='store_true')
    p.add_argument('--strict',action='store_true')
    opts=p.parse_args()
    expected=set("""Basin Shallow Fan Bud Hideout Crystal Spiral Crooked Chute Tide
        Fortitude Fern Glow Marker Resting Elder Vault Coil Spore Slate Lichen Spring
        Wave Fossil Support Dewbell Emberpod Saltstar Nightspray Mistwing Cinderwing""".split())
    require(len(NAMES)==len(expected) and set(NAMES)==expected,
            f'landmark list: missing {expected-set(NAMES)}, unexpected {set(NAMES)-expected}')
    summary={};offset=0;near=far=0;collapsed=0
    for name in NAMES:
        source=MODELS/(name+'.blend')
        stamp=json.loads((MODELS/(name+'.json')).read_text('utf-8-sig'))
        require(digest(source)==stamp['sha256'],name+' source changed')
        row=dict(sourceSha=stamp['sha256'],sourceSize=source.stat().st_size)
        for level in ('full','low'):
            record=stamp[level]
            row[level]=check(ASSET/'Mesh'/(record['name']+'.meshbin'),record)
            collapsed+=row[level]['collapsed']
            offset+=row[level]['bytes']
        n=row['full']['triangles'];m=row['low']['triangles']
        require(0<m<n,name+' level sizes')
        near+=n;far+=m
        if opts.prefabs:row['prefabSha']=check_prefab(name)
        print(name,n,m,row['full']['collapsed'],row['low']['collapsed'])
        summary[name]=row
    report=dict(entries=summary,totalBytes=offset,totalTriangles=near,farTriangles=far,collapsed=collapsed)
    (PROOF/'library.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
    print('TOTAL',len(NAMES),near,far,offset,collapsed)
    if opts.strict:require(not collapsed,'Export precision loss')
if __name__=='__main__':main()
