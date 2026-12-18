"""Shingled fringe with a closed dark hairline under the rim."""
from Bench import *
from Skull import depth
def mass():
    u=np.linspace(-pi,pi,109,endpoint=False)[None,:]
    a=np.abs(u)
    p=spline([(0.,118.,110.,106.,119.),(.16,141.,148.,136.,151.),(.45,182.,173.,157.,183.),
              (.68,215.,179.,158.,188.),(.90,240.,173.,155.,178.),(1.,243.,166.,151.,166.),
              (1.,240.,157.,146.,146.),(.95,214.,145.,117.,127.)],3)
    v,h,w,fr,re=[row[:,None] for row in p.T]
    behind=soft(1.373,2.43,a)
    temple=soft(.38,1.25,a)
    y=h+v**1.55*(-80.+89.*temple+84.*behind)+4.5*np.sin(u*7.+.47)*v**1.35
    d=mix(fr,re,soft(.23,2.21,a))
    z=d*signed(np.cos(u),.892)-3.2-4.*behind+57.*soft(.69,1.,v)*behind
    x=w*signed(np.sin(u),.888)*(1.-.153*soft(.81,1.,v)*behind)
    # Return inward to the actual skin under the occipital lock tips.
    t=np.linspace(0,1,len(p))[:,None]
    z+=71.*soft(.81,1.,t)*behind
    g=1.-.095*v**2+.023*np.cos(12.*u)
    grid('Roots • wrap at nape',parallel(x,y,z),color('45342d',g),36,.25,HAIR,loop=True)
def lock(name,path,shade='514038',n=13,k=3,guide=(0,0,1),ink=.58):
    def finish(c,p,a,t):
        wash=.942+.052*np.sin(t*pi)+.038*np.sin(a*2.+1.88*t)+.043*np.sin(a*3.-.452*t)
        wash+=.041*soft(.73,1.,t)
        # Paired light and dark locks travel with each broad tuft, avoiding
        # parallel engraved lines across the full cap.
        theta=a+.142*np.sin(5.342*t)+.39*np.sin(t*2.91+.74)
        grain=.073*soft(.662,.984,np.cos(3.*theta))-.062*soft(.61,.985,np.cos(3.*theta+.83))
        wash*=1.+grain*soft(.12,.41,t)*soft(1.,.843,t)
        if name.startswith('Nape'):
            bend=.161*np.cos(6.176*t+.84)+.085*np.cos(a*2.676+.507*t)
            wash*=.83+.113*soft(.163,.61,t)+.101*np.cos(a*2.+bend)
            wash+=.115*soft(.76,1.,np.cos(a*3.+bend))*soft(.18,.52,t)*soft(1.,.72,t)
        return c*wash[...,None]
    def fluted(p,a,t):
        # The spine carries the original bend. Bias each cross-section to a
        # soft off-centre blade, with one crease along the following flank.
        w=p.mean(1,keepdims=True)
        u=a+.19*np.sin(5.34*t)+.38*np.sin(t*3.1+.74)
        d=soft(.19,.82,t)*(.031-.117*soft(.697,.96,np.cos(3.*u+.71)))
        return w+(p-w)*(1.+d)[...,None]
    return sweep(name,path,shade,36,ink,HAIR,seg=n,k=k,guide=guide,power=.844,paint=finish,fn=fluted)
