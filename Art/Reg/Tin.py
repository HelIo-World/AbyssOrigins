"""Ceramic joints, blue shells and annular articulated palms.
Build the left side in a hand-local frame, mirror only the completed hardware.
"""
from Dimensions import *
DARK='222939'
LINER='1b2230'
SEAL='465360'
BRASS='899799'
METAL='9cafb3'
LIGHT='b9c6c8'
def barrel(name,rows,dye,sections=32,ink=.72,exponent=1.,group=SLEEVE,kind=34,k=1):
    arr=spline(rows,k);t,r,f=arr.T[:3]
    h=arr[:,3] if arr.shape[1]>3 else r
    dx=arr[:,4] if arr.shape[1]>4 else 0.*r
    dz=arr[:,5] if arr.shape[1]>5 else 0.*r
    s,c=rounded(np.arange(sections)[None,:]*2.*pi/sections,exponent)
    p=parallel(dx[:,None]+np.maximum(r,.014)[:,None]*s,t[:,None],dz[:,None]+np.maximum(h,.014)[:,None]*c)
    o=grid(name,p,col(dye)*f[:,None,None]+p*0.,kind,ink,group,True)
    station=t[:,None]+0.*s
    # Long-axis coordinates remain registered under arm swing and ankle bend.
    if name.endswith('blue enamel'):
        o['uv'][:,1]=2.+clamp((station.ravel()-18.)/(t.max()-18.))
    elif name.endswith('cobalt enamel'):
        o['uv'][:,1]=4.+clamp((station.ravel()-14.)/(t.max()-14.))
    elif 'locking section' in name:
        o['uv'][:,1]=8.+clamp((station.ravel()-t.min())/(t.max()-t.min()))
    return o
def sleeve():
    n=mark()
    D=np.linalg.norm(ELBOW-ARM)
    # Flesh recedes into the first plated band. A deliberate overlap anchors
    # the upper arm into the shoulder even in a raised salute.
    o=loft('Shoulder • deltoid',[(-41.,2.,-3.,3.),(-37.,19.,-1.,23.),(-25.,33.,.0,30.),
       (-7.,38.,1.,37.),(12.,38.,0.,37.),(35.,34.,.5,33.),(61.,31.,.2,31.),
       (78.,29.,.1,31.),(85.,26.,0.,27.)],SKIN,2,.674,SLEEVE,seg=27,k=3)
    a=soft(-41.,17.,o['p'][:,1])
    o['weights']={'Chest':(1.-a)*.368,'Arm.L':.632+.368*a}
    q=mark()
    barrel('Arm • hydraulic core',[(54,0,.4),(54.,31.,.7),(63.,33.,1.),(D-16.,34.,1.),(D+3.,29.,.77),
            (D+6.,.18,.4)],SEAL,26,.52)
    # Four interlocking cuffs, not painted rings on the skin.
    for j,(h,r) in enumerate(((50.,36.1),(73.1,36.7),(96.2,37.3),(119.3,38.1))):
        barrel('Arm • locking section %d'%j,[(h-1,30.,.6),(h-1,r-2.,.84),(h+.3,r-.48,1.06),
               (h+1.7,r,1.113),(h+4.,r,.979),(h+18.,r-.26,.98),(h+19.7,r-.78,.925),
               (h+20.9,r-2.,.781),(h+21.,31.,.68)],METAL,27,.51)
    # Slender longitudinal notch gives the underside a definite seam at the elbow.
    a=1.26
    for j in range(4):
        r=36.21+.63*j;H=50.+23.1*j
        stroke('Locking notch',[(r*sin(a),H+3.,r*cos(a),.289),(r*sin(a),H+6.,r*cos(a),.82),
            (r*sin(a),H+18.,r*cos(a),.46)],'47505a',SLEEVE,k=2,kind=34)
    barrel('Arm • lower link',[(139.,26.,.613),(143.,35.,1.11),(148.,35.,1.),(156.,28.,.8),(157.,16.,.61)],'7b8a94',26,.455)
    at(q,'Arm.L')
    place(n,ARM,axis(ELBOW-ARM))
def elbow():
    n=mark()
    egg('Elbow • pivot',(0,0,0),(35.,33.,34.),'384351',34,.63,SLEEVE,seg=26,steps=15)
    for s in (-1.,1.):
        q=mark()
        radial('Elbow • collar',[(11.,6.),(12.,9.),(14.6,10.2),(21.,10.6),(24.,8.6),(25.,4.5),(25.,-15.5)],
               '788993',34,.68,SLEEVE,seg=21)
        radial('Elbow • pin',[(.17,8.),(8.,8.),(11.,8.),(13.,6.),(13.,3.)],
               '34414f',34,.46,SLEEVE,seg=17)
        radial('Elbow • inset',[(.09,9.5),(6.61,9.5),(8.1,9.22),(8.8,8.18)],
              '516372',34,.26,SLEEVE,seg=16)
        place(q,[s*30.,0.,0.],rotY(s*pi/2.))
    at(n,'Arm.L');place(n,ELBOW)
