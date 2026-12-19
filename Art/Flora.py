"""Build the independently sculpted herbarium and a compact placement list."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Geo import *
from Reach import binary,bvh,Vector
import Basin,Herbs
def seeds(pts,normal,sizes,tones,spin,gust):
    n=len(pts)
    result=np.empty((n,12),dtype='<f4')
    result[:,:3]=pts;result[:,3]=sizes
    result[:,4:7]=normal;result[:,7]=spin
    result[:,8:11]=tones;result[:,11]=gust
    assert np.isfinite(result).all()
    return result
def write(name,poses):
    poses=np.ascontiguousarray(poses,dtype='<f4')
    poses.tofile(OUT/(name+'.bytes'))
    print('ORIGIN planted',name,len(poses),flush=True)
def beds():
    a,b=binary()
    ledger=json.loads((D/'Vale-sets.json').read_text())
    bed=bvh(a,b[:ledger[0][0]])
    down=Vector([0.,-1.,0.])
    def scatter(per,rng,phase=0):
        # Jittered micro-cells, then a broader irregular distribution of flowering runs.
        kx,kz=int(35.*sqrt(per)),int(36.*sqrt(per))
        z,x=np.mgrid[:kz,:kx]
        x=(x.ravel()+rng.uniform(-.44,.44,kx*kz))/kx*35-17.17
        z=(z.ravel()+rng.uniform(-.44,.44,kx*kz))/kz*36-12.45
        d,h=Basin.creeks(x,z)
        gap=Basin.pathdistance(x,z)
        far=soft(23.,13.,z)*soft(17.,10.,abs(x))+soft(15.,8.,abs(z))*soft(18.,13.,abs(x))
        ok=(d>-.08)&(((abs(x+6.59)/1.304)**3.1+(abs(z-4.924)/.611)**3.1)>1.0)&(gap>.77)&(rng.uniform(0,1,len(x))<np.clip(far+.13,.09,1.))
        chamber=(np.abs(.952*(x-13.45)-.307*(z-16.316))<1.34)&(z>15.436)&(z<18.7)
        ok&=~chamber
        if phase==1:
            m=.368*field(x,z,.436,19)+.258*field(x,z,1.873,4)+.162*field(x,z,.171,17)
            m+=.271*np.sin(x*1.88+z*2.71+.503*np.cos(z*3.16)+1.2*field(x,z,.841,4))
            m-=.191*gaussian(x,z,.29,2.17,1.47,5.35)
            m+=.227*gaussian(x,z,4.19,4.671,3.98,4.5)+.143*gaussian(x,z,-1.5,-.29,5.,2.44)
            m+=.137*gaussian(x,z,-4.87,4.31,3.31,4.28)
            fill=(.036+.924*soft(-.384,.413,m))*soft(-.02,.326,d)
            ok=ok&(rng.random(len(x))<fill)&(rad(x+1.25,z+.05)>.32)
        if phase==2:
            m=.039+.75*soft(.85,.0,d)+.471*soft(.32,.74,field(x,z,.55,7))
            ok=ok&(rng.random(len(x))<m)&(rad(x+1.25,z+.39)>1.23)
        x=x[ok];z=z[ok]
        # Intersect the actual tessellation to keep the roots planted on steep banks.
        hits=[bed.ray_cast(Vector([px,25.,pz]),down,40.) for px,pz in zip(x,z)]
        positions=np.array([h[0] for h in hits])
        normals=np.array([h[1] for h in hits])
        idx=normals[:,1]>(.51 if phase!=1 else .724)
        positions=positions[idx];normals=normals[idx]
        colorfield=field(positions[:,0],positions[:,2],.391,7)
        norms=norm(mix(normals,Yup,.774 if phase==1 else .52))
        tint=rng.uniform(.844,1.17,len(norms))+.221*colorfield
        rgb=point(tint*1.0,tint*.51+.48,tint*.5+.49)
        if phase==1:rgb=point(.981+.029*tint,.972+.035*tint,1.+.04*colorfield)
        scale=rng.uniform(.682,1.206,len(norms))*(.945+.14*field(positions[:,0],positions[:,2],.773,27))
        scale*=mix(.692,1.0,soft(.238,.718,rad(positions[:,0]+1.25,positions[:,2]+.05)))
        if phase==0:
            g=field(positions[:,0],positions[:,2],2.11,7)
            r=np.sqrt((positions[:,0]+1.25)**2+((positions[:,2]+.09)*.566)**2)
            scale*=mix(.324,.722+.116*g,soft(.136,1.424,r))
            rgb*=np.array([.839,.998,1.14])
        if phase==1:
            scale*=1.138
        positions[:,1]-=.003
        return seeds(positions,norms,scale,rgb,rng.random(len(norms))*2*pi,rng.uniform(.744,1.34,len(norms)))
    r=np.random.default_rng(71354)
    grass=scatter(142,r)
    cl=r.random(len(grass))<.74
    write('Fescue',grass[cl]);write('Spike',grass[~cl])
    flowers=scatter(77,r,1)
    # Raised bed around the stone. The stems come from the ground, including the far side.
    l=r.random(294)*2.*pi
    a=(np.sign(np.sin(l))*abs(np.sin(l))**.653)*r.uniform(1.32,1.73,len(l))-6.59
    z=(np.sign(np.cos(l))*abs(np.cos(l))**.641)*r.uniform(.631,.961,len(l))+4.924
    p=Basin.landpoint(a,z,-.02)
    group=seeds(p,np.tile(Yup,(len(l),1)),r.uniform(.713,1.04,len(l)),np.ones((len(l),3)),r.random(len(l))*2*pi,r.uniform(.79,1.2,len(l)))
    flowers=np.concatenate([flowers,group])
    import Drift
    c=r.choice(3,len(flowers),p=(.536,.215,.249))
    for i,n in enumerate(('Eden','Bold','Lilac')):write(n,Drift.ecology(flowers[c==i]))
    write('Bay',Drift.shore(scatter(2.26,r,2)))
    n=630
    air=r.uniform((-14.,.41,-8.),(15.,11.41,22.42),size=(n,3))
    near=(air[:,2]<-2.77)&(np.abs(air[:,0])<1.82)
    air[near,0]+=5.641
    write('Calm',seeds(air,norm(r.normal(size=(n,3))),r.uniform(.444,1.152,n),np.ones((n,3)),r.uniform(0,6.28,n),r.uniform(.67,1.19,n)))
def grow():
    if '--placement-only' not in sys.argv:
        manifest=Herbs.templates()
        shapes=[]
        for name,k,end in manifest:shapes.append(export(name,data[k:end]))
        (D/'Herbarium.json').write_text(json.dumps(shapes,indent=2),encoding='utf8')
        if '--nosave' not in sys.argv:save('Herbarium',data)
    if '--templates-only' not in sys.argv:
        if '--epiphytes' not in sys.argv:beds()
        if '--ground-only' in sys.argv:return
        import Frost
        Frost.anchors(Frost.scatter(write,seeds))
if __name__=='__main__':grow()

