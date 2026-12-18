"""Fine uneven fringe with a partial crown underneath and two weighted tails."""
from Kit import *
from FormStudy import depth
TONE=['ebd778','f7ea92','e3cd67','f1e084','ebe380','f8ee9c']
def filament(name,path,c,group,k=3,seg=12,groove=.968,ink=.54,flat=False):
    def tone(base,p,a,t):
        g=np.sin(3*a+.17*np.sin(4.*t))*.032+np.sin(a*7-.6*t)*.017
        crease=gap(np.cos(a),.323,.18)*.063
        value=(.834+.187*soft(.0,.783,t))*(1+g-crease)
        return color(base,value)
    return tube(name,path,c,8,ink,group,k=k,seg=seg,paint=tone,power=groove)
def wire_lock(o,az,c='b4984b',w=.5,cut=(.22,.89),count=5):
    h,m,_,_=o['layout']
    if h<4:return
    col=az%m
    p=o['p'].reshape(h,m,3)[:,col]
    N=normalise(o).reshape(h,m,3)[:,col]
    t=np.linspace(0.,1.,h)
    q=(t>=cut[0])&(t<=cut[1])
    if np.count_nonzero(q)<3:return
    a=w*(.014+.98*np.sin(np.linspace(0.,pi,len(t[q])))**.58)
    g=p[q]+N[q]*.125
    wire('Fine • strand glint',np.column_stack((g,a)),c,group=o['group'],kind=4,k=1,seg=count)
