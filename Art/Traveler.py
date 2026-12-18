"""A single editable sculpture for the production-look study.
Drawn from the front costume plate, its eye crop, and the brook rear view.
The default sculpt faces Blender -Y. All surfaces and knots are local."""
import sys,os,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Form import *
draft='--block' in sys.argv
SKIN='e0c9aa';PAW='dfcbae';BEARD='eee9d9';HAIR='f3f1ed';PINK='d49fae'
FACE='01 • Face';EARS='02 • Tall ears';HELM='03 • Crown';HA='04 • Locks'
FRONT='05 • Torso';BACK='06 • Pelt';CAPE='07 • Mantle';WAIST='08 • Sash'
LEGS='09 • Breeches';ACC='10 • Pendants';MOUTH='11 • Smile';EYES='12 • Eyes'
face=[
(312,4,-11,4,0,.92),(319,48,-11,51,0,.95),(338,82,-10,81,0,1.),
(366,101,-8,102,0,1.),(394,106,-6,113,0,.94),
(418,104,-2,115,0,.858),(439,101,2,113,0,.817),(457,99,8,109,0,.806),
(474,96,15,102,0,.80),(486,91,20,95,0,.795),(497,82,26,85,0,.817),
(506,69,33,74,0,.856),(515,52,39,61,0,.919),(521,36,44,46,0,.954),
(525,19,49,29,0,.977),(526.7,.16,51,.1,0,1.)]
fine=spline(face,6)
def muzzle(x,y):
    return 4.65*np.exp(-(x/13.3)**2-((y-460)/9.7)**2)+1.94*np.exp(-(x/29.)**2-((y-488)/19.)**2)
def depth(x,y):
    X,Z,D,e=[np.interp(y,fine[:,0],fine[:,i]) for i in (1,2,3,5)]
    k=np.abs(x)/np.maximum(.01,X)
    return Z+D*np.maximum(.0002,1.-k**(2./e))**(.5*e)+muzzle(x,y)
def facefn(p,a,v):
    p[:,:,2]+=muzzle(p[:,:,0],p[:,:,1])*np.maximum(0.,np.cos(a))
    return p
def facepaint(c,p,a,v):
    x,y,z=p.transpose(2,0,1)
    v=1.-.073*soft(18,-24,z)-.045*soft(385,348,y)
    return color(c,v)  # Cheek warmth belongs to expressions only.
def basehead():
    if not draft:
        import Visage
        Visage.make(fine,depth,SKIN,facepaint)
    else:loft('Cheek • muzzle • chin',face,SKIN,1,.82,FACE,seg=72,k=6,fn=facefn,paint=facepaint)
    loft('Neck • inset',[(463,41,-9,47),(507,42,-5,45),(525,38,-7,44),(545,48,-5,50),(561,61,-6,54)],'d6bd9c',2,.53,FACE,k=3)
