import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Geo import *
import Basin,Giant,Spring,Observance,Bower,Cascade
def advance(name,*jobs):
    k=len(data)
    for job in jobs:job()
    return (name,k,len(data))
def collect():
    parts=[]
    parts.append(advance('Vale',Basin.make,Spring.ledge,Giant.grove,Observance.make,Bower.make))
    parts.append(advance('Brook',Basin.current,Spring.fall,Spring.spray,Cascade.make))
    return parts
def build():
    parts=collect()
    stats=[]
    if '--contact' in sys.argv:
        from GroundLight import paint
        paint(data[:parts[0][2]])
    for ix in [0,1]:
        ob=max(data,key=lambda o:np.max(o['p'][:,1]) if ix==0 else -np.min(o['p'][:,1]))
        print('ORIGIN vertical check',ob['name'],world(ob['p'])[:,1].min(),world(ob['p'])[:,1].max())
    for name,k,end in parts:
        if name=='Vale' and '--brook-only' in sys.argv:
            from Reach import binary
            import hashlib
            snapshot=json.loads((D/'Waterway.json').read_text(encoding='utf8'))
            key=hashlib.sha256((OUT/'Vale.meshbin').read_bytes()).hexdigest()
            assert key==json.loads((D/'Skylight.json').read_text())['model']
            a,_=binary()
            offset=0
            for o in data[k:end]:
                rows=a[offset:offset+len(o['p'])]
                assert np.array_equal(world(o['p']),rows['position'])
                o['ink']=rows['paint'][:,3].astype('d')
                o['aux']=rows['data'].astype('d')
                offset+=len(rows)
            assert offset==len(a)
            stats.append(snapshot['geometry'][0])
            continue
        stats.append(export(name,data[k:end]))
        bounds=np.cumsum([len(o['f'])*(o['f'].shape[1]-2) for o in data[k:end]])
        (D/(name+'-sets.json')).write_text(json.dumps([(int(limit),o['group'],o['name']) for limit,o in zip(bounds,data[k:end])]))
    full=dict(source='Waterway',geometry=stats)
    (D/'Waterway.json').write_text(json.dumps(full,indent=2),encoding='utf8')
    if '--nosave' not in sys.argv:save('Waterway',data)
if __name__=='__main__':build()

