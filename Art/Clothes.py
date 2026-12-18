from Form import *
WAIST='08 • Sash';LEGS='09 • Breeches';POCKET='13 • Pouches'
def frow(c,p,a,t):
    glimmer=.992+.03*np.sin(8*a+t*4.7)+.017*np.cos(t*7.+a)
    return color(c,glimmer)
def trousers(waist):
    # One continuous shaped front with two curved seams below the crotch.
    # Adjacent edges are shared by the two cloth colors; no overlapping undertrousers.
    # y, outer half span, inner x, depth center, depth radius
    shapes=[
        [785,79,0,-12,78],[819,112,0,-7,92],[850,148,0,-4,109],
        [884,186,0,-1,126],[936,219,0,-2,132],[975,231,0,-5,128],
        [1001,229,0,-5,124],[1024,220,0,-5,119],[1043,208,0,-5,114],
        [1061,194,5.5,-7,108],[1078,177,14,-9,99],[1091,155,24,-8,88],
        [1101,146,30,-10,78],[1113,148,32,-10,74],[1124,159,37,-9,73],
        [1134,154,38,-9,70],[1147,144,37,-9,66],[1161,134,41,-7,61],
        [1168,131,41,-5,58]]
    r=spline(shapes,3);h=r[:,0:1]
    a=np.linspace(-pi*.5,1.5*pi,77)[None,:]
    q=.5+.5*np.sin(a)
    side=np.where(np.cos(a)>0.,1.,-1.)
    center=soft(1058,1007,h)
    outer=r[:,1:2];inner=np.maximum(.0,r[:,2:3])
    x=inner+(outer-inner)*q
    puff=np.abs(np.cos(a))**.73
    d=(.732+.051*np.sin(h*.023))*center*(1.-q)**4.6
    puff=puff+d*(1.-puff)
    seam=14.2*np.exp(-((q-.574)/.303)**2)-11.*soft(.783,1.,q)
    seam-=6.55*(1.-soft(.0,.153,q))
    seam+=soft(.27,-.3,np.cos(a))*(-18.+5*np.cos(a*2.3))
    # Fine compression wrinkles gather over the cuffs.
    creases=3.8*np.sin(7*a+.04*h)+2.84*np.cos(4*a-.02*h)
    y=h+seam*(soft(970,1043,h)*soft(1116,1043,h))+creases*soft(1040.,1123.,h)
    folds=soft(1073,1123,h)*soft(1168,1122,h)
    delta=folds*(np.cos(a*11.+h*.05)*3.65+np.cos(a*16.-h*.011)*2.1)
    z=r[:,3:4]+side*puff*r[:,4:5]+delta*np.cos(a)
    x+=delta*np.sin(a)
    P=np.stack((x,y,z),-1)
    # The upper half connects to the inside of the last fold. Use its
    # exact coordinates, avoiding a pair of spheres crossing the apron.
    ai=np.arcsin(q[0])
    ai=np.where(side[0]>0.,ai,pi-ai)
    m=ai*len(waist)/(2*pi);k=np.floor(m).astype(int)
    anchor=mix(waist[k],waist[k+1],(m-k)[:,None])
    anchor[:,1]-=7.6
    anchor[:,0]*=.956
    anchor[:,2]*=.931
    anchor[[0,-1],0]=0.
    idx=np.where(h[:,0]>=1001.)[0][0]
    T=np.linspace(0.,1.,idx+1)[:,None]
    edge=P[idx].copy()
    edge[:,2]=-4.+side[0]*125.6*(1.-q[0]**2.18)**.39
    edge[[0,-1],0]=0.
    for j in range(idx+1,len(P)):
        k=soft(1061.,994.,h[j,0])
        P[j,:,2]=mix(P[j,:,2],edge[:,2],k)
    P[:idx+1]=mix(anchor[None],edge[None],T[...,None])
    P[:idx+1,:,0]+=23.*np.sin(pi*T)*q**2.2
    P[:idx+1,:,2]+=6.9*side*np.sin(pi*T)*q**.62
    P[:idx+1,:,1]-=4.6*(1.-np.cos(a)**2)*np.sin(pi*T)
    # Fair out the transition over the curve of the hips before attaching
    # a continuous colored strip at the cuff. Keep the upper anchor intact.
    for _ in range(6):
        P[1:idx+6]=.23*P[:idx+5]+.54*P[1:idx+6]+.23*P[2:idx+7]
    line=int(np.argmin(abs(h-1043)))
    top=color('c5d1ce',1.-.04*abs(np.sin(a))-.051*soft(966,816,h)+.025*np.cos(3.42*a+.007*h))
    bottom=color('873f35',1.-.069*soft(1082,1121,h)+.034*np.cos(4.94*a+h*.017))
    for pos in (1,-1):
        s=[pos,1,1]
        # Rotate one leg slightly outwards at the hem.
        p=P*s
        if pos==-1:p[:,:,1]+=np.sin(a*2.5)*q*soft(983.,1110.,h)*2.31
        leg=grid('Trousers • upper',p[:line+1],top[:line+1],5,.68,LEGS,flip=pos<0)
        nn=normalise(leg).reshape(-1,p.shape[1],3)
        nn[:,:,0]*=1.-.95*soft(1042.,1001.,h[:line+1])*(1.-soft(0.,.157,q))
        nn[:,[0,-1],0]*=soft(1009.,1040.,h[:line+1])
        leg['n']=norm(nn).reshape(-1,3)
        grid('Leg wrap • lower',p[line:],bottom[line:],14,.76,LEGS,flip=pos<0)
        edge=p[line]
        normals=norm(np.stack([np.sin(a[0])*pos,np.ones(a.shape[1])*.36,np.cos(a[0])],axis=-1))
        wire('Breeches • piped seam',edge+.28*normals,'5a3633',.937,LEGS,k=1,seg=6)
        def seam_pt(b):
            w=int(np.floor(b));q=b-w
            B=mix(p[line-1,w],p[line-1,w+1],q)
            C=mix(edge[w],edge[w+1],q)
            n=mix(normals[w],normals[w+1],q)
            return mix(C,B,.89)+n*.581
        for j,a0 in enumerate(np.arange(3.42,73.,1.473)):
            r=.432+.064*np.sin(j*3.26)
            arc=[seam_pt(a0+t) for t in (0,.326,.712)]
            wire('Backstitch',arc,'744a42',r,LEGS,k=1,seg=5)