def cylinder():
    n=mark()
    h=np.linalg.norm(PALM-ELBOW)
    # Cylindrical carapace with two distinct seams at the hand and no spare
    # length of metal between the wrist opening and the heel of the hand.
    barrel('Forearm • blue enamel',[(18.,34.,.58),(16.,48.,.74),(17.7,53.,.935),(20.,55.,1.05),
          (22.,55.89,1.06),(24.,56.,1.04),(29.,56.42,.98),(66.,57.81,1.),(116.,58.51,1.),(154.,58.79,1.),(h-26.,58.9,.991),
          (h-20.1,58.91,1.045),(h-19.,58.8,1.09),(h-17.,58.2,.96),(h-15.,57.,.891),(h-14.,54.2,.73)],
          '292f42',46,.864)
    barrel('Forearm • core seal',[(h-18.,52.,.74),(h-18.,55.,.86),(h-3.,55.,.92),
           (h-1.,52.,.84),(h-1.,34.,.43),(h-2.,3.,.34)],SEAL,36,.504)
    barrel('Forearm • bezel',[(h-16.,53.5,.62),(h-14.,57.75,1.18),(h-12.,58.,1.03),
            (h-9.,57.7,.986),(h-8.,56.35,.81),(h-8.,53.41,.74)],'8998a1',43,.492)
    barrel('Forearm • wrist lip',[(h-6.,53.,.83),(h-5.8,56.5,1.1),(h-4.18,57.9,1.14),
           (h-1.,57.69,.99),(h+.9,55.9,.88),(h+1.6,53.,.83),(h+1.6,47.,.721),
           (h+.6,43.,.66),(h-6.,40.,.57)],'85959b',43,.482)
    # Pressed fillets abutting blue enamel, with a separate dark gasket on
    # the wrist side. Both follow the cylindrical profile during arm roll.
    barrel('Forearm • wrist gasket',[(h-19.14,58.53,.77),(h-18.67,58.95,.91),
       (h-16.84,58.75,.87),(h-16.11,58.44,.65)],'1b2031',46,.19)
    barrel('Forearm • socket edge',[(21.52,55.86,.9),(22.44,56.23,1.36),
       (23.91,56.32,1.13),(24.53,56.03,.96)],'394359',46,.23)
    # Dark outer ring around a single row of triangular knurling at the elbow.
    barrel('Forearm • casing cap',[(19.,53.,.53),(9.,52.2,.76),(6.5,48.3,.91),
          (6.51,33.5,.74),(8.,30.,.69),(14.,31.,.46)],'74858d',42,.47)
    for j in range(14):
        u=2*pi*j/14.
        path=np.array([[10.02,8.,50.86],[.63,16.76,52.81],[-8.73,9.,51.64]],float)
        stroke('Knurl • cut',path@rotY(u).T,'465662',SLEEVE,.935,k=2,kind=34)
        # A shallow shoulder underneath the recessed V turns toward the viewer.
        blade=np.array([path+[0.,-1.56,.013],path+[0.,-.24,.43],path+[0.,.1,-.41]])
        grid('Forearm • knurled facet',blade@rotY(u).T,'96a5ae',34,.091,SLEEVE,flip=True)
    barrel('Forearm • cast return',[(5.87,32.,.56),(5.52,37.,.76),(5.17,47.7,1.036),
          (6.1,50.3,1.031),(8.85,51.7,.87),(10.,50.9,.78)],'92a2a6',39,.534)
    # Fine sealing ring seen in three-quarter view around the wrist seat.
    barrel('Forearm • gasket return',[(h+.52,46.3,.91),(h+1.85,47.9,1.16),
        (h+1.9,49.4,1.09),(h+1.62,50.91,.92)],'51606d',36,.12)
    # Back metal strip only, the painted reflection comes from the light.
    a=-2.42
    p=[[r*sin(a),t,r*cos(a),w] for t,r,w in ((25.,56.,.2),(65.,57.66,.89),(132.,58.62,.94),(h-21.,58.87,.38))]
    stroke('Forearm • rear split',p,'1c2230',SLEEVE,k=2,kind=34)
    at(n,'Forearm.L')
    place(n,ELBOW,axis(PALM-ELBOW))