def earpair():
    left=[(-96,338,-52,24,23),(-105,306,-44,39,32),(-119,256,-38,45,37),(-141,206,-41,42,32),(-163,146,-45,35,27),(-178,102,-54,25.2,18.8),(-188,73,-64,14,10),(-195,54,-73,5.3,5),(-196,47,-76,.12,.12)]
    right=[(89,327,-38,26,19),(88,292,-35,41,32),(79,241,-43,45,34),(71,180,-54,44,35),(65,120,-63,40,32),(59,72,-77,28,23),(52,39,-87,17.6,14),(46,18,-92,6.8,6),(43,10,-95,.1,.1)]
    for side,r in [(-1,left),(1,right)]:
        def gap(a,t):
            # The ears turn slightly away from each other. The fold is integrated into each section.
            angle=-side*(.813+.177*t)
            delta=np.cos(a-angle)
            width=.344*np.sin(np.pi*np.clip((t-.04)/.846,.0,1))**.68
            s=1-np.cos(width)
            q=1-delta
            return soft(s+.008,np.maximum(.0,s-.021),q)*soft(.085,.185,t)*soft(.917,.804,t)
        def fn(p,a,t):
            g=gap(a,t)
            p[:,:,2]-=g*1.46;p[:,:,0]-=g*side*1.43
            return p
        def paint(c,p,a,t):
            g=gap(a,t)
            fade=.938+.062*soft(.086,.283,t)
            tint=np.array([239,212,214])+np.cos(a*3.)[...,None]*[5,1,3]
            rim=np.clip(np.abs(g-.49)*(-1.9)+.826,0.,1.)
            return ((1-g[...,None])*c+g[...,None]*tint)*fade[...,None]-rim[...,None]*[15.,16.,13.]
        main=sweep('Long ear '+str(side),r,'dfd0b1',3,.88,EARS,seg=42,k=6,fn=fn,paint=paint)
        p=main['p'].reshape(-1,42,3)
        n=normalise(main).reshape(-1,42,3)
        for idx in [0,1]:
            profile=[]
            for j in range(9,40):
                a=(j/(len(p)-1.))
                angle=-side*(.813+.177*a)
                width=.344*sin(pi*max(0.,min(1.,(a-.04)/.846)))**.68
                k=(angle+side*(idx*2-1)*width)*42./(2*pi)
                l=int(np.floor(k));f=k-l
                pt=mix(p[j,l]+.39*n[j,l],p[j,l+1]+.39*n[j,l+1],f)
                profile.append((*pt,.12+.397*sin(pi*(j-9)/30)))
            wire('Ear • fold',profile,'856d59' if idx==0 else 'b48d82',group=EARS,k=1,seg=5)
        for j in [7,9,12,17,21,26]:
            v=np.argmax(p[j,:,0]*side)
            pt=p[j,v];normal=n[j,v]
            drift=1.+.53*sin(4*j)
            tips=[(*(pt+normal*d+[side*.255*-s,s,0.]),w,w*.59) for d,s,w in
                    [(-6.,8.,.75),(-1.3,2.,3.1),(1.2*drift,-8.,1.9),(1.7*drift,-15.,.04)]]
            sweep('Ear • fine hairs',tips,'e4d3b7',3,.31,EARS,k=2,seg=8)
    # The short side lobes sit behind the cheek locks, below the rim.
    fin=[(72,450,1,14,19),(106,456,0,26,26),(143,454,1,21,23),(174,440,3,11.75,14),(189,424,6,3.7,5.5),(191,419,6,.06,.06)]
    mirror(sweep('Short ear • R',fin,'423d3a',4,.96,EARS,seg=22,k=4))
def capsection(a,t):
    # Angular front gable and a curved back. The brim widens as it turns behind the ear.
    sn=np.sin(a);cs=np.cos(a);q=np.abs(sn);front=soft(-.38,.38,cs)
    peak=193.8+q*44.+7*(1.-cs)
    # section radii, depth and the changing lower edge
    knots=[0,.13,.32,.56,.69,.78,.88,.96,1]
    def ip(vec):return np.interp(t,knots,vec)
    radius=ip([.3,43,60,76,109,137,146,164,169])
    z=ip([.4,51,89,111,124,131,135,142,142])
    x=sn*radius
    d=cs*z-10
    upper=peak+ip([0,7,29,53,92,113,135,176,193])
    top=peak-(1.-ip([0.,.77,1,1,1,1,1,1,1]))*q*44.
    upper+=top-peak
    bill=263.+114.*q**1.12+11*np.sin(q*pi)**2
    back=335.+51.*q**1.31
    y=mix(upper,mix(back,bill,front),soft(.44,.845,t))
    y+=31.*soft(.86,1.,t)*(1.-.42*q)
    d+=front*(1-q**3)*soft(.69,.95,t)*21.
    return np.stack((x,y+0*x,d),axis=-1)
def brim(u,t):
    x=u*(160.+14.*t)
    q=np.abs(u)
    y=263.7+t*55.7+(119.-16.*t)*q**1.09+12.5*q**4-23.*q**9
    d=(151.5+8.*t)*np.sqrt(np.clip(1.-.905*q**2,0,1))-7.5*q*q+3.*np.sin(pi*t)
    return np.stack((x,y,d),axis=-1)
