"""A low stalking chassis under mobile guard hairs and long, folding lances.
Y is height.  Z is the animal's line of sight. Only Piercer uses these tags.
The throat, shoulder and hips share a continuous skin under the tapered locks.
"""
from Carve import *

def forelock(s,a,b,width,deep,light,shade,axis,*,bow=(0,0,0),ridge=0,flank=False,**kw):
    # Each clump has a flatter shaded underside and a brushed split at the tip.
    axis=unit(axis)
    d=b-a
    arch=np.asarray(bow)
    normal=unit(np.cross(d,axis))
    if abs(np.dot(axis,unit(d)))>.96:return
    u=unit(np.cross(normal,d))
    flick=ridge*width*u
    t=np.array([0.,.33,.661,.998])[:,None,None]
    path=a+d*t+arch*3.92*t*(1-t)+flick*t*t
    w=width*np.array([.887,.932,.482,.008])[:,None,None]
    h=deep*np.array([.762,.86,.442,.009])[:,None,None]
    if s.far:q=np.arange(4)[None,:,None]*(pi*.5)
    else:q=np.array([0,.971,1.46,2.06,pi,4.704])[None,:,None]
    p=path+(w*u*np.cos(q)+h*normal*np.sin(q))
    def paint(t,q,p):
        c=wash(shade,light,.244+.62*t+.221*np.sin(q+.11)+.053*np.sin(q*3.+t*5.))
        return c*(1.+(.105*t*np.sin(q*2.-1.33))[...,None])
    s.write(p,paint,stroke=.52 if not flank else .71,**kw)

def frame(s):
    s.label='01  Withers and breastbone'
    def coat(t,q,p):
        z=p[...,2]
        y=p[...,1]+.041*np.sin(q*17+3*z)+.032*np.cos(q*29-3.44*z)
        flank=wash('685657','b7a190',E(.26,.58,y))
        flank=wash(flank,'e1dac4',E(.57,.97,y))
        hackles=wash('524446','85685b',.46+.27*np.sin(17*q+z*4.1)+.21*np.cos(q*30-6*z))
        return wash(flank,hackles,E(.976,1.369,y-.137*z))
    def shape(p,t,q):
        p[...,1]+=(.009*np.sin(13*q+21*t)+.02*np.sin(q*17-11*t))*np.sin(pi*t)
        # The breast tapers into a narrower waist above the hocks.
        p[...,0]*=1+.016*np.cos(9*q+6*t)
        return p
    s.long([(-1.325,1.061,.029,.057),(-1.293,1.008,.265,.283),(-1.153,1.008,.498,.471),
            (-.943,1.037,.651,.632),(-.739,1.019,.707,.674),(-.46,1.041,.658,.617),
            (-.113,1.081,.72,.709),(.224,1.096,.818,.822),(.47,1.070,.857,.833),
            (.731,1.009,.805,.755),(.924,.981,.721,.629),(1.126,.974,.495,.472),
            (1.274,.947,.274,.256),(1.297,.966,.056,.049)],
           coat,n=51,k=3,bias=.076,power=.934,move=shape)
    rng=np.random.default_rng(77)
    # Interleaved flanks. Each mass follows the nearer hip or shoulder.
    for k,(z,cy,rx,ry) in enumerate([(.929,.969,.694,.593),(.684,1.04,.79,.724),
                  (.373,1.082,.838,.793),(.075,1.077,.759,.749),(-.201,1.062,.701,.644),
                  (-.507,1.024,.663,.612),(-.76,1.029,.677,.646),(-1.039,1.012,.578,.545)]):
        s.label='04  Pelt / mantle %02d'%(k+1)
        for j in range(39):
            phi=2*pi*(j+.41*k+rng.uniform(-.247,.247))/39
            a,b=cos(phi),sin(phi)
            out=v(a,b,0)
            u=v(-b,a,0)
            root=v(rx*a,cy+b*ry,z)+Z*rng.uniform(-.071,.087)
            upper=b>.31+.073*z
            breast=b<-.439
            r=rng.uniform(.124,.229) if not breast else rng.uniform(.064,.144)
            length=rng.uniform(.268,.554)*(.69 if k==7 else 1.)
            tail=root+out*r-length*Z+u*rng.uniform(-.139,.146)
            # A hanging skirt folds over the outer legs rather than brushing backwards.
            if not upper and not breast:
                tail+=Y*rng.uniform(-.32,.038)
                if k in (1,2,5,6):
                    tail+=Z*rng.uniform(.013,.256)
            tail[1]=max(.294,tail[1])
            wide=rng.uniform(.084,.176)
            deep=rng.uniform(.050,.109)
            bend=rng.uniform(-.49,.56)
            if s.far and (k+j)%2:continue
            if upper:
                pale,dark=('968071','3f363a') if j%3 else ('806459','483b41')
            elif breast:
                pale,dark=('c8b496','705c53')
            else:
                pale,dark=('fbf3da','a89888') if j%4 else ('e8dec4','928379')
            forelock(s,root-out*.098,tail,wide,deep,pale,dark,u,
                     bow=.059*out+.04*Y,ridge=bend,code=10,flank=True)
    # Small uneven tufts over the loin. Keep the larger planes for the eye to rest on.
    if not s.far:
        s.label='05  Needle undercoat'
        for j in range(219):
            phi=rng.uniform(0,2*pi)
            a,b=cos(phi),sin(phi)
            if b<-.79:continue
            z=rng.uniform(-1.18,1.01)
            r=np.interp(z,[-1.18,-.86,-.55,-.1,.39,.7,1.01],[.49,.69,.661,.73,.845,.772,.576])
            u=v(-b,a,0)
            norm=v(a,b,0)
            p=v(0,1.035+.04*z,z)+norm*r
            dst=p+norm*rng.uniform(.087,.204)-Z*rng.uniform(.207,.44)+u*rng.uniform(-.114,.085)
            dst[1]+=rng.uniform(-.135,.017)
            colors=('b39a82','5a4842') if b>.34 else ('fbf5de','a79279')
            forelock(s,p-.069*norm,dst,rng.uniform(.031,.066),.034,*colors,u,bow=.043*norm,code=10)
    # Close the rump with overlapping fans, avoiding a single circular pole on the silhouette.
    s.label='06  Haunch drape'
    for band in [0,1]:
        for j in range(25):
            a=(j+.55*band)*pi*2/25
            r=v(cos(a),sin(a),0.)
            p=v(0,1.03,-1.088-.147*band)+(.471-.223*band)*r
            end=p+.145*r-Z*rng.uniform(.196,.34)+Y*rng.uniform(-.215,.139)
            colors=('9b7d6e','47393d') if sin(a)>.33 else ('f1e6ce','94816d')
            if not s.far or j%2:
                forelock(s,p+.152*Z,end,.135,.095,*colors,v(-sin(a),cos(a),0),bow=-.038*Z,code=10)

