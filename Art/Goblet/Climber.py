"""Wood sorrel, polypody and pendant vine. Small features share the
true fork and leaf sockets across LODs. All axes use metres, up = y."""
from math import atan2
from Calyx import *
from Foliage import sprays

def tendril(s,p,h,direction,key,size=1.,verdant=True):
    # A weighted parabolic stem that droops straight near its end. Leaf
    # mass alternates at the joints; a few leaves reveal their undersides.
    n=int(np.clip(8*h+.5,7,15))
    d=arm(direction);w=side(direction)
    def point_at(u):
        lean=.07*np.sin(7*u+.65*key)*np.sin(pi*u)
        return p+size*(d*(.177*np.sin(u*2.11)+.211*u-.123*u*u)[...,None]+
                    w*(lean+.089*np.sin(u*7.3)*u)[...,None])-h*u[...,None]*UP
    u=np.linspace(.0,1.,n+1 if not s.far else 6)
    P=point_at(u)
    r=size*(.011*(1.-u)**.71+.003)
    s.stroke('Arcing runner',P,r,'5a5832',BARK,s.n(5,3),1,axis=w)
    leaves=[]
    if not verdant:return
    for j in range(n):
        f=(.585+j)/n
        tip=point_at(np.array(f))
        extent=(.137+.037*cos(2.731*j+key))*size*(1.21-.46*f)
        angle=direction+(1 if j%2 else -1)*(.99+.512*sin(j*3.713+key))
        out=arm(angle)
        terminal=tip+extent*(out*(.65+.217*cos(key+j))-UP*(.73+.234*cos(j*3.731)))
        high=.44+.261*cos(.68*j+key)+.264*f
        lo=hue('122f27','335133',high)
        hi=hue('377143','acc85d',high)
        leaves.append((tip,terminal,extent*.383,side(angle),extent*(.21*out+.087*UP),lo,hi))
        if j%3==1 and f<.88:
            angle+=.432+.796*cos(key+j)
            tip2=tip+.836*extent*(.256*arm(angle)-UP)
            leaves.append((tip,tip2,extent*.268,side(angle),extent*.22*arm(angle),lo,hi))
    sprays(s,'Runner leaves',leaves,s.far,.267)
    if not s.far and cos(key)>.31:
        s.orb('Bead at tip',P[-1],(.011,.017,.011),'77a7a0',GLASS,6,4)

def fountain(s,origin,out,key,reach,count=9,arch=.65):
    # Folded, recurved leaves that start in a single node or fissure.
    leaves=[]
    for j in range(count):
        angle=out+1.34*sin(2.4*j+key)
        d=arm(angle);w=side(angle)
        L=reach*(.77+.247*sin(j*9.124+key*2.3))
        flank=.59+.27*cos(j*1.17+key)
        up=.217+.431*cos(.73*j+key*2.28)
        tip=origin+L*(d*flank+up*UP+.18*w*sin(key+j))
        fold=L*(UP*(.16+arch*flank*.314)+w*.11*sin(j*2.31)-d*.121)
        hi=hue('427c46','aec256',.451+.327*sin(j*2.37+key)+.27*up)
        lo=hue('18372a','37502c',.5+.31*cos(j*2.31))
        leaves.append((origin,tip,L*(.111+.035*sin(2.*j+key)),w,fold,lo,hi))
    sprays(s,'Crevice blades',leaves,s.far,.187)

def twig(s,start,end,r,key):
    d=end-start
    across=norm(np.cross(d,UP))
    def axis(u):
        return start+u[...,None]*d+np.sin(pi*u)[...,None]*(UP*r*1.324+.71*across*r*cos(key))
    u=np.linspace(0.,1.,s.n(9,5))
    s.stroke('Tapered twig',axis(u),r*(.122+.887*(1.-u)**1.24),'464533',BARK,s.n(6,4),1)
    return axis

def thicket(s,start,end,r,phase,h=1.):
    branch=twig(s,start,end,r,phase)
    aim=atan2((end-start)[0],(end-start)[2])
    leaves=[]
    for k in range(7):
        a=phase+2.399*k
        t=.287+.102*k
        q=branch(np.array(t))
        angle=aim+1.343*(-1 if k%2 else 1)+.58*sin(2.163*k+phase)
        d=arm(angle)
        rad=(.563+.217*cos(a*2.3))*h*(1-.3*t)
        p=q+rad*(d+UP*(.15+.393*sin(a))+.21*arm(aim))
        tip=twig(s,q,p,r*.31,a)
        # One staggered skirt sweeps round each twig. Drooping older leaves
        # are blue-green beneath brighter short blades that curl upwards.
        for j in range(13):
            b=a+j*2.399
            l=.233+.061*j
            root=tip(np.array(l))
            sun=.464+.258*cos(b)+.241*sin(l*3.72+k)
            angle1=angle+.964*sin(b)+.741*cos(j)
            lobe=h*(.347+.249*sin(3.172*j+a)**2)
            droop=UP*(.711*sun-.732-.44*l)+arm(angle1)*.681+.132*d
            bow=lobe*(.238*UP+.177*arm(angle1)+.066*side(angle1)*sin(b))
            lo=hue('12342b','335630',sun)
            hi=hue('3b7744','b3c754',sun)
            leaves.append((root,root+lobe*droop,lobe*(.162+.047*sin(b)),side(angle1),bow,lo,hi))
        if k in (1,4) and h>.52:
            tendril(s,tip(np.array(.683)),h*(.737+.23*sin(phase*4+k)),angle,phase+k,h*.91)
    sprays(s,'Yew sprays',leaves,s.far,.381)

def overhang(s,P,idx,phase,reach):
    # Cling to the real cross-section down to its widest point and let
    # gravity take over. An upper horizontal leaf grows away from the cliff.
    n=P.shape[1];index=idx%n
    m=P.mean(axis=1)
    start=-3 if s.far else -4
    end=-5 if s.far else -8
    outward=norm((P[start,index]-m[start])*v(1,0,1))
    lateral=norm(np.cross(outward,UP))
    path=[]
    for i in range(start,end-1,-1):
        k=(start-i)/(start-end)
        p=P[i,index]+outward*(.077*k+.041-.058*(i==start))
        path.append(p+.036*lateral*sin(k*4.1))
    tip=path[-1]
    for j in range(3):
        t=(j+1)/3
        path.append(tip+t*(.051*outward-reach*UP+.081*sin(t*5.6+phase)*lateral))
    pts=np.array(path)
    s.stroke('Cliff ivy',pts,np.linspace(.017,.002,len(pts)),'3a4b28',BARK,s.n(5,3),1,axis=lateral)
    fronds=[]
    for i in range(1,len(pts)):
        f=i/len(pts)
        for sign in (-1,1):
            root=mix(pts[i],pts[i-1],.297+sign*.184)
            ray=norm(sign*lateral*(.68+.14*cos(2.341*i+phase))+outward*.576-UP*(.29+.461*f))
            width=norm(np.cross(ray,outward+.47*UP))
            span=(.271+.041*sin(phase+2.61*i+sign))*(1.-.53*f)
            hi=hue('558341','b8bf6b',.427+.271*cos(i+phase+sign))
            fronds.append((root,root+span*ray,.337*span,width,.36*span*outward,col('20412e'),hi))
    sprays(s,'Heart leaf ivy',fronds,s.far,.17)