def ankle():
    # Turned rose cuffs, leather underneath, then a short padded foot and three toes.
    collar=[(1143,44.,-7,56.,88.),(1136,54.,-8,64.,88.),(1136,58.,-9,68.,88.),
            (1143,59.,-9,69.,88.),(1150,59.5,-9,70.,89.),(1168,62.,-8,73.,90.),
            (1176,60.,-8,72.,91.),(1178,55.,-7,65.,91.),(1175,46.,-7,58.,91.)]
    def turn(p,a,t):
        p[:,:,1]+=3.91*np.cos(2*a)+2.13*np.sin(4.32*a)+1.05*np.sin(10.*a)
        p[:,:,1]+=2.381*np.sin(a)
        return p
    cuff=loft('Gathered ankle • outer',collar,'d99ead',5,.71,LEGS,seg=36,k=2,fn=turn,paint=frow)
    mirror(cuff)
    for j,shade,r in [(5,'935e64',.86),(14,'92595d',.88)]:
        p=cuff['p'].reshape(-1,36,3)[j].copy()
        p[:,0]+=(p[:,0]-90)*.004;p[:,2]+=(p[:,2]+9)*.004
        mirror(wire('Folded ankle trim',p,shade,r,LEGS,k=2,seg=6,closed=True))
    # The three lobes share a common sole and a narrow pair of interdigital creases.
    rows=[(1140,25.,-13.,38.,89.),(1158,39.,-7.,50.,90.),(1171,46.,5.,63.,90.),
        (1186,50.2,16.,74.,90.),(1197,52.,22.,78.,90.),(1208,48.,23.,74.,90.),
        (1215,39.,20.,56.,90.),(1218,24.,17.,39.,90.),(1218.1,.06,16.,.2,90.)]
    def paw(p,a,t):
        x,y,z=p.transpose(2,0,1)
        s=soft(39.,89.,z)*soft(1173.,1198.,y)
        toe=(np.exp(-((x-73.4)/2.7)**2)+np.exp(-((x-103.8)/2.65)**2))*s
        z+=s*4.83-6.*toe
        y+=np.sin(3.3*a)*.89*s
        p[:,:,0]+=(z-46.)*.0538
        return p
    foot=loft('Foot • pad',rows,'e0cdaf',2,.89,LEGS,seg=58,k=3,fn=paw,paint=frow)
    mirror(foot)
    for i in range(3):
        x=63.6+i*29.1
        y=1198+abs(i-1)*.84
        z=87-7.7*(i-1)**2
        mirror(egg('Foot • toe '+str(i),(x,y,z),(18.34,19.-1.83*(i-1)**2,22.34),
            'dfccb1',2,.62,LEGS,seg=16,steps=12,power=.91,tilt=-.09*(i-1)))
    for x0 in (77.3,107.6):
        arc=[(x0+.43,1181.,83.,.08),(x0,1187.,93.,.61),
          (x0,1197.,100.5,.84),(x0+.74,1206.,98.,.796),(x0+.46,1212.,90.,.14)]
        mirror(wire('Toe split',arc,'85664e',group=LEGS,k=3))
