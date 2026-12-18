"""Water split by channels at the spillway. All ribbons and particles are
local metre-scale geometry, without billboard planes or camera constraints."""
from Geo import *
from Basin import WET
def streamlets():
    rng=np.random.default_rng(6506)
    for j in range(16):
        # Depart from the rock in free fall. The thin outside jets fan outward.
        orientation=-1. if j%2 else 1.
        a=rng.uniform(.093,.929)*orientation if j<10 else rng.uniform(.954,1.142)*orientation
        x=-10.714+a
        phase=rng.uniform(.0,6.284)
        thick=rng.uniform(.022,.115) if j<10 else rng.uniform(.025,.059)
        velocity=rng.uniform(1.119,1.721)
        release=6.077-.047*abs(a)
        drift=rng.uniform(-.153,.054) if j<10 else rng.uniform(.014,.215)
        h=np.linspace(0.,1.098,31)[:,None]
        u=np.array([-.999,-.52,.0,.52,.999])[None,:]
        f=thick*(1.11-.37*np.sin(3.2*h)+.111*np.sin(23.3*h+phase))
        X=x+drift*h*orientation+u*f+.028*np.sin(h*8.18+phase)
        Y=release-.277*h-4.905*h*h+.024*u
        Z=21.63-velocity*h+.178*a*a+.041*np.cos(h*6.62+phase)+u*u*f*.41
        st=np.stack(np.broadcast_arrays((u+1.)*.5,h),-1)
        aux=np.stack(np.broadcast_arrays(a*1.37+u*thick,h*0.+phase),-1)
        sheet('Pour • accent %02d'%j,point(X,Y,Z),'bce5df',45,WET,st=st,aux=aux)
def crown():
    rng=np.random.default_rng(7734)
    for j in range(24):
        # Only part of each rim breaks. The shape grows from the strike line.
        a=rng.uniform(.0,2*pi)
        span=rng.uniform(.112,.551)
        v=np.linspace(-1.,1.,19)[None,:]
        radial=a+v*span
        u=np.linspace(.0,1.,12)[:,None]
        h=rng.uniform(.14,.46)
        r=rng.uniform(.423,.808)
        ripple=.7+.27*np.sin(v*7.81+j)+.22*np.cos(v*4.35+j)
        radius=r*(1.+1.122*u)+.061*np.sin(v*3.+j)
        Y=.131+h*(.09+2.644*u-2.358*u*u)*ripple*(1.-v**2)
        X=-10.73+np.sin(radial)*radius*1.33
        Z=20.43+.83*radius*np.cos(radial)
        st=np.stack(np.broadcast_arrays((v+1.)*.5,u),-1)
        aux=np.stack(np.broadcast_arrays(radial,u*0.+h),-1)
        sheet('Curling foam %02d'%j,point(X,Y,Z),'98d2ce',46,WET,st=st,aux=aux)
def pearls():
    # Tapered droplets, instanced as one transparent pass. a.tex encodes
    # normalized lifetime shift and launch direction; ao holds two velocities.
    rng=np.random.default_rng(5521)
    for kind,N in [(48,136),(49,358)]:
        phases=np.arange(N)/N
        rot=rng.uniform(0.,2*pi,N)
        if kind==49:
            x=rng.uniform(-11.66,-9.65,N)
            z=rng.uniform(20.124,20.815,N)
            y=np.full(N,.143)
            dy=rng.uniform(1.87,4.78,N)
            speed=rng.uniform(.557,2.1,N)
        else:
            x=rng.uniform(-11.82,-9.537,N)
            z=21.58+.183*(x+10.7)**2
            y=np.full(N,6.057)
            dy=rng.uniform(-.66,-.216,N)
            speed=rng.uniform(1.6,1.95,N)
        pts=point(x,y,z)
        size=rng.uniform(.0027,.0116,N)
        length=size*rng.uniform(1.032,1.893,N)*(1.54 if kind==48 else .83)
        shape=point(size,length,.88*size)
        # Round silhouettes and a narrow upper pole. Keep all deformation
        # attributes equal around a drop, including the actual two end vertices.
        rings=7
        directions=[[0.,1.,0.]]
        faces=[]
        for j,lat in enumerate((.616,0.,-.666)):
            for a in range(rings):
                theta=2*pi*a/rings
                width=sqrt(1.-lat*lat)*(1.-lat*.228)
                directions.append([width*cos(theta),lat,width*sin(theta)])
                p=1+j*rings+a
                q=1+j*rings+(a+1)%rings
                if j==0:faces.append([0,q,p])
                else:faces.extend([[p-rings,q-rings,p],[q-rings,q,p]])
                if j==2:faces.append([1+3*rings,p,q])
        directions=np.array(directions+[[0.,-1.,0.]])
        n=len(directions)
        V=pts[:,None]+shape[:,None]*directions
        F=np.array(faces)[None]+n*np.arange(N)[:,None,None]
        uv=np.stack([phases,rot],-1).repeat(n,axis=0)
        aux=np.stack([dy,speed],-1).repeat(n,axis=0)
        addmesh('Pearls • '+str(kind),V.reshape(-1,3),F.reshape(-1,3),'ddfff9',kind,WET,st=uv,aux=aux)
def make():
    streamlets()
    crown()
    pearls()