def limbs(s):
    rng=np.random.default_rng(89)
    for i in range(4):
        sign=(i%2)*2-1
        back=i>=2
        x=sign*(.495 if back else .61)
        z=(-.86 if back else .788)+(.049*sign if back else -.053*sign)
        s.label=('3%d  '%i)+('Hind hock' if back else 'Bent forearm')
        bind=dict(code=2+i,pivot=(x,.802 if back else .781,z))
        # The carpal and hock joints point in opposite directions.
        profile=([(1.235,-.04,-.011,.261,.308),(1.001,-.007,.089,.305,.393),
                  (.746,.028,.143,.262,.319),(.555,.044,.063,.203,.238),
                  (.424,.057,-.093,.171,.17),(.327,.058,-.128,.154,.15),
                  (.176,.063,-.023,.16,.173),(.114,.067,.048,.178,.179),(.054,.07,.082,.163,.155)] if back else
                 [(1.304,-.09,-.281,.243,.338),(1.04,-.013,-.21,.304,.361),
                  (.889,.017,-.146,.298,.307),(.645,.03,-.136,.24,.251),
                  (.494,.033,-.071,.218,.202),(.289,.076,.045,.17,.165),
                  (.159,.086,.097,.163,.19),(.098,.089,.117,.202,.199),(.048,.091,.128,.173,.171)])
        def leg(t,q,p):
            y=p[...,1]+.048*np.sin(8*q)+.015*np.cos(17*q)
            return wash(wash('493538','8c7466',E(.096,.462,y)),'e8ddc2',E(.473,.791,y))
        s.ray([(x+sign*g,y,z+w,r,h) for y,g,w,r,h in profile],leg,n=17,k=3,**bind)
        # Shin locks protect the joint. Hair stops short of ebony keratin.
        for j in range(14):
            a=j*2*pi/14
            n=v(cos(a),0,sin(a))
            p=v(x+.04*sign,.59,z-.032)+.172*n
            tip=p+n*rng.uniform(.069,.164)+v(.022*sign,-rng.uniform(.151,.323),.041 if not back else -.035)
            if not s.far or j%2:forelock(s,p-.058*n,tip,.093,.042,'bea591','715650',v(-sin(a),0,cos(a)),bow=.029*n,**bind)
        for j in range(3):
            p=v(x+((.065 if back else .089)*sign)+(j-1)*.122,0,z+(.105 if back else .161)-.037*abs(j-1))
            d=unit(v(.268*(j-1)+.144*sign,0,1))
            toe=.89 if back else 1.
            s.ray([(*(p-.084*d+Y*.104),.022,.037),(*(p+.109*Y),.071,.089),
                   (*(p+.097*d+Y*.093),.071,.084),(*(p+toe*.165*d+.058*Y),.049,.055),
                   (*(p+toe*.22*d+Y*.026),.022,.026),(*(p+toe*.24*d+Y*.012),.001,.003)],
                  lambda t,q,p:wash(wash('241c23','57423d',.59+.35*np.cos(q*2.1)),'1b1821',E(.72,1,t)),n=11,k=2,kind=HORN,**bind)
        if back:
            p=v(x+.126*sign,.236,z-.123)
            s.ray([(*p,.062),(*(p+v(sign*.056,.026,-.121)),.073),(*(p+v(sign*.082,.104,-.21)),.048),
                   (*(p+v(sign*.088,.269,-.284)),.002)],grad('68473e','201a24'),kind=HORN,n=9,k=2,**bind)

