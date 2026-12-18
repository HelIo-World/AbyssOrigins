"""DCC entry point. Run with Blender in background and the --block/--proof/--install switch."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Kit import *
import Draft
import FormStudy as study
if '--block' in sys.argv:
    study.assemble()
    Draft.orthos(data,'silhouette',w=334,h=696,ss=2)
    subset=[o for o in data if o['group'] in (FACE,NECK)]
    Draft.orthos(subset,'volumes',angles=(0,-38,-90),box=390,centre=(0,198,0),w=354,h=380,ss=2,clay=True,ink=.05)
    print(len(data),sum(len(triangles(o['f'])) for o in data))

if '--head' in sys.argv:
    import Skull
    Skull.make()
    b=[o for o in data if o['group']!=GLASS]
    Draft.orthos(b,'naked',angles=(0,-37,-90),box=367,centre=(0,184,0),w=416,h=455,ss=2,clay=True,ink=0.)
    seq=[Draft.take(data,a,box=348,centre=(0,211,0),w=482,h=455,ss=2,blink=blink,mouth=mouth) for blink,mouth in [(0,1),(.46,.38),(1,0)] for a in [0,-35,-68]]
    Draft.sheet('expression',seq,3)

def portrait():
    import Skull, Helmet, Tresses
    before=len(data)
    Skull.make();Helmet.make();Tresses.make()
    # Bind-space widths from the standing and two-character sheets.
    # The knot falls on its own pivot at 90 mm, so the tail is left alone.
    for obj in data[before:]:
        if obj.get('bind')!='Head':continue
        # Fit the brim over the temples, with a little more air above
        # the brows. The two braid roots remain seated under the nape.
        group=obj['group']
        if group in (CROWN,LAMP):
            stretch=np.asarray([.962,.98,.931])
            shift=np.asarray([0.,-.64,-2.6])
        elif group==FRINGE:
            stretch=np.asarray([.978,1.017,.972])
            shift=np.asarray([0.,-5.7,-.5])
        else:
            stretch=np.asarray([.973,1.041,.963])
            shift=np.asarray([0.,-12.,-.18])
        for key in ('p','shape'):
            if obj.get(key) is not None:obj[key][:]=obj[key]*stretch+shift
        if obj.get('n') is not None:obj['n']=norm(obj['n']/stretch)
        if group==FRINGE:
            # The front, the side locks and their linework all return
            # *under* the shell. Fit in lamp space before the braid bends.
            pt=obj['p']
            x,y,z=((pt-[0.,-.64,-2.6])/[.962,.98,.931]).T
            a=.49
            h=(y-209.)*cos(a)+(z+8.)*sin(a)
            q=-(y-209.)*sin(a)+(z+8.)*cos(a)
            rx,rz=Helmet.radii(h)
            dist=np.hypot(x/rx,q/rz)
            limit=.934-.027*soft(-122,-169,h)
            f=1.-soft(23.,-3.,h)*np.maximum(0.,1.-limit/np.maximum(.0001,dist))
            pt[:]=Helmet.shell(x*f,h,q*f)*[.962,.98,.931]+[0.,-.64,-2.6]
def facial(name):
    source=[o for o in data if o['group']!=TAIL]
    seq=[Draft.take(source,a,box=422,centre=(0,174,0),w=497,h=489,ss=2,blink=blink,mouth=mouth) for (a,blink,mouth) in [(0,0,1),(-38,0,.65),(-90,0,1),(37,0,0),(90,.54,.29),(180,0,1)]]
    Draft.sheet(name,seq,3)
if '--visor' in sys.argv:
    portrait();facial('crown')
    study.torso();study.limbs()
    Draft.orthos(data,'proportion',w=324,h=692,ss=2)
    print(len(data),sum(len(triangles(o['f'])) for o in data))

if '--coat' in sys.argv:
    import Coat
    portrait();Coat.make()
    study.limbs()
    Draft.orthos(data,'coat',angles=(0,-37,-90,42,90,180),box=567,centre=(0,550,0),w=495,h=506,ss=2)
    print(len(data),sum(len(triangles(o['f'])) for o in data))

if '--hips' in sys.argv:
    import Coat,Boots,Satchel
    Coat.make();Boots.make();Satchel.make()
    Draft.orthos(data,'boots',angles=(0,-32,-91,35,92,161),box=746,centre=(0,1008,0),w=424,h=692,ss=2)
    print(len(data),sum(len(triangles(o['f'])) for o in data))

def assemble():
    import Coat,Boots,Satchel,Gloves
    portrait();Coat.make();Boots.make();Satchel.make();Gloves.make()
    print('Riko assembly',len(data),sum(len(triangles(o['f'])) for o in data),sum(len(o['p']) for o in data),flush=True)
    for obj in data:
        assert 'bind' in obj,obj['name']
if '--proof' in sys.argv:
    assemble()
    Draft.orthos(data,'wardrobe',w=404,h=818,ss=2)
    Draft.orthos(data,'arms',angles=(0,-32,-95,31,86,155),box=548,centre=(0,612,0),w=536,h=475,ss=2)
    facial('studies')

if '--seam' in sys.argv:
    import Seams
    assemble();Seams.static(data)

if '--install' in sys.argv or '--from-master' in sys.argv:
    import Publish
    import Rigging as rig
    if '--install' in sys.argv:
        assemble()
        master=Publish.make(data)
    else:
        master=rig.from_master()
    info=Publish.publish(master)
    print('Rig',len(info['bones']),'lids',info['blink'],'smile',info['smile'],flush=True)
    if '--inspect' in sys.argv:
        Draft.orthos(master,'rigged',w=328,h=677,ss=2)