def frontal():
    # The gaps reveal the inner halves of the short gray brows. Three low
    # tips break up the central lock; the brow reveal is intentionally uneven.
    locks=[
        ('Outer fan • L','493831',[(123,117,26,13),(126,167,26,14),(132,207,22,15),(139,248,13,8),(148,270,.35,.21)]),
        ('Outer fan • R','493934',[(-122,120,25,12),(-129,178,22,14),(-132,214,20,12),(-133,246,11,8),(-142,271,.35,.24)]),
        ('Pewter gap • L','56433a',[(87,112,23,13),(92,164,23,13),(101,200,19,9),(109,224,8,5),(120,246,.2,.15)]),
        ('Pewter gap • R','58433a',[(-84,104,26,13),(-96,173,21,12),(-106,213,15,9),(-114,226,7,5),(-117,249,.2,.14)]),
        ('Swept crown • L','534038',[(26,117,34,17),(29,166,28,16),(32,203,21,11),(34,234,11,7),(30,256,.3,.18)]),
        ('Swept crown • R','503c33',[(-49,117,25,11),(-48,159,21,14),(-46,193,13,11),(-43,223,7,5),(-41,241,.2,.2)]),
        ('Median • R','57433a',[(-28,94,21,14),(-27,165,23,16),(-24,214,18,12),(-20,240,12,6),(-17,269,.25,.18)]),
        ('Median • L','503f37',[(3,104,29,14),(8,166,27,14),(7,211,21,12),(4,245,14,8),(1,281,.23,.22)]),
        ('A sliver • L','524039',[(15,112,18,10),(28,160,19,12),(46,203,8,6),(42,231,.19,.15)]),
        ('A sliver • R','4c3933',[(-100,143,15,10),(-101,167,18,11),(-107,210,13,10),(-111,244,6,5),(-115,261,.27,.18)]),
        ('Plane • L','493833',[(126.,139.,15.,10.),(132.,187.,21.,16.),(131.,236.,17.,15.),(131.,264.,11.,7.),(129.,279.,.34,.2)])]
    for j,(name,color,points) in enumerate(locks):
        p=[]
        for i,(x,y,w,d) in enumerate(points):
            h=i/(len(points)-1)
            z=depth(x,y)+7.5+(.54*d if j in (6,7,10) else .33*d)+2.5*sin(pi*h)
            p.append([x,y,z,w,d,-.225*copysign(1,x) if abs(x)>86 else 0.])
        o=lock(name,p,color,k=4,n=17)
        # Thin sub-locks emerge at an oblique angle and meet their parent at
        # the root. Vary curl direction, taper and length across the parting.
        if j in (0,2,3,4,5,6,7,10):
            h=np.asarray(p)
            drift,tip,extra={0:(-4.,8.,8.),2:(1.,6.,4.),3:(2.,-6.,3.),4:(-2.,-6.,-4.),
                         5:(1.,4.,10.),6:(-.5,-7.,7.),7:(.77,6.8,-5.),10:(-1.,-5.,7.)}[j]
            r=h[-4:].copy()
            r[:,0]+=[0.,drift,drift+.34*tip,tip]
            r[:,1]+=[-4.,4.,-2.,extra]
            r[:,2]+=.85*r[:,4]+[.0,.38,1.24,1.21]
            r[:,3]=[4.7,6.08,3.53,.084]
            r[:,4]=[2.91,2.78,2.43,.117]
            lock('Parting %d'%j,r,('5a4336','614a3c','533e32')[j%3],k=3,n=9,ink=.214)
def sides():
    for s in (-1,1):
        for j,(path,c) in enumerate((
            ([(138.,151.,61.,18.,19.),(145.,211.,73.,21.,21.),(150.,260.,72.,16.,15.),
              (143.,287.,70.,7.7,9.),(137.,305.,63.,.21,.31)],'4a3833'),
            ([(144.,179.,46.,16.,18.),(157.,231.,42.,20.,20.),(159.,261.,42.,14.,15.),
              (153.,280.,46.,7.,7.),(147.,298.,41.,.3,.4)],'554037'),
            ([(138.,213.,28.,17.,11.),(164.,238.,22.,18.,14.),(165.,253.,21.,13.,11.),
              (163.,268.,20.,7.,7.),(153.,282.,20.,.2,.2)],'4c3b35'),
            ([(146.,196.,-24.,20.,16.),(168.,239.,-31.,25.,19.),(169.,256.,-43.,21.,14.),
              (165.,275.,-49.,11.,7.),(159.,290.,-55.,.26,.16)],'483531'),
            ([(155.,211.,-55.,22.,13.),(166.,245.,-65.,24.,17.),(165.,271.,-74.,16.,11.),
              (162.,300.,-72.,9.,8.),(155.,317.,-76.,.35,.24)],'513c34'),
            ([(137.,228.,-69.,20.,16.),(151.,264.,-80.,25.,18.),(155.,294.,-80.,19.,13.),
              (150.,317.,-68.,11.,9.),(146.,335.,-67.,.32,.24)],'45342e'))):
            q=np.array(path)
            q[:,0]*=s
            q[:,1]+=(.55 if s>0 else -.55)*(4.*sin(j*1.49))*np.linspace(0.,1.,len(q))
            lock('Sideburn %d %d'%(s,j),q,c,k=3,n=14,guide=(s,0,.1))
        path=np.array([(148.,228.,-41.,11.,10.),(160.,261.,-44.,17.,14.4),
                       (161.86,286.,-44.,13.54,12.),(155.7,308.,-37.,8.64,7.72),
                       (148.,333.,-28.,.27,.29)])
        path[:,0]*=s
        lock('Behind helix',path,'4b3831',n=14,k=3,guide=(s,0,.1))
        path=np.array([(146.,226.,-66.,9.,12.),(156.,260.,-61.,14.,18.4),
                       (154.8,287.,-53.,11.54,15.),(149.56,319.,-49.,9.64,8.72),
                       (139.,345.,-47.,.27,.29)])
        path[:,0]*=s
        lock('Under helix',path,'534035',n=12,k=3,guide=(s,0,.1))
