"""Audit the serialized, usable Unity resources after LayerSkyBuild.Build."""
from pathlib import Path
import argparse, json, re
from Survey import ART, DEST, ROOT, np
LIVE=ROOT/'Assets/Resources/LayerSky'
SHADERS=ROOT/'Assets/Moss/LayerSky'
def guid(target):
    meta=Path(str(target)+'.meta')
    value=re.search(r'(?m)^guid: ([0-9a-f]{32})$',meta.read_text('utf8'))
    assert value and target.is_file(),target
    return value.group(1)
def binary(text,key):
    line=re.search(r'(?m)^ +'+key+r': ([0-9a-f]+)y?$',text)
    return bytes.fromhex(line.group(1))
def mesh(name):
    code=(LIVE/(name+'.asset')).read_text('utf8')
    n=int(re.search(r'm_VertexCount: (\d+)',code).group(1))
    kind=int(re.search(r'm_IndexFormat: (\d+)',code).group(1))
    pts=np.frombuffer(binary(code,'_typelessdata'),'<f4').reshape(n,-1)
    idx=np.frombuffer(binary(code,'m_IndexBuffer'),'<u4' if kind else '<u2').reshape(-1,3)
    assert idx.max()<n and np.isfinite(pts).all()
    assert 3*len(idx)==int(re.search(r'indexCount: (\d+)',code).group(1))
    return pts,idx
def colors(name):
    ink=(LIVE/(name+'.mat')).read_text('utf8')
    assert guid(SHADERS/(name+'.shader')) in ink
    for field,link in [('_CloudVein','Convection'),('_SilkField','Silk')]:
        value=re.search(field+r':\s+m_Texture: (.*)',ink).group(1)
        assert guid(LIVE/(link+'.asset')) in value
    if name=='Stratum':assert guid(SHADERS.parent/'Pigment.asset') in ink
def anchors(name):
    layout=(LIVE/(name+'.prefab')).read_text('utf8')
    objects=re.split('--- !u!1 &',layout)
    plume='Cumulus' if name=='Nimbus' else 'Spouts'
    for tag,target,surface in [
            ('Near',SHADERS/'Mesh'/(name+'.meshbin'),'Stratum'),
            ('Far',SHADERS/'Mesh'/(name+'Far.meshbin'),'Stratum'),
            ('Plume',LIVE/(name+'Volume.asset'),plume)]:
        obj=next(o for o in objects if 'm_Name: '+tag+'\n' in o)
        assert guid(target) in obj and guid(LIVE/(surface+'.mat')) in obj
        assert ('m_Enabled: '+str(int(tag!='Far'))) in obj
    a,idx=mesh(name+'Volume')
    if name=='Nimbus':
        # Front-culling the volume proxy requires coherent outward winding.
        p=a[idx,:3]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        assert np.all(((p.mean(1)-[0,5,0])*n).sum(1)>0)
        assert len(idx)==12
        return {'shellFaces':len(idx)}
    quads=a.reshape(-1,4,9)
    assert np.max(abs(quads[:,:,:3]-quads[:,:1,:3]))==0
    key=quads[:,0,7].astype('i')
    parts={str(k):int((key==k).sum()) for k in np.unique(key)}
    if name=='Acid':assert np.array_equal(np.unique(key),[4,5,6,7])
    if name=='Fumarole':
        assert np.array_equal(np.unique(key),[1,2,3])
        nozzles=json.loads((ART/(name+'.json')).read_text('utf8'))['nozzles']
        for jet in nozzles:
            control=quads[:,0,:]
            picked=control[(key==1)&(control[:,8]==np.float16(jet['phase']))]
            assert len(picked)==64
            p=np.array([jet['x'],jet['y']-.17,jet['z']])
            assert np.max(abs(picked[:,:3]-p))<2e-5
    return {'batches':1,'quadGroups':parts}
def roots():
    colors('Lode')
    assert guid(SHADERS.parent/'Pigment.asset') in (LIVE/'Lode.mat').read_text('utf8')
    peak=0.;total=0;faces=0
    with (DEST/'Lower.bin').open('rb') as raw:
        for j in range(24):
            n,m=np.fromfile(raw,'<i4',count=2)
            ref=np.fromfile(raw,'<f4',count=n*15).reshape(n,15)
            ids=np.fromfile(raw,'<i4',count=m*3).reshape(m,3)
            name='Lower%02d'%(j%12)+('Scree' if j>=12 else 'Vein')
            a,b=mesh(name)
            assert len(a)==n and np.array_equal(b,ids),name
            err=float(np.max(abs(a-ref[:,:a.shape[1]])))
            assert err<.005,(name,err)
            peak=max(peak,err);total+=len(a);faces+=len(b)
    return dict(vertices=total,triangles=faces,maxDeviation=peak)

def tideGap(a):
    rings=a.reshape(112,353,7)
    r=np.linalg.norm(rings[:,:,[0,2]],axis=2)
    assert np.max(abs(rings[:,0,:3]-rings[:,-1,:3]))<.0003
    assert np.min(np.diff(r,axis=0))>.01
    lip=rings[15]
    assert np.max(abs(lip[:,5]))<1e-4
    s,radial,y,l,h=np.fromfile(DEST/'FaultPath.bin','<f4').reshape(-1,5).T
    mask=y< -2940
    theta=s[mask]*(np.pi/512.)
    strip=(radial-l)[mask,None]*np.column_stack((np.cos(theta),np.sin(theta)))-np.array([57.,-3.])
    gap=np.linalg.norm(strip[:,None,:]-lip[None,:,[0,2]],axis=2)
    notch=float(lip[:,0].max())
    height=float(lip[:,1].max())
    return dict(gap=float(gap.min()),notch=notch,crest=height,minChord=float(np.min(np.diff(r,axis=0))))