def crest(s):
    # Arching tail, with an irregular, deeply cut brush and a hooked tip.
    s.label='09  Tail / forked guard'
    bind=dict(code=6,pivot=(0,1.31,-1.045))
    rng=np.random.default_rng(687)
    s.ray([(.0,1.138,-.94,.217,.203),(.019,1.273,-1.283,.198,.177),(.091,1.497,-1.459,.156,.137),
           (.144,1.741,-1.55,.143,.135),(.135,1.96,-1.529,.103,.087),
           (.071,2.221,-1.442,.049,.042),(.003,2.422,-1.242,.002,.003)],
          two('564348','b0917e'),axis=X,kind=FUR,n=14,k=3,**bind)
    for j in range(24):
        t=j/24.
        n=(-1,1)[j%2]
        base=v(.042+.092*sin(2.5*t),1.292+t*.74,-1.258-.27*sin(2*t))
        tip=base+v(n*rng.uniform(.116,.328),rng.uniform(.23,.55),rng.uniform(-.334,.088)+t*.145)
        if s.far and j%2==0 and j%3:continue
        forelock(s,base,tip,rng.uniform(.053,.112),.057,'bc9577','574447',v(.7*n,0,.314*n-.56),
                 bow=v(n*.026,-.028,-.077),**bind)