def crown():
    # The hidden lower scalp folds around the occiput into the short nape.
    a=np.arange(76)[None,:]*2.*pi/76
    v=np.linspace(0.,1.,28)[:,None]
    front=np.cos(a)
    taper=soft(.88,-.53,front)
    yend=115.+176.*taper+13.*np.sin(a*3.)**2*soft(.72,.26,front)
    y=68.+(yend-68.)*v
    rad=soft(58.,165.,y)
    r=101.+42.*rad-31.*soft(218.,320.,y)
    rz=116.+34.*rad-52.*soft(212.,318.,y)
    X=r*np.sin(a)
    Z=-10.+rz*front
    # Keep a small socket for the ears. The two cheeks remain exposed.
    socket=soft(.31,.11,abs(front-.028))*soft(190.,225.,y)
    X*=1.-.168*socket
    taper=1.-.096*soft(.93,1.,v)
    tone=color('d4ca75',.963+.027*np.sin(17.*a)*np.sin(v*pi))
    grid('Fitted crown',cross((X*taper,y,Z*taper)),tone,8,.48,FRINGE,loop=True)
    # Nape growth connects to the scalp along a staggered fan. Tuck the
    # final stroke under each tie instead of extruding a straight comb of fins.
    for s in (-1,1):
        for j in range(8):
            t=.15+j*.183
            xt=126.*sin(t)
            z=-16.-133.*cos(t)
            m=(j+2.5)*.087
            path=[(xt*.86,185.,z+7.,23.,15.),(xt+7.,231.,z+7.,25.,15.4),
               (mix(xt,89,.22),254.-1.13*j,mix(z,-118.,.36),19.,13.),
               (mix(xt,88,.68),277.-.65*j,mix(z,-110.,.695),13.4,10.),
               (86.5+7.12*sin(j),300.+2.78*sin(4.*j),-93.-8.*sin(1.7*j),3.,3.),
               (89.,310.,-93.,.32,.47)]
            o=filament('Sweep to tie',onside(path,s),'d7c568' if j%2 else 'dace72',FRINGE,k=2,seg=9,ink=.34)
        # The temple hair grows behind the pinna. Its hem turns over
        # the calvarium and disappears obliquely into the two leather ties.
        t=np.linspace(0.,1.,14)[:,None]
        v=np.linspace(0.,1.,17)[None,:]
        x=121.-32.*t**1.57-14.6*v+5.62*np.sin(pi*t)
        y=177.+v*22.+t*(93.+5.*v)-2.3*np.sin(pi*v)
        z=7.5-59.*v-t*(8.4+25.*v)-23.9*t**4
        wing=cross((s*x,y,z))
        shade=.779+.171*soft(.04,.772,t)+.044*np.sin(24.*v-2.27*t)
        grid('Tuck behind ear',wing,color('e2d578',shade),8,.32,FRINGE,flip=s<0)
        locks=[
            [(115,169,11,13,9),(118,207,4,12,8),(117,235,3.2,11,7.6),
              (111,252,3,9.3,6.4),(102.,263.,-11.,5.,4.),(93.8,269.1,-22.,.34,.28)],
            [(118,169,-6,12,11),(123.4,212,-8.,14.,11.3),(121.,240.,-10.,13.,10.9),
              (112.4,259.,-16.,11.78,8.7),(102.,273.,-26.,7.83,4.1),(91.,283.,-49.,.17,.22)],
            [(124.,190.,-28.,17.,12.),(126.,222.,-24.6,15.2,11.8),(125.,249.,-27.5,15.,12.2),
              (117.,271.,-42.,12.,9.2),(108.,283.,-59.,8.,5.),(88.,301.,-73.,.61,.62)],
            [(124,187,-42,15,14),(127,220,-41,14,13),(117,247,-43,13,11),
              (110.,277.,-50.,13.,10.),(100.,296.,-73.,11.,8.),(92.,311.,-93.,3.,3.)],
            [(111.,163.,-63.,12.,11.),(123.,215.,-62.,19.,14.),(115.,250.,-61.,17.1,11.),
              (107.,279.,-69.,13.,12.),(98.,298.,-80.,9.,7.),(88.,313.,-96.,.25,.31)],
            [(103.,163.,-82.,14.,12.),(114.,208.,-80.,15.,11.),(118.,243.,-85.,13.,11.),
              (109.,278.,-89.,13.,11.),(99.,298.,-96.,7.,8.),(87.,311.,-98.,1.,1.)]]
        for j,arc in enumerate(locks):
            o=filament('Nape sweep',onside(arc,s),['ddd277','e6d57a','f7e78b','ecdb79','eddf84','dbcb70'][j],
                       FRINGE,k=3,seg=11,ink=.414)
            wire_lock(o,2*s+4,'fff2b4' if j%2==0 else 'b7a75d',.4 if j%2==0 else .33,(.38,.869))
        o=filament('Nape point',onside([(109.,247.,-7.,6.3,5.5),(103.,259.,-10.,7.6,6.5),
              (103.,269.,-23.,6.3,4.1),(94.,275.,-31.,.3,.48)],s),'f2df80',FRINGE,k=3,seg=9)
        wire_lock(o,4+s,'bcaa54',.366,(.091,.859))
        arc=[(118.,198.,-19.,9.,6.),(132.,227.,-26.,10.1,6.7),(134.,246.,-36.,8.9,5.6),
             (129.,255.,-45.,5.6,4.3),(125.,263.,-62.,1.69,1.13),(119.,266.,-65.,.24,.24)]
        o=filament('Layer over nape',onside(arc,s),'e6d779',FRINGE,k=3,seg=9)
        wire_lock(o,4+s,'f9efa2',.49,(.164,.852))