def exterior():
    import FaultSurvey
    field,strip,library=FaultSurvey.load()
    colors('Fault')
    ink=(LIVE/'Fault.mat').read_text('utf8')
    assert guid(LIVE/'Escarpment.asset') in ink and guid(SHADERS.parent/'Pigment.asset') in ink
    pixels=np.frombuffer(binary((LIVE/'Escarpment.asset').read_text('utf8'),'_typelessdata'),'<f2').reshape(field.shape)
    diff=np.abs(pixels-field)
    # Editor Mathf and command line Mono round differently by a half ULP
    # at the R16 threshold. Compare physical distances, not PNG conversions.
    assert np.all(diff.max(axis=(0,1))<=[.251,.251,.0079,.0079]) and diff.mean()<.00031
    peak=0.;verts=0
    travel=np.fromfile(DEST/'FaultTravel.bin','<f4').reshape(-1,2)
    for i,(v,f) in enumerate(library):
        if i:
            v=np.hstack((v,travel[:len(v)]));travel=travel[len(v):]
        name='FaultShell' if i==0 else 'Fault%d%d%d'%((i-1)//9,(i-1)//3%3,(i-1)%3)
        a,b=mesh(name)
        assert a.shape==v.shape and np.array_equal(b,f),name
        err=float(np.max(abs(a-v)))
        assert err<.0005,(name,err)
        verts+=len(v)
        peak=max(peak,err)
    return dict(templates=len(library),points=verts,drift=peak,stations=len(strip))
def cavern():
    for name in ('Aster','Skylight'):colors(name)
    assert guid(SHADERS.parent/'Pigment.asset') in (LIVE/'Aster.mat').read_text('utf8')
    kinds=('Crust','Choir','Window')
    counts=dict.fromkeys(kinds,0)
    error=0.;area=0;total=0
    with (DEST/'Hollow.bin').open('rb') as raw:
        for _ in range(27):
            k,j,n,m=np.fromfile(raw,'<i4',count=4)
            name='Hollow%02d'%k+kinds[j]
            ref=np.fromfile(raw,'<f4',count=n*17).reshape(n,17)
            ids=np.fromfile(raw,'<i4',count=m*3).reshape(m,3)
            actual,triangles=mesh(name)
            if j!=1:ref=ref[:,:14]
            assert actual.shape==ref.shape and np.array_equal(triangles,ids),name
            diff=np.abs(actual-ref)
            assert diff[:,:3].max()<.0025 and diff[:,3:].max()<.005,(name,diff.max(),np.unravel_index(diff.argmax(),diff.shape))
            if j==2:
                pt=actual[triangles,:3]
                flat=np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0])
                assert np.all((flat*(pt.mean(axis=1)-actual[:,:3].mean(axis=0))).sum(axis=1)>0)
            area+=actual.nbytes+triangles.nbytes
            total+=int(n)
            counts[kinds[j]]+=int(m)
            error=max(error,float(diff.max()))
        assert len(raw.read())==0
    return dict(sets=counts,maxDeviation=error,bytes=int(area),vertices=total)
def test(allowOld):
    summary={}
    if not allowOld:
        summary['exterior']=exterior()
        summary['lower']=roots()
        summary['cavern']=cavern()
    for name in ('Silk','Convection'):
        pixels=binary((LIVE/(name+'.asset')).read_text('utf8'),'_typelessdata')
        base=(ART/(name+'.raw')).read_bytes()
        assert len(pixels)>len(base) and pixels[:len(base)]==base
        summary[name]=len(pixels)
    for name in ('Air','Cumulus','Shower','Spindrift','Spouts','Stratum','Tide','Vapour'):
        colors(name)
    for name in ('Acid','Fumarole','Nimbus'):
        summary[name]=anchors(name)
    for name in ('Air','Shower','Spindrift','Tide','Vapour'):
        a,idx=mesh(name+'Mesh')
        summary[name]={'vertices':len(a),'triangles':len(idx)}
        if name=='Tide':
            p=a[idx,:3]
            ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
            assert ar.min()>1e-6 and len(idx)==352*(111*2-1)
            radius=np.linalg.norm(a[:,[0,2]],axis=1)
            horizon=float(radius.max())
            assert horizon>(375 if allowOld else 1100)
            summary[name]['outerRing']=horizon
            if not allowOld:
                bounds=tideGap(a)
                assert bounds['gap']>15 and bounds['notch']>67 and .8<bounds['crest']<2.1,bounds
                summary[name]['passage']=bounds
        if name=='Vapour':
            for row in a[a[:,6]<0].reshape(-1,145,7):
                assert np.allclose(row[0,:3],row[-1,:3],atol=1e-6)
        if name=='Shower':
            active=a[a[:,6]>=0]
            counts=np.bincount(active[:,6].astype('i'))
            assert len(counts)==16 and (counts==42*4).all()
    (DEST/'runtime.json').write_text(json.dumps(summary,indent=2),'utf8')
    print(json.dumps(summary))
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--first-shell',action='store_true',help='Allow the initial 397 m ring of Light02')
    test(args.parse_args().first_shell)
