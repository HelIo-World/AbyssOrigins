"""Round-trip the sole editable master without touching a Unity project import."""
import sys, tempfile, json, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Art'/'Riko'))
from Kit import *
import Rigging, Publish

meshes=Rigging.from_master()
orig=json.loads((HERE/'Bind.json').read_text(encoding='utf-8'))
report={'master':Rigging.signature(HERE/'Riko.blend')}
assert report['master']==orig['master']
with tempfile.TemporaryDirectory(prefix='trial-',dir=PROOF) as temporary:
    temp=Path(temporary)
    Publish.APP=F.OUT=Publish.PROOF=temp
    src=[q for q in meshes if q['kind']!=29]
    lens=[q for q in meshes if q['kind']==29]
    for j,m in enumerate(orig['meshes']):
        name=m['name']
        level=lens if j==3 else Publish.lower(src,j) if j else src
        result=Publish.save_level(name,level)
        for ext,field,folder in [('.meshbin','meshHash',APP),('Binding.bytes','bindHash',APP),('.slices',None,PROOF)]:
            fname=name+ext
            h=Rigging.signature(temp/fname)
            assert h==Rigging.signature(folder/fname),fname
            if field: assert h==m[field],field
        report[name]=result

def merged(items):
    return np.concatenate([q['p'] for q in items])
body=merged(meshes)
brim=merged(q for q in meshes if q['group']==CROWN)
cheek=merged(q for q in meshes if q['name'].startswith('Cheek '))
# Real-time anatomy captures lateral cheek turning and sagittal changes in
# addition to the projected plate landmarks. All tests sample master points.
X,Y,Z=cheek.T
def swath(y,r=1.5): return np.abs(Y-y)<r
def front(y,r): return Z[swath(y,r)&(abs(X)<2.)].max()
eye=[q['p'] for q in meshes if q['name']=='Eye window']
millimetres=dict(height=np.ptp(body[:,1]),brim=np.ptp(brim[:,0]),temple=np.ptp(X[swath(205,3)]),jaw=np.ptp(X[swath(290,3)]),
    noseDepth=front(231,4)-front(250,3),profile=np.ptp(Z[swath(204,4)]),
    cheek=np.ptp(cheek[(cheek[:,1]>213.)&(cheek[:,1]<243.),0]),
    eyeSeparation=abs(np.ptp([.5*(q[:,0].min()+q[:,0].max()) for q in eye])),
    eyeSpan=np.ptp(eye[0][:,0]),eyeHeight=np.ptp(eye[0][:,1]),
    foot=1350.-body[:,1].max())
report['millimetres']={k:round(float(x),4) for k,x in millimetres.items()}
assert abs(millimetres['foot'])<.0001 and abs(millimetres['height']-1350.)<4
assert len(eye)==2 and 116.<millimetres['eyeSeparation']<123.
print('Head sections and relief:',report['millimetres'])
# The revised 3D face replaces the old 252-mm flat silhouette with a ~247 mm
# dressed width (239 mm sculpture × 1.0328 head fit), keeping the original lens, eye spacing, height and 368-mm helmet.
assert 343.<millimetres['brim']<369. and 245.<millimetres['cheek']<248.
assert 2.5<millimetres['cheek']-millimetres['temple']<7.
assert .76<millimetres['jaw']/millimetres['cheek']<.85
assert 7.<millimetres['noseDepth']<12. and 248.<millimetres['profile']<265.
assert len(Rigging.bones)==41
assert {o['kind'] for o in meshes}>={8,21,22,23,29}
for o in meshes:
    w=o['packed']
    assert np.allclose(w[:,4:].sum(1),255) and w[:,:4].max()<41
    for field in ('c','uv','aux','p','shape','ink','n'):
        if o.get(field) is not None:
            assert np.isfinite(o[field]).all(),(o['name'],field)
print('Measurements:',report['millimetres'])
print('Eight Unity binaries and four lookup tables exactly match master.')
(PROOF/'Roundtrip.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')