def quills(s):
    # Compound guard hairs. Ivory fibres clear the dark sheaths before ending in
    # a translucent brown shaft and a hard near-black tip. A directed flex runs
    # *along* the hair in the shader, with delayed narrow spines between the primaries.
    def lance(base,d,arc,width,axis,sweep,tid,polarity=0,minor=False):
        pale=polarity>0
        shade=polarity<0
        def mineral(t,q,p):
            k=.394+.296*np.cos(q+.12)+.189*np.cos(3*q+t*1.826)+.067*np.sin(5*q-.71)
            if pale:
                root=wash('89736c','e8dec7',k)
                shaft=wash('a48a79','fff4d7',k)
            elif shade:
                root=wash('312a31','715750',k)
                shaft=wash('554141','ba9580',k)
            else:
                root=wash('392f36','876959',k)
                shaft=wash('735349','e4c5a1',k)
            split=E(.29,.66,t+.107*np.cos(2*q+.3)+.11*sin(tid*3.217))
            body=wash(root,shaft,split)
            ivory=.676+.04*sin(tid*2.37) if abs(tid)>=100 else .829 if pale else .74+.061*cos(tid*4.94)
            body=wash(body,wash('211e27','655155',k),E(ivory-.083,ivory+.1,t-.032*np.sin(4*q)))
            return body
        # A subtle convex spine undercuts the upper third of a blade.
        row=[]
        values=[(0,.649),(.205,1),(.443,.803),(.697,.494),(.849,.247),(1,.009)]
        if s.far or minor:values=[(0,.731),(.285,1),(.665,.584),(.852,.28),(1,.007)]
        for t,w in values:
            r=base+t*d+4*t*(1.-t)*arc
            row.append((*r,width*w,width*w*.741))
        opts=dict(n=7 if minor else 9,k=1 if minor else 2,axis=axis,twist=.62*sin(tid*1.46),
            code=7,kind=HORN,weight=sweep,pivot=base,aux=tid,stroke=.81 if minor else 1.12)
        s.ray(row,mineral,**opts)
    # Larger quills form three uneven fans swept along the back, not radial cones.
    rng=np.random.default_rng(9827)
    for k,(z,y,r,length) in enumerate([(.891,.966,.625,1.07),(.656,1.047,.724,1.409),
                            (.31,1.09,.807,1.474),(-.046,1.068,.766,1.238),(-.512,1.021,.64,1.09)]):
        s.label='07  Needle fan / %d'%(1+k)
        for j in range(10):
            theta=(j-4.5)*.247+.062*(-1 if k%2 else 1)+rng.uniform(-.061,.061)
            nx=sin(theta);ny=cos(theta)
            norm=v(nx,ny,0)
            tangent=v(ny,-nx,0)
            origin=v(0,y,z)+r*norm+v(0,-.076,rng.uniform(-.08,.08))
            l=length*rng.uniform(.675,1.123)*(1.-.124*abs(nx))
            jag=rng.uniform(-.155,.148)
            side=nx*(.611+.108*k)+jag*.89
            # The crown is tall and back-brushed in its resting position.
            grow=.32+.074*k+rng.uniform(-.044,.162)
            d=l*unit(v(side,grow*ny+.147,-.92+.217*abs(nx)))
            arc=v(-.026*nx,.027*ny+.035,-.043)+norm*rng.uniform(.035,.097)
            sweep=1.507+.057*ny-.064*k-.155*abs(nx)+rng.uniform(-.189,.087)
            w=rng.uniform(.038,.066)
            tid=10*k+j
            bladeCol=-1 if (tid%5 in (1,2,4)) else 0
            lance(origin,d,arc,w,tangent,sweep,tid,bladeCol)
            if not s.far and (j+k)%3:
                lance(origin+.046*tangent,d*rng.uniform(.687,.958)+.119*tangent,
                      arc+.038*tangent,w*.47,tangent,sweep+.075,tid+.134,bladeCol,True)
            # Soft sheath against the hair roots, with a pale sliver breaking up the dark ridge.
            if not s.far or j%2:
                forelock(s,origin-.14*norm,origin+d*.427+arc*.88+tangent*.027,.111,.053,
                         ('98786b' if bladeCol else 'b2977e'),'493535',tangent,bow=.052*norm,
                         code=7,pivot=origin,aux=tid,weight=sweep*.85)
    for side in (-1,1):
        s.label='08  Lateral barbs '+('R' if side==1 else 'L')
        for k in range(3):
            for j in range(5):
                y=.762+.116*j+.049*k
                z=.878-.498*k-.037*j
                p=v((.597+.084*sin(pi*j/5))*side,y,z)
                if k==2:p[0]*=.904
                a=(j-1.5)*.211+.094*k+.083*sin(j*3.71+k)
                # Level spears, hanging hooked needles and upward flutes.
                d=unit(v(side*(.84+.237*cos(2.31*j+k)),a,-.049-.491*k+.104*sin(9*j+3*k)))
                l=(.785+.194*sin(j*1.81+k*.4)+.021*k)*rng.uniform(.88,1.12)
                if j==4:l*=1.195
                arc=v(side*.037,-.155 if j>=2 else .124,-.087+.065*k)
                tid=side*(55+k*7+j)
                lance(p,d*l,arc,.049+.013*cos(1.985*j),Y,.314+.131*j,tid,1 if k<2 or j%2 else 0)
                if not s.far:
                    lance(p-.029*Y,d*l*.764+v(0,.128,-.065),arc,.021,Y,.41+.127*j,tid+.23,1,True)
        # The longest forward guards sweep down past the ears and flank the mask.
        for j in range(4):
            p=v((.34+.061*j)*side,1.256-.055*j,1.021-.14*j)
            d=v((.633+.067*j)*side,.041+.108*j,.441-.232*j)
            lance(p,d,v(.04*side,.048-.051*j,.0),.041+.006*j,Y,.364+.091*j,side*(84+j),1)

        # The black caps of the primary lances overhang the brow only in a
        # full brace. The shafts nest in pale, fluted scapular sheaths.
        s.label='09  Shoulder lances '+('R' if side==1 else 'L')
        for j,(x,y,z,w,dy,dz,angle) in enumerate([
              (.292,1.482,.851,.089,.456,-1.268,2.58),
              (.508,1.367,.79,.067,.343,-1.113,2.703),
              (.611,1.292,.747,.083,.132,-1.26,2.907),
              (.703,1.125,.64,.064,.257,-1.09,2.744),
              (.658,.939,.829,.067,.273,-.915,2.731),
              (.55,1.416,.428,.072,.615,-1.212,2.227)]):
            delta=sin(1.736*j+side*1.48)
            root=v(side*x,y+.025*delta,z+.029*delta)
            outward=(.191,.467,.537,.812,.474,.711)[j]
            step=v(side*outward,dy+.051*delta,dz*(1.+.048*delta))
            sweep=angle-.036*delta
            tid=side*(101+j)
            axis=v(1,0,0) if j<2 else v(0,1,0)
            arch=v(-.074*side,.09+.047*delta,.007)
            lance(root,step,arch,w,axis,sweep,tid,1 if j>1 and j!=5 else 0)
            forelock(s,root-.092*v(side,.49,.1),root+.518*step+.87*arch,w*1.71,w*1.12,
                     'e1ceb1' if j>1 else 'b08a73','604d45',axis,bow=v(.041*side,.07,.007),
                     code=7,pivot=root,aux=tid,weight=sweep,flank=True)