def foil():
    # A short dark return under the angled nape tips. In profile this keeps
    # the layers seated against the occiput without a hard same-height fringe.
    a=np.linspace(-1.528,1.528,91)[None,:]
    pts=spline([(244.,134.,121.),(279.,142.,112.),(309.,146.,111.),(338.,136.,96.),
                (357.,123.,77.),(369.,108.,64.),(370.,99.,43.),(351.,87.,35.)],3)
    y,x,z=[q[:,None] for q in pts.T]
    y=y+soft(286.,369.,y)*(3.*np.sin(a*17.3)-1.9*np.cos(a*23.5)-7.-34.2*soft(.802,1.474,abs(a)))
    x=x*np.sin(a);z=-z*np.cos(a)-31.-4.67*soft(286.,358.,y)*soft(.88,1.49,abs(a))
    c=color('42302c',1.-.061*soft(326.,379.,y)+.037*np.cos(22.*a))
    grid('Nape • occipital return',parallel(x,y,z),c,36,.126,HAIR,flip=True)
def nape():
    # Length, flow and widths follow three larger nested masses. Viewed
    # from the side these clear the ear and descend towards the nape.
    for layer,count in ((0,11),(1,10)):
        for j,a in enumerate(np.linspace(-1.178,1.18,count)):
            if not layer:
                drift=(-.011,.044,.092,-.063,-.109,.073,.056,.024,-.078,-.052,-.016)[j]
                y=(341.,359.,378.,360.,384.,369.,392.,378.,354.,366.,346.)[j]
            else:
                drift=.041*sin(j*.862)+.043*sin(j*2.48+1.44)
                y=(350.,368.,361.,386.,384.,372.,385.,364.,372.,357.)[j]
            w=30.64+5.89*cos(1.135*j)+1.7*sin(j*.96)
            d=179.+6.4*cos(j*3.051+layer*pi)+.87*sin(j)
            q=[]
            for h,b,r,g,t in ((210.,166.,.62,.84,.0),(247.,d+1.,1.,1.,.185),
                             (281.,d-6.,.91,.87,.496),(y-40.,d-22.,.795,.711,.754),
                             (y-21.,d-34.,.359,.381,.935),(y,d-48.+7.*sin(j),.009,.008,1.)):
                b-=(24.4+5.*t)*layer+4.4*abs(a)*soft(.45,.88,t)
                b+=13.*abs(a)*soft(.41,.88,t)
                a0=a+drift*t+(.024+.023*layer)*sin(pi*t+.734*j)
                q.append([b*sin(a0),h,-b*cos(a0)-11.-23.*layer*(1.-t),
                          w*r,(18.+layer*3.)*g])
            shade=('4c3933','4e3b33','513c34','48352e','534037','4a3932')[(j+4*layer)%6]
            lock('Nape %d %d'%(layer,j),q,shade,k=4,n=15,guide=(sin(a),0,-cos(a)),ink=.23 if layer else .336)
    # Break the outline sparingly. Roots are inside the dark nape foundation.
    for j,(a,u,v,w) in enumerate(((-.861,.102,365.,13.),(-.339,-.09,351.,13.2),(.027,.047,378.,12.5),
                          (.431,-.026,368.,10.45),(.695,-.084,381.,11.4))):
        q=[]
        for h,d,t,r,g in ((241.,166.,0.,.471,6.),(280.,187.,.27,.948,10.),
                    (v-51.,175.2,.72,.81,8.9),(v-17.,154.,.94,.52,5.72),(v,141.,1.,.019,.063)):
            b=a+u*t*t
            q.append([d*sin(b),h,-d*cos(b)-13.,w*r,g])
        lock('Nape • flick %02d'%j,q,('5a4337','584237','534037')[j%3],k=2,n=9,guide=(sin(a),0,-cos(a)),ink=.159)
def make():
    start=mark()
    mass();frontal();sides();foil();nape()
    at(start,'Head')
    # On a deep stride the nape reaches the raised collar before the rest of
    # the head. Anchor the last 35 mm softly toward the collar. This keeps the
    # crown rigid while the ends lag, without changing the neck animation.
    for o in items(start):
        x,y,z=o['p'].T
        near=soft(-51.,-97.,z)
        tip=soft(335.,392.,y)
        swing=near*(.357*soft(303.,370.,y)+.118*tip)
        if np.max(swing)<.004:continue
        o['p'][:,1]-=near*7.53*tip
        o['weights']={'Head':1.-swing,'Chest':swing}