def fringe():
    # Individually drawn changes of direction. Each tuft starts under the
    # sweatband, lying over the frontal dome while its tip leaves the skin.
    ribbons=[
     [(-9.,67.,9.,7.),(-11.,107.,8.,5.),(-17.,136.,6.1,3.3),(-22.,159.,3.45,2.3),(-25.5,176.,.18,.28)],
     [(14.,68.,13.,8.),(20.,103.,12.,7.1),(26.,145.,7.,4.3),(30.,164.,3.7,2.8),(35.9,178.,.12,.26)],
     [(-29.,76.,13.,9.),(-32.,116.,12.,7.1),(-43.,143.,9.,6.),(-52.,159.,4.2,3.1),(-64.2,170.3,.12,.2)],
     [(-48.,73.,18.,10.),(-54.,115.,16.,10.4),(-62.,143.,11.7,5.9),(-73.,156.,5.,3.8),(-85.6,166.1,.17,.24)],
     [(-69.,74.,19.,10.),(-79.,113.,18.,10.),(-87.,148.,14.,8.9),(-91.,162.,6.3,4.9),(-89.78,181.,.17,.27)],
     [(34.,76.,15.,9.),(39.,105.,15.,8.),(45.,133.,9.7,6.2),(49.,150.,4.3,3.8),(53.,163.,.14,.26)],
     [(46.,79.,17.,9.),(61.,112.,18.,9.8),(66.,134.,12.7,7.5),(72.5,148.,6.2,3.2),(76.,164.,.17,.18)],
     [(57.,77.,18.,11.),(74.,118.,17.,10.),(86.,151.,10.,8.),(96.,165.,6.,3.),(102.5,179.,.21,.2)],
     [(68.,91.,11.,7.),(87.,117.,17.,10.),(100.,135.,11.2,6.),(112.,149.,4.6,3.),(119.,154.,.13,.1)],
    ]
    for j,path in enumerate(ribbons):
        high=13.+4.*sin(2.*j)+(5.86 if j==2 else 0.)
        pts=[]
        for i,(x,y,w,d) in enumerate(path):
            z=depth(x,y)+high+(.46*d if i<3 else -5.)
            if i==0:z-=17.
            pts.append((x,y,z,w,d))
        o=filament('Fringe %02d'%j,pts,TONE[j%len(TONE)],FRINGE,k=4,seg=13,ink=.462)
        wire_lock(o,j%2+1,'fcf7bc' if j%2 else 'b2a558',.493 if j%2 else .29,cut=(.22,.813))
    for j,path in enumerate([
       [(-21.,106.,3.6),(-28.,145.,2.8),(-39.,165.,1.67),(-46.,177.,.19)],
       [(14.,113.,2.72),(21.,146.,2.13),(26.45,165.,.93),(27.5,175.,.09)],
       [(33,97,4.24),(40,114,3.26),(43,145,1.7),(40,155,.21)],
       [(-74,104,5.),(-69,130,2.4),(-66,147,1.4),(-63,151,.09)],
       [(80,122,4.2),(93,137,3.14),(108,154,1.28),(129,162,.084)]]):
        pts=[(x,y,depth(x,y)+18.-.013*(y-149)**2,w,max(.11,w*.772)) for x,y,w in path]
        filament('Fine • wisp',pts,'f8edaa',FRINGE,k=3,seg=8,ink=.41)
    # Secondary tips are splayed away from the parent swatch. Their
    # first sections stay in the root beneath the brim.
    for j,arc in enumerate([
       [(-1.,100.,6.3),(-4.,126.,4.2),(-6.,149.,1.61),(-5.3,163.3,.1)],
       [(-24.,118.,4.83),(-25.,139.,4.3),(-30.,155.,2.27),(-36.5,166.1,.12)],
       [(26.,106.,5.28),(29.,136.,4.91),(37.,162.,2.11),(39.4,173.2,.16)],
       [(52.,106.,4.31),(51.,130.,4.53),(56.5,147.5,1.76),(63.1,158.7,.12)],
       [(68.,111.,6.7),(76.,144.,5.3),(84.6,159.,2.7),(89.7,175.8,.07)],
       [(-53.,118.,7.),(-60.,144.,6.48),(-72.2,166.,2.8),(-84.,177.8,.1)]]):
        pts=[(x,y,depth(x,y)+12.+3.*sin(.049*y+j),w,w*.972,.31*sin(i+j)) for i,(x,y,w) in enumerate(arc)]
        filament('Wick of fringe',pts,TONE[(j+4)%6],FRINGE,k=4,seg=9,ink=.46)
    for s in (-1,1):
        for j,arc in enumerate([
          [(75,85,86,22,12),(95,134,97,20,12),(106,171,86,12,10),(103,192,92,7.2,5),(98.,209.,102.,.11,.2)],
          [(92,105,68,24,13),(107,152,88,23,15),(113,180,80,15,13),(110.,211.,86.,8.2,6.),(104.8,240.,89.,.31,.18)],
          [(103,129,52,19,14),(123,163,58,18,14),(129,194,44,13,11),(122,210.2,41,8,8),(119.8,223.7,44,.3,.22)],
          [(111,130,25,18,16),(125,163,22,21,14),(131,178,21,16,14),(129,199,23,6,7),(121,209,30,.17,.25)],
          [(97,122,87,7,6),(111,153,99,8,6),(115,176,96,4,4),(102,217,101,.15,.1)],
          [(99,113,93,8,5),(101,133,109,6,5),(115,155,94,3.6,3.),(136.,166.,67.,.112,.1)]
          ]):
            arc=onside(arc,s)
            pts=[(x,y+sin(i+j*3.+s*1.)*i,z,w,d) for i,(x,y,z,w,d) in enumerate(arc)]
            o=filament('Frame lock',pts,TONE[(2*j+1+s)%len(TONE)],FRINGE,k=3,seg=13,ink=.482)
            if j<3:wire_lock(o,s,'ac9f51' if j==2 else 'fff2b6',.422)