def cap():
    if not draft:
        import Crest
        Crest.make();return
    a=np.arange(96)[None,:]*(2*pi/96)
    t=np.linspace(0,1,31)[:,None]
    hat=capsection(a,t)
    grid('Gabled shell',hat,'a6c2c4',6,.89,HELM,loop=True)
    # Red curling projections over the flattened black sides.
    blade=[(96,321,44,8,8),(113,329,48,17,23),(134,343,51,19,25),(155,348,44,17,23),(166,343,39,14,16),(168,339,36,.3,.3)]
    mirror(sweep('Red fin • R',blade,'984339',7,.86,HELM,seg=24,k=4,power=.56))
    mirror(egg('Lacquer strap',(126,368,78),(40,19,32),'484954',7,.68,HELM,tilt=.47))
    for i in range(2):
        mirror(egg('Opal socket',(99+18*i,353+15*i,117-18*i),(13,8,5),'44364e',7,.68,HELM,tilt=.69))
        mirror(egg('Blue jewel',(99+18*i,353+15*i,121-18*i),(10.8,6.1,3.9),'8b7fc0',10,.27,HELM,tilt=.69))
    u=np.linspace(-1,1,75)[None,:];t=np.linspace(0.,1.,11)[:,None]
    crest=brim(u,t)
    grid('Front • rose band',crest,'c18881',5,.01,HELM)
    def edge(at,r,c,label,dz=0.,ink=.31):
        p=brim(u,np.asarray([[at]]))[0]
        p[:,2]+=dz
        return sweep(label,[(*j,r,r) for j in p],c,6,ink,HELM,k=1,seg=10)
    edge(.013,5.,'a8cbca','Crown • pale piping',-4.1)
    edge(.064,3.0,'903d34','Crown • turned edge',1.1)
    edge(.83,8.1,'e0aaa7','Crown • lip',.8,.48)
    edge(1.0,3.6,'a47472','Crown • underside',-2.1,.6)
def locks():
    if not draft:
        import Ivory
        Ivory.make(depth);return
    # A shaped scalp and separate lengths down to the bronze ferrules.
    loft('Bob',[(297,39,-11,57),(318,81,-16,90),(348,104,-15,114),(391,118,-31,122),(429,116,-46,112),(476,103,-59,100),(504,77,-61,64),(517,19,-64,34)],HAIR,8,.52,HA)
    bang=[(91,383,84,14,17),(103,433,86,10,12),(104,483,84,10,12),(114,546,97,12,13),(137,616,117,14,12),(177,707,153,14,12),(219,793,166,10.7,10),(249,865,176,9,9),(262,919,167,5,6)]
    mirror(sweep('Temple • long fall',bang,HAIR,8,.68,HA,seg=18,k=5))
    for k in range(-5,6):
        x=k*18
        y=422+(k%3)*2.-.0015*x*x
        tip=x+(-6 if k>1 else 5)
        z=depth(tip,y)+6
        sweep('Fringe %d'%k,[(x*.85,309,98,12,14),(x,350,111-abs(x)*.19,16,12),(x,390,z+3,14,10),(tip-3,408,z+4,8,6),(tip,y,z,.18,.18)],HAIR,8,.58,HA,k=3)
    rim=[(262,908,170,4.6),(279,919,176,5),(280,946,180,5),(269,971,181,5),(250,983,180,5),(239,970,179,5),(243,942,178,5),(249,918,174,5)]
    mirror(sweep('Pendant • outline',rim,'dec858',10,.69,ACC,closed=True,seg=10,k=1))
def expression():
    if not draft:return
    def ellipse(x,y,w,h,c,k,name,d=1.3):
        a=np.linspace(-pi/2,pi/2,13)[:,None];b=np.linspace(-1,1,16)[None,:]
        X=x+w*np.cos(a)*b;Y=y+h*np.sin(a)+b*0
        return grid(name,np.stack((X,Y,depth(X,Y)+d),axis=2),c,k,0,EYES)
    for s in (-1,1):
        x=s*61
        ellipse(x,439,25,18.4,'f8f7ee',11,'White')
        ellipse(x-s*4,437.5,17.3,17.8,'66712d',11,'Iris',2.1)
        ellipse(x-s*4,437.5,7.1,3.4,'603c2c',12,'Pupil',2.9)
        ellipse(x+16.2*s,469,12,7,'f1ebea',11,'Cheek',2.)
    ellipse(0,460,3.2,1.35,'634636',12,'Nose',.7)
    ellipse(0,504,25,12.4,'803b3b',12,'Smile',1.86)
    ellipse(0,508,19,7.2,'e38d80',12,'Tongue',2.51)
def body():
    loft('Upper body',[(525,36,-5,39),(539,58,-2,56),(561,78,-6,76),(612,84,-4,81),(674,74,-5,76),(756,70,-8,75),(806,84,-13,96),(862,107,-15,89)],SKIN,2,.86,FRONT,seg=42,k=3)
    egg('Breast • down',(0,728,38),(62,136,60),BEARD,2,.28,FRONT)
    upper=[(43,565,-2,23,33),(63,577,9,31,35),(79,617,35,32,39),(87,655,71,31,34),(77,689,118,31,36),(72,696,146,28,29)]
    mirror(sweep('Shoulder and elbow',upper,SKIN,2,.75,FRONT,k=4,seg=24))
    paw=[(23,570,155,.16,.1),(28,575,161,20,22),(38,587,164,33,33),(49,614,166,45,40),(59,656,160,52,47),(65,687,152,47,44),(71,710,146,33,34),(74,723,139,16,19),(75,726,137,.17,.14)]
    mirror(sweep('Paw • upturned',paw,PAW,2,.88,FRONT,k=3,seg=29))
    for j in range(3):
        mirror(egg('Claw %d'%j,(15+10*j,572-3*(j%2)+2*j,163+4*j),(5,12,5),'898481',7,.6,FRONT,tilt=.24-j*.27))
