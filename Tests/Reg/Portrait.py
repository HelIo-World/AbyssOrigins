"""Numeric checks of the final packed portrait, including half precision
shape targets. No intermediate renders and no dependency on the editor."""
from Measure import *
def under(p,tris,h):
    a,b,c=(tris@h.T).transpose(1,0,2)
    p=p@h.T
    da=b-a;db=c-a
    D=da[:,0]*db[:,1]-da[:,1]*db[:,0]
    ok=np.abs(D)>1.e-7
    arr=[]
    for i in range(0,len(p),128):
        q=p[i:i+128,None,:]-a[None,:,:]
        u=(q[:,:,0]*db[:,1]-q[:,:,1]*db[:,0])/np.where(ok,D,1.)
        v=(q[:,:,1]*da[:,0]-q[:,:,0]*da[:,1])/np.where(ok,D,1.)
        dz=u*da[:,2]+v*db[:,2]-q[:,:,2]
        hit=(u>=0.)&(v>=0.)&(u+v<=1.)&(dz>.004)&ok
        arr.append(hit.any(1))
    return np.concatenate(arr)
def report(stem):
    v,b,f=read(stem)
    kind=v['uv'][:,2];target=b['morph'][:,3]
    p=v['p'].astype('d')*[1000.,1000.,-1000.]
    delta=b['morph'][:,:3].astype('d')*[1000.,1000.,-1000.]
    eye=(kind==31)
    uv=v['uv'][:,:2].astype('d')[eye]
    u=p[eye].copy()
    # Read the values used by the shipped shader. Any change to the
    # deformation must agree with the master measurements and UV channel.
    from pathlib import Path
    import re
    src=(Path(__file__).resolve().parents[2]/'Assets/Moss/Pose.hlsl').read_text()
    uv_rate=np.fromstring(re.search(r'a.tex.z-31\..*?float2\(([^)]+)\)',src).group(1),sep=',')*.001
    anatomy=np.array([1./(.821*19.96),-1./(.93*26.35)])
    centre=np.array([0.,1360.-334.6-.93*(270.57-368.)])
    dorsum=[]
    for side in (-1.,1.):
        x=u[:,0]*side/.821-78.23
        y=(1367.64-u[:,1])/.93-269.
        fit=(abs(x)<21.)&(abs(y)<24.)
        X=np.column_stack([np.ones_like(x),x,y,x*x,x*y,y*y])
        a=np.linalg.lstsq(X[fit],u[fit,2],rcond=None)[0]
        sag=-a[5]*20**2
        dorsum.append(float(sag))
        assert sag>.38,(stem,side,'Concave lens in profile',sag)
    assert np.all(target[eye]==1)
    frames=[]
    for k in (0.,.41,.79,1.):
        e=u+k*delta[eye]
        actual=uv+k*delta[eye,:2]*uv_rate
        expected=(e[:,:2]-centre-np.sign(e[:,:1])*[.821*(79.91-1.68),0.])*anatomy
        drift=np.max(abs(actual-expected))
        assert drift<.0021,(stem,'gaze',drift)
        frames.append(drift)
    ids=f[(kind[f[:,0]]==12)&(target[f[:,0]]==1)]
    assert len(ids)>0
    shut=p+delta
    points=shut[eye]
    coverage=[]
    for yaw,pitch in ((0.,0.),(38.,9.),(-38.,-9.),(62.,-11.),(-62.,11.)):
        a,g=np.deg2rad([yaw,pitch])
        h=np.array([[np.cos(a),0.,-np.sin(a)],[-np.sin(a)*np.sin(g),np.cos(g),-np.cos(a)*np.sin(g)],
                    [np.sin(a)*np.cos(g),np.sin(g),np.cos(g)*np.cos(a)]])
        mask=under(points,shut[ids],h)
        coverage.append(float(mask.mean()))
    # Bound change of the face contour as the mouth opens. Use the lowest
    # twenty millimetres of the contiguous face and the lateral cheek.
    head=(kind==32)&(target==2)
    q=p[head];d=delta[head]
    bottom=q[:,1].min();chin=float(np.abs((q+d)[:,1].min()-bottom))
    flank=float(np.max(np.linalg.norm(d[np.abs(q[:,0])>90],axis=1)))
    nose=float(np.max(np.linalg.norm(d[q[:,1]>1060],axis=1)))
    triangles=f[(kind[f]==32).all(1)&(target[f]==2).all(1)]
    # Movement away from the mouth must not cause the cheek or the chin to
    # double back. Include the transport path of the lips and the LODs.
    for phase in np.linspace(0.,1.,17):
        xyz=p[triangles]+phase*delta[triangles]
        cen=xyz.mean(1)
        inner=(np.abs(cen[:,0])<55.)&(cen[:,1]>1004.)&(cen[:,1]<1074.)&(cen[:,2]>91.)
        d=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])[:,2]
        assert d[inner].max()<.00012,(stem,round(phase,4),'inverted lip',d[inner].max())
    print(stem,'upper lash coverage',np.round(coverage,4).tolist(),'UV drift',round(max(frames),5),
          'chin',round(chin,5),'lateral',round(flank,4),'nose',round(nose,5),flush=True)
    return dict(central_sag_mm=dorsum,lash=coverage,drift=max(frames),chin=chin,flank=flank,nose=nose)
if __name__=='__main__':
    data={s:report(s) for s in ('TravelerReg','TravelerRegWalk','TravelerRegHill')}
    (OUT/'portrait.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    for result in data.values():
        assert result['chin']<.0001 and result['flank']<.001 and result['nose']<.001
        assert min(result['lash'])>.996