def mantle(s,head):
    s.label='11  Face / counterflow'
    rng=np.random.default_rng(136)
    # Bowl of creamy fur. A fold of dark hair hangs over the upper lip of
    # the opening, interrupted by untidy flyaways along the mask edge.
    s.orb((0,.962,1.079),(.648,.586,.29),dye('a39581','ded1af'),n=36,r=17,**head)
    for row in range(3):
        count=(33,32,22)[row]
        s.label='1%d  Face / mane'%(row+2)
        for j in range(count):
            a=2*pi*(j+.37*row+rng.uniform(-.241,.274))/count
            c,b=cos(a),sin(a)
            radial=v(c,b,0)
            tangent=v(-b,c,0)
            side=1 if c>=0 else -1
            origin=v(0,.964,1.056+.099*row)+v((.456-.107*row)*c,(.41-.089*row)*b,0)
            reach=(.353-.056*row)*rng.uniform(.681,1.162)
            # Interlocking narrow tufts, drawn back at the sides, hanging under the jaw.
            tip=origin+radial*reach+tangent*rng.uniform(-.091,.086)
            tip+=v(.043*c,.022*b-.242*abs(c)-.114*max(0.,b),.046*row-(.112+.111*abs(c))*(1.-.43*row))
            tip[1]=max(tip[1],.283+.046*sin(j*1.815))
            width=(.129-.019*row)*rng.uniform(.53,1.291)
            if s.far and row!=2 and j%2:continue
            forelock(s,origin-.075*Z,tip,width,.049 if row==2 else .072,
                     'f8f3db' if b>-.37 else 'e2d7bd','97846c' if row!=2 else '66524d',tangent,
                     bow=v(c*.027,.018,.104 if row<2 else .112),ridge=.28*side,**head)
    s.label='15  Face / lashes and beard'
    for i in range(50):
        phi=(i+.39)*pi*2/50
        c,b=cos(phi),sin(phi)
        p=v(.361*c,.959+.344*b,1.255+rng.uniform(-.028,.018))
        tangent=v(-b,c,0)
        radial=v(c,b,0)
        tip=p+v(.126*c,.148*b-.056,.005)+tangent*rng.uniform(-.079,.033)
        if s.far and i%2:continue
        forelock(s,p-.032*radial,tip,rng.uniform(.032,.059),.046,'eee4cc','6e5548',
                 tangent,bow=Z*.097,**head)
    # A brow with an irregular overhang, breaking the perfect circular outline.
    for j in range(24):
        u=(j-11.5)/12
        x=.464*u
        org=v(x,1.489-.152*u*u,1.074)
        dst=v(x*1.23+rng.uniform(-.085,.063),1.217-.164*u*u+rng.uniform(-.051,.088),1.402-.155*u*u)
        if s.far and j%2:continue
        forelock(s,org,dst,rng.uniform(.026,.079),.052,
                 'efe6cf' if j%3 else 'e9d8b7','98846d',X,bow=v(.019,.063,.05),**head)
    # Cheek whiskers grow in short groups, leaving the sensor holes open.
    if not s.far:
        for side in [-1,1]:
            for j in range(13):
                a=.17*(j-6)
                p=v(side*(.33+.04*cos(a)),.941+.278*sin(a),1.285)
                end=p+v(side*rng.uniform(.152,.37),.147*sin(a)-.024,.02+rng.uniform(-.028,.068))
                s.ray([(*p,.013),(*(.47*p+.53*end+Y*.042+Z*.059),.011),(*end,.0008)],
                      grad('66504c','e8dcc2'),axis=Y,n=5,k=2,stroke=.32,**head)


    # A second layer combed *around* the jaw. Most locks point down behind
    # the chin. Approach the cheek off-axis so the collar is not a rosette.
    s.label='15b  Cheek fringe'
    for side in (-1,1):
        for j in range(17):
            u=(j+.59)/17
            a=1.275-u*2.35
            p=v(side*(.325*cos(a)),.964+.313*sin(a),1.23)
            dest=v(side*(.326*cos(a)+.074+.12*(1-u)+rng.uniform(-.042,.044)),
                   .965+.334*sin(a)-rng.uniform(.143,.309),
                   1.342+rng.uniform(-.094,.036))
            axis=v(cos(.61*a),-.12,0)
            forelock(s,p,dest,rng.uniform(.049,.118),.058,'efe4cf','867164',axis,
                     bow=v(.059*side,.016,.128),ridge=.29*side,**head)
    for j in range(11):
        side=(j-5)/5.
        p=v(.196*side,.655+.11*side*side,1.232)
        dst=v(.289*side+sin(j)*.026,.388+.129*side*side+.047*sin(j*17),1.153+cos(j)*.061)
        forelock(s,p,dst,.077,.053,'e7d6b6','856c5d',X,bow=v(.012,.0,.131),**head)