def scarf():
    # One continuous length of folded textile. The front point is the low end
    # of a draping V. Every layer turns over into a darker folded edge.
    # radius, side Y, forward sag, forward reach, rear reach, crease depth
    rows=[
        [71,748,72,75,83,0],[78,733,87,79,85,.23],[94,724,104,88,92,.17],
        [107,737,103,111,107,.00],[111,755,100,124,115,0],
        [113,771,97,124,119,.09],[110,777,105,121,122,.228],
        [116,781,103,129,126,.175],[126,793,101,144,131,.0],
        [141,808,105,152,137,.027],[142,824,112,155,140,.076],
        [138,832,111,149,140,.216],[144,834,113,153,142,.137],
        [153,839,115,163,147,.02],[160,856,116,166,147,.04],
        [161,865,114,160,146,.09],[154,865,111,148,140,.18],
        [145,850,108,136,130,.157]]
    a=np.arange(92)[None,:]*pi/46
    r=spline(rows,3)
    X,H,D,F,B,shade=[r[:,i:i+1] for i in range(6)]
    u=np.sin(a);v=np.cos(a)
    front=np.maximum(0.,v)
    cur=front**1.21*(1.-.406*(np.sqrt(u*u+.012)-.111))
    sag=cur*D
    y=H+sag-6.8*soft(749,823,H)*np.sin(2.063*a-.11)*front**2+2.91*np.sin(a*2+H*.008)+1.85*np.sin(4*a-1.87)
    # A few folds lead into the front point, no fixed horizontal banding.
    flare=soft(736,820,H)*.92+.24
    fan=flare*(1.69*np.cos(3*a+H*.049)+1.497*np.sin(6*a-H*.03))
    x=(X+mix(.3,11.2,soft(734.,864.,H)))*u+fan*u+1.6*u*front*np.sin(H*.047)
    z=v*(mix(B,F,soft(-.35,.35,v))+fan+15.41*np.abs(u)**1.2)-6.
    rift=front**4*np.exp(-((x+5.-np.sin(y*.037)*3.)/5.42)**2)
    z-=4.66*rift
    z-=2.75*front**3*np.maximum(0,np.cos(H*.29+u*15.2))**3*np.sin(6*a)
    p=np.stack((x,y,z),-1)
    c=mix(col('d4a2b4'),col('e6bec4'),soft(.15,.7,((H-728)/92.))[...,None])
    c=mix(c,col('d19a95'),soft(832.,836.,H)[...,None])
    c=c*((1.-shade-.095*rift))[...,None]
    c=c*(1.003+.018*np.sin(a*8.9+.04*H))[...,None]
    # The outer and inner bevels are part of the cross section.
    wrap=grid('Rose cloth • three turns',p,c,5,.84,WAIST,loop=True)
    for j,tone,radius in [(4,'90606b',.81),(19,'a87585',.69),(34,'81565e',.88),(45,'89555d',.77)]:
        strip=p[j]+np.stack([u[0],np.full_like(v[0],.07),v[0]],axis=-1)*.44
        wire('Sash • edge',strip,tone,radius,WAIST,k=1,seg=6,closed=True)
    for j in (3,20,38):
        arc=p[j:j+12,0].copy()
        arc[:,2]+=.56
        arc=np.column_stack([arc,.68*np.sin(np.linspace(.14,3.,len(arc)))])
        wire('Rose • center seam',arc,'976172',group=WAIST,k=1,seg=5)
    for s in (-1,1):
        for c0 in (4,18):
            pts=[]
            for j in range(14):
                at=(c0+j*.438)*s
                k=int(np.floor(at));f=at-k
                m=6+j*.762
                a=int(m)
                q=mix(mix(p[a,k],p[a,k+1],f),mix(p[a+1,k],p[a+1,k+1],f),m-a)
                q[2]+=.71
                pts.append((*q,.49*np.sin(j*pi/13.)+.04))
            wire('Faint dart',pts,'b9828f',group=WAIST,k=1,seg=5)
    return p[43].copy()