def palm():
    n=mark()
    # Five curved sections return directly into the inside of the ferrule.
    back=[(-22.,18.,-2.,19.),(-15.,30.,-4.,28.),(-4.,38.,-6.,33.),(11.,45.,-6.,36.),
          (28.,46.6,-6.,37.5),(44.,44.8,-6.,36.2),(59.,38.5,-4.5,30.5),
          (69.,28.,-1.,21.),(74.,17.,.5,14.),(75.5,1.,1.,1.)]
    def hemisphere(p,a,t):
        z=p[:,:,2]
        p[:,:,2]=np.where(z<10.,z,10.+9.*(1.-np.exp(-np.maximum(0.,z-10.)/12.)))
        return p
    def armour(c,p,a,v):
        # One curved back plate. A crescent of darker metal wraps the
        # knuckle side without an added wrist stalk.
        angle=np.maximum(0.,-np.cos(a))
        return c*(1.+.083*angle-.13*soft(.716,.9,v)+.058*np.cos(a*2.-.3))[...,None]
    loft('Palm • hemisphere',back,'252c3e',34,.812,HAND,seg=34,k=3,fn=hemisphere,paint=armour)
    discCenter=np.array([0.,34.4,0.])
    seat=mark()
    def ellipse(p,a,r):
        p[:,:,1]*=.923-.079*np.maximum(0.,np.cos(a))**4
        return p
    radial('Palm • gunmetal lining',[(.18,24.5),(17.,24.2),(27.,23.78),(37.,22.14),
           (42.9,20.7),(44.83,16.1),(44.2,9.),(40.,3.8)],'2c3443',34,.47,HAND,seg=47,fn=ellipse)
    # Three genuine recesses. The fourth (distal) branch is deliberately absent.
    for i,(start,end) in enumerate(((0.,pi*.5),(pi*.5,1.5*pi),(1.5*pi,2.*pi))):
        u=np.linspace(.0,1.,17 if i!=1 else 33)[None,:]
        radii=np.array([(14.1,20.,.51),(14.46,25.67,.76),(15.23,27.2,1.02),
               (16.73,27.88,1.082),(20.,27.61,1.),(31.,26.2,.984),(38.,24.88,.972),
               (41.,23.75,1.06),(42.81,22.61,1.03),(43.25,19.42,.84),(43.,14.2,.61)])
        r,z,v=radii.T[:, :, None]
        inn=np.arcsin(1.816/r)
        a=start+inn+(end-start-2*inn)*u
        X=r*np.sin(a);Y=-r*np.cos(a)
        P=ellipse(parallel(X,Y,z),a,r)
        C=col('84969b')*v[...,None]+P*.0
        C*=1.+(.043*np.sin(2.*a+.31)-.071*soft(.063,.013,np.minimum(u,1.-u)))[...,None]
        grid('Palm • recessed sector %d'%i,P,C,34,.298,HAND,flip=True)
        for side in (0,-1):
            border=P[:,side,:]
            base=border.copy();base[:,2]=19.
            grid('Palm • slit wall',np.stack([border,base]),'435360',34,.13,HAND,flip=(side==0))
    radial('Palm • jewel bezel',[(9.68,25.82),(10.,28.06),(10.74,28.8),(12.5,28.65),
           (13.6,27.8),(14.64,25.5),(14.75,23.12)],'363849',34,.481,HAND,seg=32)
    radial('Palm • polished ring',[(9.68,28.2),(10.11,28.91),(10.84,29.23),(11.65,28.7)],
           '8e92a2',34,.056,HAND,seg=30)
    jewel=radial('Palm • violet seal',[(.04,31.89),(3.24,31.71),(6.31,31.03),(8.51,29.62),
           (9.76,27.9),(10.2,26.83)],'756899',34,.13,HAND,seg=32)
    # Depth, dark pupil and a crescent of light are shaded in the original
    # disc plane, independent of the normal compression under wrist motion.
    jewel['uv']=jewel['p'][:,:2]/10.1+[0.,-8.]
    jewel['c']=stops('564d75','9986bb',soft(-.63,.97,jewel['uv'][:,1]+8.))
    griddot('Palm • white glint',(-4.07,-3.13,31.62),(2.39,1.91,.584),'d8dbef',HAND)
    place(seat,discCenter)
    at(n,'Hand.L')