def mantle():
    tuft=[(76,464,-79,35,31),(125,523,-112,56,63),(174,601,-149,69,72),(212,697,-148,80,75),(234,795,-132,75,79),(259,884,-121,59,52),(277,950,-117,34,35),(289,974,-125,1,1)]
    mirror(sweep('Wool silhouette',tuft,'e0dbce',9,.8,BACK,seg=34,k=4))
    # Broad base under the shingle rows.
    loft('Pelt • core',[(428,72,-94,40),(499,129,-128,88),(588,169,-154,102),(681,206,-158,104),(798,247,-160,107),(904,236,-137,96),(944,214,-116,47),(973,182,-105,13)],'ded9c9',9,.9,BACK,seg=48,k=4)
    base=[(82,476,-38,34,38),(105,525,-44,54,56),(122,610,-51,66,57),(147,696,-61,76,59),(170,784,-78,71,64),(182,815,-87,59,47)]
    mirror(sweep('Inner wrap',base,'806865',5,.64,CAPE,seg=23,k=3))
    egg('Tail',(-151,1076,-71),(174,54,55),'d8c4a5',2,.86,BACK,tilt=.065,seg=26)
def bottoms():
    for s in (-1,1):
        rows=[(822,35,-7,42),(851,86,-8,83),(901,119,-8,119),(959,135,0,138),(1004,125,2,132),(1048,98,0,113),(1084,72,3,81),(1111,31,3,48)]
        loft('Trousers '+str(s),[[y,w,d,h,s*(92+.073*(y-805)),.89] for y,w,d,h in rows],'c5d0cd',5,.93,LEGS,seg=36,k=3)
        loft('Hem '+str(s),[(990,102,15,120,s*112),(1038,113,13,123,s*111),(1078,97,10,98,s*107),(1113,67,7,75,s*95),(1143,59,4,72,s*92),(1166,40,2,42,s*92)],'843d35',5,.76,LEGS,seg=32,k=3)
        egg('Boot trim',(s*91,1154,6),(62,29,74),'da9fad',5,.82,LEGS,seg=28,power=.73)
        egg('Feet',(s*94,1182,31),(54,34,83),PAW,2,.88,LEGS,seg=30,power=.88)
        for j in range(3):
            egg('Digit %d'%j,(s*(62+28*j),1196,97-6*j),(17.4,20.3-j*1.8,29),PAW,2,.65,LEGS,seg=17,steps=13)
    for i in range(3):
        r=117+23*i
        def fold(p,a,v):
            p[:,:,1]+=(53.+i*7)*np.maximum(0.,np.cos(a))**2.7
            p[:,:,2]+=np.cos(a)*np.sin(v*pi)*9
            return p
        loft('Sash • fold '+str(i),[(724+i*41,r-16,0.,101+i*11),(742+i*41,r+3,-2,121+i*16),(772+i*46,r+5,-1,128+i*15),(798+i*53,r-6,0,113+i*16)],('d5a2b2','e2b7bd','cd9590')[i],5,.74,WAIST,seg=50,k=4,fn=fold)
    mirror(egg('Side pouch',(211,950,48),(38,76,67),'af6465',5,.86,WAIST,tilt=-.38,power=.73))
def assemble():
    basehead();earpair();cap();locks();expression()
    if draft:
        body();mantle();bottoms()
    else:
        import Pelt
        Pelt.make()
        if '--coarse-pants' in sys.argv:bottoms()
        else:
            import Clothes
            Clothes.make()
if __name__=='__main__':
    assemble()
    file='Blockout' if draft else 'Traveler'
    if not draft and '--quick' not in sys.argv:
        from Bake import occlusion
        occlusion(data,28 if '--hq' in sys.argv else 14)
    stats=export(file,data)
    if '--levels' in sys.argv or (not draft and '--nosave' not in sys.argv):
        from Levels import generate
        generate(data)
    (D/(file+'.json')).write_text(json.dumps(stats,indent=2),encoding='utf8')
    if '--nosave' not in sys.argv:
        save(file,data)
        if not draft:
            import Rig
            Rig.go(assembled=True)

