"""Static incident-light bake for the glade, in metres.

Each colour channel stores the constant and three first-order cosine-convolved
moments of the incoming radiance. A fourth plane carries sky visibility, clear
distance and directly illuminated areas for translucent leaves and the mist.
The directional blocker texture is in a sun-aligned shear, measured as Y metres.
All data comes from Vale. No camera or preview screenshot participates.
"""
from pathlib import Path
import sys,time,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Reach import *
L=norm(np.array([.3367,.9272,-.1642]))
ext=64.;border=np.array([-32.,-29.])
N=1536
start=np.array([-22.,-2.,-14.])
end=np.array([22.,20.,30.])
size=(80,40,80)
rays=80
def project(p):
    return p[...,::2]-p[...,1:2]*L[::2]/L[1]
def blocker(tree):
    x=(np.arange(N)+.5)*ext/N+border[0]+L[0]/L[1]*56.
    z=(np.arange(N)+.5)*ext/N+border[1]+L[2]/L[1]*56.
    sun=Vector(-L)
    trace=tree.ray_cast
    depart=time.perf_counter()
    assign=lambda x,z:trace(Vector((x,56.,z)),sun,76.)[3] or 81.
    y=np.fromiter((assign(u,v) for v in z for u in x),float,N*N).reshape(N,N)
    y=(56.-y*L[1]).astype('<f2')
    y.tofile(OUT/'Blocker.bytes')
    print('ORIGIN sun grid',N,'height',np.round(np.percentile(y,[1,50,99]),3),'seconds',round(time.perf_counter()-depart,1),flush=True)
    return y.astype('f')
def clarity(points,b):
    h=project(points)
    q=((h-border)*N/ext).astype(int).clip(0,N-1)
    x,z=q.T
    return (b[z,x]<points[:,1]+.174).astype('f')
def chroma(a):
    sw=a['rgba'][:,:3].astype('f')/255.
    paint=np.power(np.maximum(0.,sw),2.15)
    p=a['position']
    kind=a['paint'][:,2]
    # Treat wetted bed as a cool secondary source rather than dry land.
    d=kind==31
    water=np.where(d,soft(.0,-.19,a['data'][:,0].astype('f')),0)
    paint=mix(paint,[.091,.426,.471],water[:,None])
    return paint
def luminaries(a,b,solar):
    x=a['position']
    n=a['normal']
    sunny=clarity(x+.023*n,solar)
    first=chroma(a)
    # A low-order sky estimate at each bounce surface helps retain colour in shadow.
    cosine=np.maximum(.0,n@L)
    f=sunny*cosine
    contact=np.clip(a['data'][:,1],0.,1.).astype('f')
    ambient=(.095+.121*(n[:,1]+1.)*.5+.106*contact)*contact**.62
    radiance=first*(ambient[:,None]*[.64,.967,1.149]+f[:,None]*[1.55,1.404,1.066])
    energy=radiance[b].mean(1)
    glow=f[b].mean(1)
    return np.vstack([energy,[0.,0.,0.]]).astype('f'),np.r_[glow,0.].astype('f')
def grid():
    x,y,z=[np.linspace(b,e,k,endpoint=False)+(e-b)*.5/k for b,e,k in zip(start,end,size)]
    return np.stack(np.meshgrid(z,y,x,indexing='ij'),axis=-1)[...,::-1].copy().reshape(-1,3)
def incident(tree,x,solar,lamps,nrays=rays):
    t=time.perf_counter()
    n=len(x)
    pts=[Vector(p) for p in x]
    trace=tree.ray_cast
    field=np.zeros((n,4,4),'f')
    sources,beam=lamps
    limit=29.
    haze=np.array([.051,.149,.172])
    for j in range(nrays):
        z=1.-2.*(j+.5)/nrays
        q=j*2.39996323+.744
        r=sqrt(1.-z*z)
        d=np.array([cos(q)*r,z,sin(q)*r])
        radiance=np.array([.366,.604,.934])*(.45+.71*max(0,z))
        radiance*=soft(-.19,.16,z)
        moment=np.r_[1.,d*2.].astype('f')
        # Cosine projected first moment, including the factor 2 for L1.
        dv=Vector(d)
        def linecast():
            for p in pts:
                _,_,idx,dist=trace(p,dv,limit)
                if idx is None:yield (-1,limit)
                else:yield (idx,dist)
        hits=np.fromiter(linecast(),dtype=[('id','i4'),('dist','f4')],count=n)
        m=hits['id'];u=hits['dist']
        sky=m<0
        e=sources[m]
        v=mix(e,haze,.37*soft(3.52,limit,u[:,None]))
        v[sky]=radiance
        field[:,:3,:]+=v[:,:,None]*moment
        field[:,3,0]+=sky*max(0.,z)*4.
        field[:,3,1]+=soft(.0,4.2,u)
        field[:,3,2]+=beam[m]
        field[:,3,3]+=soft(.0,1.04,u)
        if j%10==9:print('ORIGIN probe rays',j+1,'of',nrays,'elapsed',round(time.perf_counter()-t,1),flush=True)
    return field/nrays
def filter_field(a):
    v=a.reshape((*size[::-1],4,4))
    # Slightly broaden within free space only, to avoid light leaks through thin walls.
    def smooth(u):
        w=np.ones(u.shape[:3],'f')
        r=u.copy()
        for i in range(3):
            for sign in (-1,1):
                h=np.roll(u,sign,axis=i)
                e=np.abs(u[:,:,:,3,3]-h[:,:,:,3,3])
                f=.269*np.exp(-e*7.8)
                sl=[slice(None)]*3
                sl[i]=0 if sign>0 else -1
                f[tuple(sl)]=0.
                r+=h*f[...,None,None]
                w+=f
        return r/w[...,None,None]
    return smooth(smooth(v))
def bake():
    a,b=binary()
    world=bvh(a,b)
    solar=blocker(world)
    landscape=luminaries(a,b,solar)
    x=grid()
    print('ORIGIN probe count',len(x),'gather',len(x)*rays,flush=True)
    field=filter_field(incident(world,x,solar,landscape))
    assert np.isfinite(field).all()
    tags=('Red','Green','Blue','Visibility')
    for i,tag in enumerate(tags):
        h=field[:,:,:,i,:]
        print('ORIGIN volume',tag,np.round(np.percentile(h[:,:,:,0],[10,50,90]),3))
        h.astype('<f2').tofile(OUT/('Sky'+tag+'.bytes'))
    p=np.array([[-1.25,1.39,-.05],[0.,.7,3.94],[-7.92,1.86,17.12],[13.45,5.2,17.36],[2.,3.,13.]])
    q=((p-start)*size/(end-start)).astype(int)
    for cell,location in zip(q,p):
        h=field[tuple(cell[::-1])]
        d=h[:3,0]+h[:3,2]
        print('ORIGIN sample',location,'sky',round(h[3,0],3),'upward energy',d.round(3),flush=True)
    report=dict(bounds=[start.tolist(),end.tolist()],mapBorder=border.tolist(),mapSize=ext,mapPixels=N,
                direction=L.tolist(),grid=size,probes=len(x),rays=rays,technique='Cosine-convolved RGB L0+L1, sky and first diffuse bounce',
                model=hashlib.sha256((OUT/'Vale.meshbin').read_bytes()).hexdigest())
    (D/'Skylight.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':bake()