def tails(s):
    j=len(data)
    # The spine of each section is shared with the sway controls.
    pts=np.array([(78,242,-74,29,29),(85,275,-83,30,27),(90,310,-92,14,15),(97,338,-109,17,21),(112,392,-138,25,28),(121,472,-161,30,32),(129,554,-177,32,27),(130,641,-188,32,24),(123,702,-179,24,21),(108,762,-163,13,12),(98,794,-146,5,5),(87,812,-122,.18,.2)],dtype='d')
    pts[:,0]+=3.7*np.sin(soft(330,816,pts[:,1])*6.1+s)*soft(307,492,pts[:,1])
    pts[:,0]*=s
    # The two tails drift in an uneven arc, never at rest against the hem.
    pts[:,0]+=s*soft(478,812,pts[:,1])*(2.2 if s<0 else -7.2)
    pts[:,2]+=soft(425,812,pts[:,1])*(-14.6 if s<0 else -4.45)
    main=filament('Sheaf',pts,'ebe28c',TAIL,k=4,seg=20,ink=.671,groove=.87)
    for i,(a,size,end,dx,dz) in enumerate([
       (0,.45,-23.,16.,11.),(.83,.47,-56.,32.,-5.),(1.39,.36,-8.,16.,23.),(2.29,.44,-12.,5.,-2.),
       (3.,.55,18.,-19.,-11.),(3.83,.496,-10.,-23.,-5.),(4.71,.31,-68.,-17.,-18.),(5.37,.47,-31.,-24.,-9.)]):
        q=pts[2:].copy()
        v=soft(305.,800.,q[:,1])
        turn=a+.463*np.sin(v*4.37+.36*s+a)+.55*v
        q[:,0]+=s*(.81*q[:,3]*np.sin(turn)+(dx+1.46*i)*v**2.65)
        q[:,2]+=.807*q[:,4]*np.cos(turn)+dz*v**2.5
        q[:,1]+=end*v**2
        q[:,3:5]*=size*(1.-.154*v[:,None])
        q[0,3:5]*=.32
        q[-1,3:5]=.21
        o=filament('Tail ribbons',q,color(TONE[i%len(TONE)],1.018),TAIL,k=3,seg=11,ink=.472)
        wire_lock(o,int(a*11./(2*pi))*(1 if s>0 else -1),'faf5bd' if i%2 else 'b6a85f',.521 if i%2 else .378,(.118,.972))
        if i in (1,3,5,7):
            free=q.copy()
            free[:,0]+=s*(np.sin(turn)*q[:,3]*1.31+v*v*(dx*.42))
            free[:,2]+=np.cos(turn)*q[:,4]*1.25+v*v*dz*.52
            free[:,3:5]=np.maximum(.061,q[:,3:5]*.237)
            free[:,1]-=v*(49.+8*sin(i))
            filament('Fine • loose tail',free,'e8de89',TAIL,k=3,seg=7,ink=.29)
    # Binding cords loop around the pinched section under each ear.
    for y,r in ((305.,17.16),(312.,16.23),(317.,16.62)):
        t=np.linspace(0,2*pi,26,endpoint=False)
        path=cross((s*(90.+r*np.cos(t)),y+3*np.sin(t),-92.+r*np.sin(t)))
        ring('Braided tie',np.column_stack((path,np.full(26,3.88))),'764229',TAIL,4,seg=7)
    tagged(j,arm_side(s,'Tail'))

def make():
    k=len(data)
    crown();fringe()
    # The same sheen as the other travellers, evaluated at Riko's brow.
    for strand in data[k:]:
        if strand['kind']==8:strand['kind']=23
    tagged(k,'Head')
    tails(-1);tails(1)