def mask(s,head):
    s.label='16  Red sensor / fluted mask'
    org=v(0,.973,1.259)
    rad=v(.332,.319,.293)
    # Deep central opening and two uneven pairs receding over the cheeks.
    angles=[(.024,.034,.079,1.14),(-.668,-.297,.061,.967),
            (.64,-.374,.058,1.06),(-.506,.561,.061,.96),(.467,.57,.063,1.11)]
    holes=[]
    for x,y,r,squish in angles:
        u=v(x,y,sqrt(1-x*x-y*y))
        normal=unit(u/rad)
        t=unit(np.cross(Y,normal))
        up=np.cross(normal,t)
        holes.append((org+rad*u,normal,t,up,r,squish))
    def dimple(p):
        for at,n,u,k,r,f in holes:
            off=p-at
            rr=np.sqrt((off@u)**2+((off@k)/f)**2)/r
            core=E(1.301,.707,rr)*E(-.146,-.01,off@n)
            p-=n*core[...,None]*.075
        p[...,2]-=.051*E(.174,.073,np.linalg.norm(p-v(.0,.771,1.46),axis=-1))
        return p
    def shell(t,q,p):
        x,y,z=(p[...,i] for i in range(3))
        g=wash('521f29','9d4040',E(1.221,.866,y))
        g=wash(g,'4a1e2a',E(.862,.698,y))
        g=wash(g,'401f29',E(1.42,1.248,z))
        stain=.87+.063*np.cos(12.6*x+28.13*y)+.044*np.sin(q*31+t*4)+.037*np.sin(q*9-t*13)
        return g*stain[...,None]
    s.orb(org,rad,shell,n=68,r=43,warp=dimple,kind=SKIN,**head)
    s.label='17  Red sensor / five pits'
    for i,(at,n,u,k,r,f) in enumerate(holes):
        N=s.n(23,13)
        a=2*pi*np.arange(N)[None,:]/N
        ring=curve([(-.061,1.58),(-.014,1.412),(-.006,1.172),(-.004,1.081),(-.008,.99),
                    (-.041,.871),(-.059,.621),(-.059,.012)],s.n(2,1))
        h=ring[:,0,None]+.0027*np.sin(4*a+.2*i)
        extent=ring[:,1,None]*r*(1.+.027*np.sin(3*a+i*2)+.016*np.cos(a*6))
        surface=at+n*h[...,None]+(u*np.cos(a)[...,None]+k*f*np.sin(a)[...,None])*extent[...,None]
        def edge(t,q,p):
            outer=wash('4f1821','ac5345',.39-.446*np.sin(q))
            return wash(outer,'0e0a14',E(.308,.608,t))
        s.write(surface,edge,kind=SKIN,cap=False,**head)
        s.orb(at-n*.049,(r*.93,r*f*.94,.014),dye('251320','0a0910'),
              basis=np.column_stack((u,k,n)),n=18,r=8,kind=INK,**head)
        if not s.far:
            # Very slight creases arc from the sensory canals.
            for sign in [-1,1]:
                for j in range(2):
                    base=u*r*(1.28+j*.194)*sign
                    path=[]
                    for t in [0,.18,.5,.853,1]:
                        vtx=base+k*(.58-t*(1.57+.29*j))*r*f+sign*u*.009*sin(pi*t)
                        pt=org+rad*unit((at+vtx-org)/rad)+n*.001
                        path.append((*pt,.0007+.0027*sin(t*pi)))
                    s.ray(path,'511f29' if j==0 else '733336',n=5,k=1,axis=u,kind=SKIN,stroke=.28,**head)
    s.label='18  Maw / hard rim and throat'
    # A small recessed opening instead of a painted smile, with a lower
    # hinge. The teeth stay inside the collar as it bares its jaw.
    N=s.n(32,16)
    a=2*pi*np.arange(N)[None,:]/N
    # Elliptical flared rim with a hollow inner lining.
    ridge=curve([(1.278,1.34),(1.387,1.286),(1.462,1.196),(1.495,1.041),(1.501,.952),
                 (1.477,.898),(1.449,.788),(1.419,.58),(1.407,.01)],s.n(2,1))
    cross=ridge[:,1,None]
    x=.132*np.cos(a)*cross*(1.+.127*np.sin(a))
    y=.762+.088*cross*np.sin(a)-.009*np.cos(a*2)
    z=ridge[:,0,None]+.022*cross*np.sin(a)-.013*cross*np.cos(a)**2
    def lip(t,q,p):
        return wash(wash('59242c','a75447',E(.5,-.9,np.sin(q))),'180f19',E(.356,.629,t))
    s.write(V(x,y,z),lip,kind=SKIN,aux=1,cap=False,**head)
    s.orb((0,.761,1.444),(.112,.068,.018),'190e17',n=20,r=9,kind=INK,aux=1,**head)
    # Dark gum beneath the bridge, a broken ring of ivory rather than a grin.
    for j in range(8):
        x=(j-3.5)/3.5
        pos=v(x*.102,.822-.034*x*x,1.49-.023*x*x)
        height=.038+.018*abs(x)+(.031 if j in (1,6) else 0)
        s.ray([(*pos,.016,.014),(*(pos+v(-.003*x,-.01,.001)),.015,.014),
               (*(pos+v(-.013*x,-height,-.011)),.001,.002)],grad('947258','fff1bf'),n=7,k=1,kind=HORN,aux=3,**head)
    for j in range(6):
        x=(j-2.5)/2.5
        pos=v(x*.099,.702+.026*x*x,1.454-.011*x*x)
        s.ray([(*pos,.013,.011),(*(pos+v(-.004*x,.008,.001)),.012,.009),
               (*(pos+v(-.009*x,.019+.014*abs(x),.008)),.001,.002)],
              grad('846258','e6daae'),n=7,k=1,kind=HORN,aux=2,**head)

def piercer(s):
    frame(s)
    limbs(s)
    crest(s)
    quills(s)
    head=dict(code=1,pivot=(0,1.,.755))
    mantle(s,head)
    mask(s,head)