def pockets():
    # Rounded curved pockets are set along the outside of the leg, with
    # an inset facing and two parallel flaps sharing the silhouette.
    body=[(881,2.,46,6,178),(885,19.,48,26,183),(897,28.,48,42.,193),
        (925,33.,48,51,207),(965,36.1,43.,58,225),(1003,34.,39.,54.,232),
        (1021,27.,30.,40.,231),(1025,12.,29.,26.,229),(1024,.3,24.,4.,228)]
    mirror(loft('Pouch • cupped body',body,'b86669',14,.71,POCKET,seg=31,k=3,div=.676,paint=frow))
    for border in [False,True]:
        path=[(175,901,71,2,3),(186,903,76,17,11),(203,917,70,21,14),
             (227,959,74,30,15),(233,994,77,27,11),(236,1014,65,17,11),(231,1023,51,4,3)]
        if border:path=[(x+3,y-1,z+5,.57*w,.81*d) for x,y,z,w,d in path]
        path=[(x+2.7,y,z+25.8,w,d) for x,y,z,w,d in path]
        flap=sweep('Pouch • front panel',path,('ac595a' if not border else 'bd6868'),14,.55,POCKET,
            seg=16,k=3,power=.64)
        mirror(flap)
    loop=[(165,893,54,3,4),(173,891,62,11,15),(195,911,82,15,17),
          (212,920,78,12,11),(217,918,60,9,10),(214,914,47,3,3)]
    loop=[(x+2.7,y,z+28.,w,d) for x,y,z,w,d in loop]
    mirror(sweep('Pouch • keeper',loop,'ca8883',5,.61,POCKET,seg=13,k=3,power=.61))
    for arc in [[(161,892,66,.13),(174,905,79,.87),(186,919,89,.95),(202,927,89,.619),(213,923,80,.16)],
                [(186,922,82,.14),(207,953,91,.97),(215,990,91,.96),(226,1010,79,.33)]]:
        arc=[(x+2.7,y,z+28.8,w) for x,y,z,w in arc]
        mirror(wire('Pocket • piping',arc,'754140',group=POCKET,k=4))
def make():
    trousers(scarf());ankle();pockets()

