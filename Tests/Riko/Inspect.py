"""Inspect the live C# palettes with the actual master, Blender background only."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Art'/'Riko'))
from Kit import *
import Rigging, Draft, Seams
from mathutils.bvhtree import BVHTree
src=Rigging.from_master()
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
def photos():
    model=Posed(src)
    def view(key,seconds,a,box=1440,centre=(0,673,0),w=328,h=604,ss=2):
        p=model.deform(sample(key,seconds))
        return Draft.take(p,a,box=box,centre=centre,w=w,h=h,ss=ss)
    def sequence(name,key,times,angles,cols,**kw):
        q=[view(key,t,a,**kw) for a in angles for t in times]
        Draft.sheet(name,q,cols)
    if '--breakaway' in sys.argv:
        seq=[]
        for k,a in [(19,0),(16,46),(33,101)]:
            seq+=[view('exits_078',2*k+t,a,w=364,h=541,box=1430,centre=(29,661,0)) for t in [-.017,.129,.229,.299,.451]]
        Draft.sheet('breakaway',seq,5)
        return
    sequence('wave','greet',[.0,.349,.548,.712,.889,1.328,1.746,2.175,3.185,3.418,3.524,3.86], [0],4,w=403,h=561)
    sequence('waveTurn','greet',[.47,.689,1.252,1.764],[-34,74,145],4,w=444,h=481,box=943,centre=(45,475,0))
    sequence('stride','walk',[1,1.131,1.251,1.391],[0,-63],4,w=361,h=586)
    sequence('sprint','run',[1,1.109,1.218,1.329],[-8,-84,139],4,w=383,h=552)
    sequence('climb','slope',[1.026,1.119,1.244,1.337],[31,91],4,w=372,h=564)
    sequence('six','idle',[1.423],[0,-39,-90,90,138,180],3,w=397,h=795)
    sequence('look','greet',[0,.341,1.318],[0,-39],3,w=482,h=432,box=401,centre=(3,173,0))
    q=[]
    for a in (0,-134):
        for key,t in [('idle',1.4),('greet',1.31),('walk',1.45),('run',1.33),('turn',2.71)]:
            q.append(view(key,t,a,w=191,h=282,box=1570,centre=(0,672,0)))
    Draft.sheet('distance',q,5)
    sequence('elbow','greet',[0,.608,1.9,3.4],[0,-81],4,w=386,h=418,box=421,centre=(165,478,15))
def groups():
    result={}
    def add(name,rule):
        sections=[];ids=[];tri=[];what=[];n=0
        for j,o in enumerate(src):
            if not rule(o):continue
            t=triangles(o['f'])
            if name.startswith('Hair'):t=t[o['p'][t,1].mean(1)>355]
            if not len(t):continue
            sections.append(o['packed'])
            ids.append(o['p'])
            tri.append(t+n)
            n+=len(o['p'])
            what.append(np.full(len(t),len(what)))
        objects=[o['name'] for o in src if rule(o) and (not name.startswith('Hair') or np.max(o['p'][:,1])>355)]
        ws,idx=np.unique(np.concatenate(sections),axis=0,return_inverse=True)
        result[name]=(np.concatenate(ids),np.concatenate(tri),np.concatenate(what),objects,ws,idx.ravel())
    def for_side(s):
        def tags(*n):return {arm_side(s,t) for t in n}
        k='R' if s<0 else 'L'
        add('Glove'+k, lambda o:o['bind'] in tags('Palm','Fingers','Thumb','Forearm'))
        add('Leg'+k,lambda o:o['bind'] in tags('Boot','Shin','Thigh','Stocking'))
        add('Hair'+k,lambda o:o['bind'] in tags('Tail'))
        add('Hand'+k,lambda o:o['bind'] in tags('Palm','Fingers','Thumb'))
        add('Sleeve'+k,lambda o:o['bind'] in tags('Sleeve'))
    for_side(-1);for_side(1)
    add('Chest',lambda o:o['bind'] in ('Jacket','Torso','Belt','Whistle','Pouch','Keeper'))
    add('Jacket',lambda o:o['bind']=='Jacket')
    add('Carry',lambda o:o['bind'] in ('Pouch','Keeper'))
    add('Head',lambda o:o['bind']=='Head')
    return result
def checks():
    defs=groups()
    def build(item,m):
        p,f,label,names,w,idx=item
        n=np.einsum('nijk,ni->njk',m[w[:,:4]],w[:,4:]/255.)[idx]
        q=np.einsum('nij,nj->ni',n[:,:,:3],p)+n[:,:,3]
        return (BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True),label,names,f,q)
    pairs=[('LegR','LegL')]
    for k in ('R','L'):
        for a,b in [('Glove','Chest'),('Glove','Hair'+k),('Glove','Leg'+k),
                    ('Hair','Chest'),('Hair','Leg'+k),('Hair','Sleeve'+k),('Leg','Jacket'),('Leg','Carry')]:
            pairs.append((a+k,b))
    plan={'idle':[0,1.35,2.462,5.77],'greet':[.245,.431,.527,.684,.828,1.031,1.325,1.753,2.865,3.307,3.509,3.794],
          'walk':[1+i*.053 for i in range(11)],'run':[1+i*.041 for i in range(11)],
          'slope':[1+i*.047 for i in range(9)],'bank':[1+i*.047 for i in range(9)],
          'turn':[1.26,1.35,1.43,1.51,1.79,2.21,2.49,2.615,2.716,2.813,2.91,3.16,3.54,4.91,5.34,5.59,6.15,6.179,6.254,6.418]}
    if '--fast' in sys.argv:
        plan={k:v[1::3] for k,v in plan.items()}
    details=[]
    for scene,times in plan.items():
        for t in times:
            matrix=palette(sample(scene,t))
            pts={};scan=pairs.copy()
            if scene=='greet':
                scan+=[('GloveL','Head'),('GloveL','SleeveL')]
            for a,b in scan:
                for name in (a,b):
                    if name not in pts:pts[name]=build(defs[name],matrix)
                test=Seams.check_groups(pts[a],pts[b],2)
                if test:details.append([scene,round(t,3),a,b,test])
        print(scene,len(times),len(details),flush=True)
        (PROOF/'crossings.json').write_text(json.dumps(details,ensure_ascii=False,indent=1),encoding='utf8')
    from collections import Counter
    print(Counter((a,b) for _,_,a,b,p in details))
if '--photos' in sys.argv:photos()
if '--checks' in sys.argv:checks()
