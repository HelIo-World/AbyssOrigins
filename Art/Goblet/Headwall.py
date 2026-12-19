"""Roadside jointed rocks. Each formation has a matching cut plan in the
two editable levels, and its crevice plants are rooted on the bevel."""
from Calyx import *

# Cuts along the local strike, not rings sampled from a sphere. Long
# weathered faces, very different inset corners, and two fault returns.
OUTLINES=(
 [( .17, 1.02),(.76, .79),(.95, .38),(.83,-.67),(.47,-.83),(-.54,-1.01),(-.94,-.56),(-.89,.12),(-.54,.87)],
 [(-.33, .84),(.32,1.03),(.97, .43),(1.01,-.09),(.71,-.86),(.24,-1.01),(-.87,-.67),(-1.03,.18),(-.77,.62)],
 [(-.04, .89),(.63, .78),(.96, .49),(.89,-.63),(.67,-.89),(-.17,-1.05),(-.96,-.22),(-.79,.23),(-.62,.76)],
 [( .11, .92),(.64, .74),(.94,-.07),(.71,-.74),(.33,-.89),(-.72,-.81),(-1.02,-.54),(-.81,.67),(-.54,.91)]
)
# The central shoulder is a small recess on one side only. Keep the same
# landmarks when removing the short chamfer and striation loops at range.
BEDS=np.array([[-1.,.035],[-.89,.671],[-.73,1.02],[-.41,1],[-.22,.997],[-.16,1.008],
    [-.11,.981],[-.06,.963],[.041,.975],[.179,.981],[.39,.921],[.57,.908],[.63,.896],
    [.691,.86],[.76,.822],[.817,.782],[.88,.713],[.921,.612],[.943,.481],[.96,.356],[.981,.161],[1.,.009]])

def cuttable(seed,far,small,heavy):
    corners=np.array(OUTLINES[int(abs(seed*23.73+2.7))%len(OUTLINES)],float)
    corners*=1+.076*np.sin(np.arange(len(corners))[:,None]*3.7+seed*4.13+np.array([0,.716]))
    # Bruise each end with a short bevel, taking a deeper bite out of
    # a few exposed corners. No thin pointed pole at the top of the rock.
    t=np.array([.0]) if far else np.array([.037,.823]) if small else np.array([.042,.246,.652,.94])
    q=mix(corners[:,None],np.roll(corners,-1,0)[:,None],t[None,:,None])
    if not far:
        r=.039 if small else .079
        q-=r*soft(.54,.99,np.sin(np.arange(9)[:,None]*3.87+t+seed*7.4))[...,None]*corners[:,None]
    q=q.reshape(-1,2)
    rows=([0,2,10,15,18,21] if small else [0,2,5,8,10,12,15,17,19,21]) if far else (
           [0,1,2,4,6,8,10,12,14,16,18,20,21] if small else range(len(BEDS)))
    v0=BEDS[rows,0,None]
    profile=BEDS[rows,1,None]
    x,z=q[:,0][None,:],q[:,1][None,:]
    a=np.arctan2(x,z)
    # Slip surfaces, not a constriction around the whole circumference.
    plane=.5+.5*np.sin(seed*2.32+1.14*a+.17*v0)
    mass=.72+.26*np.cos(2*a+seed)+.113*np.sin(5*a+1.6*seed)
    chip=soft(.4,.87,np.sin(a*3-seed+1.12*v0))
    rift=np.maximum(0,1-abs(np.sin(2*a+seed+.141*v0))/.224)**1.5
    shelf=soft(.32,.97,np.cos(a-seed*1.14))
    groove=np.exp(-((v0+.071)/.058)**2)*shelf
    top=soft(.47,1.,v0)
    shoulder=soft(-.06,.39,v0)
    split=soft(-.16,-.047,v0)
    bevel=np.exp(-((v0-.754)/.12)**2)
    # Flatten the cold cap. Sloping fracture planes cut asymmetrically
    # through an entire face and continue across its smaller scree.
    radius=profile*(1-.14*groove-.076*rift-.048*chip-.085*bevel*chip)
    radius*=1+(.044+.06*heavy)*np.cos(a*2+2.7*seed)*shoulder-.135*top*plane
    radius+=.009*profile*np.cos(22*v0+4*a)*mass
    dx=.133*cos(seed*2.17)*v0-.078*sin(seed*3.24)*split
    dz=-.123*sin(seed*2.13)*v0+.046*cos(seed)*split
    px=x*radius+dx
    pz=z*radius+dz
    dip=.098*sin(seed*5.927)*px+.174*cos(seed*7.251)*pz
    exposed=soft(-.84,.01,v0)*(1-soft(.07,.614,v0))
    py=v0+dip+.15*(px-.76*pz)*exposed+.049*np.sin(a*2.2+seed)*radius
    py-=radius*top*chip*(.117+.097*plane)
    py+=.023*np.sin(a*6.+seed)*radius+profile*heavy*.112*top
    light=.58+.245*v0+.065*mass-.316*groove-.237*rift-.14*chip*bevel
    return px,py,pz,v0,a,radius,light,groove,rift,chip,mass

