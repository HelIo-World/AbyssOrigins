"""Private offscreen tailoring studies on the current authored source. No opening or saving the character master."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
stage=Path(__file__).resolve().parent
root=stage.parents[2]
sys.path.insert(0,str(root/'Art/Riko'))
from Kit import *
import Draft, Create
sys.path.insert(0,str(stage))
import Rigging
PROOF=Draft.PROOF=root/'Proof/Riko/Couture'
PROOF.mkdir(exist_ok=True)
if '--pins' in sys.argv:
    with open(PROOF/'bind.bin','wb') as out:
        for b in Rigging.chain():out.write(struct.pack('<i3f',b['parent'],*b['at']))
    print('Pins generated.')
    sys.exit(0)
prefix=sys.argv[sys.argv.index('--')+1]
print('Study',prefix,flush=True)
Create.assemble()
Rigging.draft(data)
src=data
tapes={}
def clip(name):
    if name not in tapes:
        tapes[name]=np.fromfile(PROOF/(name+'.pose'),'<f4').reshape(-1,12+41*12)
    return tapes[name]
def sample(name,t):
    seq=clip(name)
    if name.startswith("exits"):return seq[np.argmin(abs(seq[:,0]-t))]
    f=seq[min(len(seq)-1,int(round(t*60)))]
    return f
def palette(f):
    m=f[12:].reshape(-1,3,4).copy()
    sign=np.array([1,-1,-1])
    m[:,:,:3]*=sign[None,None,:]*sign[None,:,None]
    m[:,:,3]*=sign*1000
    m[:,:,3]-=m[:,:,1]*1350.
    m[:,1,3]+=1350.
    return m

class Posed:
    def __init__(self,src):
        ordered=sorted(src,key=lambda o:o['kind']==29)
        self.p,self.f=Draft.source_arrays(ordered,mouth=0.)
        w=np.concatenate([o['packed'] for o in ordered])
        self.skin,self.back=np.unique(w,axis=0,return_inverse=True)
        self.back=self.back.ravel()
        self.mx=np.concatenate([np.full(len(o['p']),o.get('channel',0)) for o in ordered])
        self.delta=np.concatenate([o.get('shape',o['p'])-o['p'] for o in ordered])
    def deform(self,f):
        w=self.skin
        m=np.einsum('nijk,ni->njk',palette(f)[w[:,:4]],w[:,4:]/255.)[self.back]
        p=self.p.copy()
        delta=self.delta*np.array([0,f[8],f[9]])[self.mx,None]
        p[:,:3]=np.einsum('nij,nj->ni',m[:,:,:3],p[:,:3]+delta)+m[:,:,3]
        p[:,3:6]=norm(np.einsum('nij,nj->ni',m[:,:,:3],p[:,3:6]))
        ids=p[:,13]==21
        p[ids,9:11]+=delta[ids,:2]/[28,32]-f[10:12]
        return p,self.f

model=Posed(src)
def view(key,seconds,a,box=1424,centre=(0,670,0),w=312,h=614,ss=2,**kwargs):
    p=model.deform(sample(key,seconds))
    return Draft.take(p,a,box=box,centre=centre,w=w,h=h,ss=ss,**kwargs)
def sheet(name,items,cols,**kw):
    Draft.sheet(prefix+'-'+name,[view(key,t,a,**kw) for key,t,a in items],cols)
def seq(name,key,times,angles,cols,**kw):
    sheet(name,[(key,t,a) for a in angles for t in times],cols,**kw)
if '--six' in sys.argv:seq('six','idle',[1.423],[0,-38,-90,90,143,180],3)
if '--suit' in sys.argv:seq('suit','idle',[1.423],[0,-38,-90,33,140,180],3,w=455,h=464,box=608,centre=(0,575,0))
if '--wave' in sys.argv:seq('wave','greet',[0,.44,.596,.8,1.31,2.02,3.383,3.511],[0],4,w=322,h=417,box=985,centre=(34,462,0))
if '--wrist' in sys.argv:seq('wrist','greet',[0,.45,.66,1.36],[0,75,157],4,w=365,h=364,box=438,centre=(120,478,0))
if '--limbs' in sys.argv:
    sheet('limbs',[(key,t,a) for key,tt in [('walk',[1.,1.14,1.29]),('run',[1.,1.15,1.3])] for a in [0,-76] for t in tt],3,w=333,h=486)
if '--idle' in sys.argv:
    sheet('idle',[('idle',t,a) for a in [0,41] for t in [0,1.4,2.7,4.95]],4,w=339,h=642)
if '--clay' in sys.argv:
    seq('clay','greet',[.0,.736,1.65],[31,133],3,w=455,h=449,centre=(112,443,0),box=385,clay=True,ink=.05)
if '--paw' in sys.argv:
    seq('paw','idle',[1.47],[0,-50,88,165],2,w=380,h=429,centre=(208,710,22),box=354)
if '--lint' in sys.argv:
    from mathutils.bvhtree import BVHTree
    for obj in src:
        f=triangles(obj['f'])
        a,b,c=np.swapaxes(obj['p'][f],0,1)
        area=np.linalg.norm(np.cross(a-b,b-c),axis=1)
        assert np.isfinite(area).all(),obj['name']
        if area.min()<1.e-8:print('degenerate',obj['name'],np.sum(area<1.e-8))

if '--mesh' in sys.argv:
    import Publish
    Publish.APP=Publish.PROOF=F.OUT=PROOF
    clean=[o for o in src if o['kind']!=29]
    for lod,level in enumerate(('','Walk','Hill')):
        if lod and '--lod' not in sys.argv:break
        pieces=clean if not lod else Publish.lower(clean,lod)
        Publish.save_level('TravelerRiko'+level,pieces)
    Publish.save_level('TravelerRikoLens',[o for o in src if o['kind']==29])
    print('Study meshes',PROOF)