def segment(start,end,w,name,tip,anchor):
    m=mark()
    L=np.linalg.norm(end-start)
    # Chiselled overlapping plates. Broad faces and bevels transition into a
    # rounded distal tip. Joint axes are punched through the distal face.
    if tip:
        ext=[(-.46,.52,.71),(.47,.855,.94),(1.68,.981,1.141),(3.25,1.,1.048),
               (L*.48,.978,1.),(L*.691,.918,.97),(L*.828,.768,.94),(L*.93,.53,.90),
               (L,.264,.835),(L+.023,.015,.723)]
    else:
        ext=[(-.48,.625,.62),(.21,.855,.93),(1.31,.958,1.136),(3.31,1.,1.047),
             (L*.57,1.026,1.026),(L-2.97,.986,.962),(L-1.69,.914,.841),
             (L-.97,.77,.795),(L-.75,.56,.757)]
    if not tip:
        ext[3:4]=[(2.68,.998,1.073),(2.99,.996,.955),(3.31,.981,.736),
                  (4.17,.986,.806),(4.49,1.009,1.058),(4.71,1.011,1.03)]
    plate=barrel(name,[(d,k*w,br,k*w*.947) for d,k,br in ext],LIGHT,16,.483,.537,HAND)
    # Brushed, slightly warm ceramic down the broad dorsal facets. Retain a
    # narrow hard occlusion break ahead of the rotating ferrule.
    x,y,z=plate['p'].T
    face=soft(.64,.996,abs(z)/w)
    groove=soft(2.35,.433,y)
    plate['c']*=(.961+.056*face-.113*groove-.103*soft(.72,.962,y/L))[:,None]
    if tip:
        r=mark()
        radial('Distal • socket',[(.09,.847),(2.6,.832),(3.26,.866),(3.7,.612),(3.81,-.183)],
              '4a5864',34,.268,HAND,seg=14)
        radial('Distal • circle',[(.04,1.03),(2.1,1.051),(2.52,.858),(2.6,.497)],
              '96a6ad',34,.053,HAND,seg=12)
        place(r,[0.,L*.412,w*.902],rotX(-.12))
    else:
        griddot('Link • pin',(0.,L-.32,0.),(w*.873,3.2,w*.847),'3b4957',HAND,kind=34,ink=.427,seg=12)
        if name in ('Thumb • plate','Finger 1 / 1','Finger 4 / 1','Finger 4 / 2'):
            side=-1. if 'Finger 1' in name else 1.
            pin=mark()
            radial('Link • axle',[(.06,.84),(1.29,.84),(2.29,.64),(2.61,-.31),(2.42,-1.65)],
                   '536574',34,.118,HAND,seg=9)
            radial('Link • dowel',[(.07,.947),(1.11,.954),(1.66,.784)],
                   '98a8af',34,.083,HAND,seg=9)
            place(pin,[side*w*.947,L-3.26,0.],rotY(side*pi*.5))
    at(m,anchor)
    place(m,start,axis(end-start))
def digits():
    for j,(x,y,span,w,spread) in enumerate(((-30.6,60.,53.,8.17,-.165),(-10.5,68.,61.1,8.84,-.072),
                                           (10.53,69.4,65.6,9.12,.061),(30.7,62.,60.4,8.81,.14))):
        # A small square opening at each metacarpal, then a darker articulated core.
        p=np.array([x,y,4.2])
        at(egg('Palm • finger mortise',p,(w+.59,8.6,w+.43),'28313e',34,.452,HAND,seg=12,steps=7,power=.532),
           'Hand.L')
        p[1]+=3.23
        for k,(r,bone,theta) in enumerate(((.391,'Knuckles.L',.144),(.312,'Fingertips.L',.35),(.297,'Fingertips.L',.616))):
            turn=theta+[.142,.089,.018,-.06][j]
            dir=rotZ(-spread)@rotX(turn)@np.array([0.,1.,0.])
            q=p+dir*span*r
            segment(p,q,w*(1.-.033*k),'Finger %d / %d'%(j+1,k+1),k==2,bone)
            p=q+dir*.16
    root=np.array([39.6,29.,10.4])
    knuckle=np.array([55.6,47.,22.2])
    tip=np.array([56.3,69.,40.1])
    at(griddot('Thumb • root',root,(11.3,13.6,11.4),'404d58',HAND,kind=34,ink=.543),'Hand.L')
    segment(root,knuckle,11.21,'Thumb • plate',False,'Thumb.L')
    segment(knuckle,tip,10.57,'Thumb • distal',True,'Thumb.L')
def make():
    n=mark();sleeve();elbow();cylinder()
    m=mark();palm();digits()
    place(m,PALM,rotX(.099)@rotZ(-.033)@rotY(-1.349))
    pair(n)