def bush(s,p,d,key,scale):
    # Soft fern leaning into the light. A separate sweep under the tip
    # makes the silhouette legible at the height of the children's eyes.
    h=scale
    aa=key+.814*cos(key)
    lateral=norm(np.cross(UP,d))
    out=norm(d*(.31+.26*cos(aa))+UP*.15+lateral*.36*sin(aa))
    for j in range(3 if cos(key)>.62 else 2):
        theta=(j-.54)*1.281+key*.19
        rad=norm(out*.41+d*.52+lateral*cos(theta))
        tangent=norm(np.cross(rad,UP))
        L=(.296+.263*cos(3.19*j+aa)**2)*h
        t=np.linspace(0.,1.,9)[:,None]
        q=p-.033*d+L*(rad*t+UP*(t*.046+np.sin(t*pi)*(.227+.171*abs(cos(theta)))))
        s.stroke('Oak fern rib',q,(.0054-.0032*t[:,0])*h,'81964e',LEAF,4,1)
        for n in range(1,8):
            for sign in (-1,1):
                w=(.138+.19*sin(n*pi/7.2))*L*(.76+.24*cos(theta*3))
                f=q[n]+tangent*(sign*w)+rad*(.047*L+.15*w)+UP*(.054-.007*n)
                s.blade('Fern pinna',q[n],f,max(.0095,L*.034),rad,'344926',
                        'bad563' if (j+n)%4==0 else '8eb35c',bend=UP*.014,
                        steps=4,cols=3,weight=.22)

def drape(s,P,seed,idx,h):
    # Every attachment follows the local profile. A loose trailing shoot
    # can leave the rock, but never runs through the widest stone below.
    i=idx%P.shape[1]
    tip=P[-7,i]
    d=norm((tip-P[-7].mean(axis=0))*v(1,0,1))
    lateral=norm(np.cross(d,UP))
    path=[];size=.105*h
    for j,k in enumerate([-7,-8,-10,-11,-12,-13,-14,-15,-16]):
        a=P[k,i]
        t=j/8
        p=a+d*(.026-.046*(j==0)+.05*t)+lateral*.043*sin(t*6+seed)
        path.append(p)
    path=np.array(path)
    s.stroke('Trailing stem',path,np.linspace(.009,.002,9),'475336',LEAF,4,2)
    for k in range(1,9):
        t=k/8
        sign=1 if k%2==0 else -1
        r=size*(1-.58*t)
        p=path[k]
        direction=norm(lateral*(.72*sign)+d*.48-UP*(.41+.64*t))
        end=p+direction*r*1.42
        tangent=norm(np.cross(direction,d))
        s.blade('Hanging coin leaf',p,end,.51*r,tangent,'294939','82ac51',
                bend=d*r*.39,roll=.482,steps=5,cols=3,weight=.16)

