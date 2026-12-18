"""Verify the actual files consumed by MeshReader, not just the authoring arrays.
Run with a Python environment containing NumPy. --plate additionally inspects
the eight fixed camera cells emitted by RayTest. No graphics app is launched.
"""
from pathlib import Path
import os, argparse, hashlib, json, struct
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Art/LayerSky'
ASSET=ROOT/'Assets/Moss/LayerSky/Mesh'
DEST=ROOT/'Proof/LayerSky'
VERTEX=np.dtype([('p','3f4'),('n','3f4'),('c','4u1'),('tex','4f2'),('ao','2f2')])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def intervals(v):
    return [float(np.min(v)),float(np.max(v))]
def mesh(name,log):
    path=ASSET/(name+'.meshbin')
    expected=log[name]
    assert digest(path)==expected['sha'],path
    b=path.read_bytes()
    header,n,t,stride=struct.unpack_from('<4s3I',b)
    assert header==b'MSH1' and stride==VERTEX.itemsize==40
    assert len(b)==16+40*n+12*t and n==expected['vertices'] and t==expected['triangles']
    stream=np.frombuffer(b,VERTEX,n,16)
    ix=np.frombuffer(b,'<u4',3*t,16+40*n).reshape(-1,3)
    assert np.max(ix)<n
    for channel in stream.dtype.fields:assert np.isfinite(stream[channel]).all()
    unit=np.linalg.norm(stream['n'],axis=1)
    assert np.max(abs(unit-1))<.001
    assert np.min(stream['ao'])>=0 and np.max(stream['ao'])<=1
    q=stream['p']
    assert max(abs(q.min(0)-expected['low']))<.002
    assert max(abs(q.max(0)-expected['high']))<.002
    a,b,c=q[ix].transpose(1,0,2)
    area=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
    assert np.min(area)>1.e-11
    ids=stream['tex'][:,2]
    assert np.all((180<=ids)&(ids<=190)) and np.all(ids==np.rint(ids))
    assert np.all(ids[ix]==ids[ix[:,0]][:,None])
    coverage={str(int(k)):int((ids[ix[:,0]]==k).sum()) for k in np.unique(ids)}
    report=dict(vertices=n,triangles=t,materialTriangles=coverage,normals=intervals(unit),
                area=intervals(area),authoredPieces=expected['pieces'])
    if name.startswith('Fumarole'):
        jets=[]
        for vent in log['nozzles']:
            phase=float(np.float16(vent['phase']))
            active=(ids==189)&(stream['tex'][:,3]==phase)
            tab=q[active]
            pos=np.array([vent['x'],vent['y'],vent['z']])
            dist=np.linalg.norm((tab-pos)[:,[0,2]],axis=1)
            assert len(dist)>40 and dist.min()<.035
            assert max(abs(tab[:,1]-pos[1]))<.89
            jets.append(dict(phase=phase,controlPoints=len(dist),centering=float(dist.min()),
                             waterLevel=float(tab[0,1])))
        report['jets']=jets
    if name.startswith('Acid'):
        main=stream[(ids==188)&(stream['tex'][:,3]==0.)]
        times=np.unique(main['tex'][:,1])
        edges=[]
        for value in times:
            if value<0:continue
            cross=main[main['tex'][:,1]==value]['p']
            edges.append(cross.mean(0))
        curve=np.asarray(edges)
        assert np.all(np.diff(curve[:,1])<0.) and np.all(np.diff(curve[:,2])<0.)
        assert abs(curve[0,1]-35.217)<.103 and curve[-1,1]<-.6
        report['chute']={'start':curve[0].tolist(),'end':curve[-1].tolist(),'crossSections':len(curve)}
    print(name,n,t,round(float(area.sum()),2),'m2')
    return report
def plate(path):
    from PIL import Image
    values=np.asarray(Image.open(path).convert('RGB'))
    assert values.shape[:2]==(1952,1780)
    rows=[]
    for pair in np.split(values,4):
        for p in np.hsplit(pair,2):
            lum=p@np.array([.2126,.7152,.0722])
            saturated=(p.min(2)>=253).mean()
            clips=(p.max(2)>=253).mean()
            l=np.percentile(lum,[10,50,90,99])
            rows.append(dict(low=float(l[0]),median=float(l[1]),top=float(l[2]),peak=float(l[3]),
                             clipped=float(saturated),maxChannel=float(clips)))
            print(len(rows)-1,'p10/50/90/99',np.round(l,1),'white fraction',
                  round(float(saturated),5),round(float(clips),5))
    return rows
def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--plate',nargs='*',type=Path,default=[])
    args=parser.parse_args()
    report={}
    for name in ('Acid','Nimbus','Fumarole'):
        log=json.loads((ART/(name+'.json')).read_text(encoding='utf-8'))
        assert digest(ART/(name+'.blend'))==log['master']
        for item,h in log['producers'].items():
            assert digest(ART/item)==h,item
        for tag in (name,name+'Far'):
            report[tag]=mesh(tag,log)
        assert report[name+'Far']['triangles']<.291*report[name]['triangles']
    for name,size in [('Silk',512*512),('Convection',96*64*96)]:
        field=np.fromfile(ART/(name+'.raw'),'u1').reshape(size,4)
        assert np.all(field.std(0)>36)
        report[name]=dict(size=size,std=field.std(0).tolist())
    DEST.mkdir(exist_ok=True,parents=True)
    (DEST/'meshes.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if args.plate:
        frames={item.as_posix():plate(item) for item in args.plate}
        (DEST/'range.json').write_text(json.dumps(frames,indent=2),encoding='utf-8')
if __name__=='__main__':run()