def outcrop(s,o,radii,seed,cold=False,tilt=.0,small=False,heading=None):
    rx,ry,rz=radii
    px,py,pz,t,a,r,light,groove,scar,chip,mass=cuttable(seed,s.far,small,cold)
    alpha=.14*seed if heading is None else heading
    P=o+point(rx*px,ry*py+tilt*rx*px,rz*pz)@rot_y(alpha).T
    tone=light+.064*np.sin(4*a+seed+t)+.047*mass-.062*chip
    A,B=('182838','839ca8') if cold else ('23292d','948e7c')
    C=hue(A,B,tone)
    C=hue(C,'142332' if cold else '1c2526',.33*groove+.34*scar)
    salt=soft(.59,.953,np.sin(15*t+seed+1.12*px+1.7*pz))
    C=hue(C,'b8d4cc' if cold else 'c7b798',.17*salt*(1.-groove))
    if not cold:
        edge=.655+.083*np.sin(2*a+.72*seed)+.141*np.sin(4*a)+.091*np.cos(7*a+seed)
        band=soft(edge-.089,edge+.093,t)
        moss=hue('234334','9eb356',.126+.58*soft(.48,1.,t)+.151*np.sin(5*a+seed)+.13*mass)
        C=hue(C,moss,band*(1-.61*scar))
    stamp=(-1 if cold else 1)*(1.07+.031*abs(seed))
    s.mesh('Shattered slate' if cold else 'Rainwashed schist',P,C,ROCK,loop=True,weight=-3.,
             st=curve_uv(px*0+stamp,t))
    if not s.far and not small and not cold:
        for j in range(3):
            idx=int((seed*11.7+j*13.4)%P.shape[1])
            p=P[-5+j%3,idx]
            d=norm((p-P[-5+j%3].mean(axis=0))*v(1,0,1))
            bush(s,p,d,seed+j*4.9,.712+.361*cos(seed*2.1+j)**2)
            if j or ry>1:
                drape(s,P,seed+j,idx+5,.65+.53*cos(seed+j)**2)
    return P

def pile(s,cold):
    s.group='81 Slip planes' if cold else '82 Damp outcrop'
    # Heads share the dip, broken plates lie against the lee face. The
    # foot remains partly rooted below the trail at the crests of slopes.
    # centre / half dimensions / dip / rotation about the local vertical
    dry=[(-.616,1.247,.274,1.127,2.084,.929,.313,.34),
         (.756,.804,.396,.918,1.548,.892,.162,.11),
         (-1.557,.536,.213,.664,1.267,.809,.41,-.24),
         (1.678,.202,.238,.694,1.004,.733,-.246,-.36),
         (.178,.189,-.727,1.209,.832,.531,.29,.07),
         (-.877,1.174,-.535,.597,1.382,.465,.34,-.44),
         (.371,.998,-.641,.423,1.065,.355,.194,-.21)]
    wet=[(-.87,.625,.211,1.238,1.173,1.124,.175,.31),
         (.532,1.003,.335,1.059,1.422,1.016,-.191,-.11),
         (1.417,.329,.284,.88,.91,.749,-.261,-.57),
         (-.77,.207,-.696,1.009,.763,.642,.11,-.18),
         (.419,.046,-.929,.862,.542,.537,-.144,.24),
         (-.662,.75,-.537,.872,.609,.582,.163,.176)]
    for j,(x,y,z,w,h,r,b,rot) in enumerate(dry if cold else wet):
        outcrop(s,v(x,y,z),[w,h,r],1.83*j+(.451 if cold else 1.15),cold,b,heading=rot)
    s.group='83 Spalled courses'
    # Planar shards and detached heels use the same hard planes and rim.
    # A shared ordered sequence ensures no satellite swaps sides at range.
    for j in range(s.n(13,7)):
        a=2.399*j+.291
        size=.182+.224*(.5+.5*cos(a*4.337))
        p=arm(a)*v(1.924,0,1.41)+UP*(.063+.141*sin(a*7.24))
        outcrop(s,p,[size*1.64,size*.734,size*.843],a,cold,.24*cos(a),True,heading=a+.146*cos(3*a))
    if not s.far:
        for i in range(3):
            a=2.17*i+.69
            for j in range(4):
                b=a+.163*j
                size=.055+.111*cos(b*5.16)**2
                p=arm(b)*v(2.165,0,1.52)+UP*(.013+.028*cos(b*8))
                outcrop(s,p,[size*1.37,size*.622,size],2.5+a+b,cold,.22*cos(a),True,heading=b)
