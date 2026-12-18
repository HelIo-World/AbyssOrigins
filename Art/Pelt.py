from Form import *
FRONT='05 • Torso';BACK='06 • Pelt';CAPE='07 • Mantle'
SKIN='e0c9aa';PAW='dfcbae';BEARD='eee9d9'
def chest():
    torso=[[510,36,-4,39],[531,41,-4,44],[537,56,-3,54],[551,72,-5,67],[581,80,-4,75],
      [638,74,-6,72],[699,70,-5,74],[751,71,-6,80],[806,82,-4,88],[844,90,-8,88],[891,90,-7,74]]
    # A naturally lighter chest patch follows the belly without overlapping shells.
    def f(p,a,t):
        x,y,z=p.transpose(2,0,1)
        muscle=np.exp(-((x/8.9)**2+((y-783)/23.)**2))
        p[:,:,2]-=4.*muscle*np.maximum(0.,np.cos(a))
        return p
    # A single skin surface carries both colours. Two initially coincident
    # spline samplings cannot retain their clearance while ribs and waist bend.
    def down(c,p,a,t):
        x,y,z=p.transpose(2,0,1)
        drift=.012*np.cos(13.*a+.036*y)+.014*np.sin(.089*y+8*a)
        crown=618.+.0167*x*x+1.37*np.sin(x*.276)-2.64*np.cos(.175*x)
        side=.78+.103*soft(615.,703.,y)-.072*soft(718.,810.,y)
        mask=soft(crown-7.4,crown+9.2,y)*soft(np.cos(side)-.031,np.cos(side)+.064,np.cos(a)+drift)
        turn=np.exp(-((x/10.)**2+((y-784.)/25.)**2))
        fur=color('f0eedf',1.-.098*turn-.033*(1.-np.cos(a))+.16*drift)
        return mix(c,fur,mask[...,None])
    torso_skin=loft('Chest and midriff',torso,SKIN,2,.67,FRONT,seg=64,k=8,fn=f,paint=down)
    import SoftPaw
    SoftPaw.make(torso_skin)
def mantle_y(a,base):
    # The upper rows return across the nape, the lower flap follows the shoulders.
    b=soft(1.22,2.98,a)
    curve=5.*np.cos(a*3.11)+9.*(a-1.19)
    return base+curve*(1.-b)-b*(np.maximum(0.,base-469.)*.545-1.91*np.cos(a*7.94))
def mantle_pt(a,y,r=0,d=0):
    h=np.clip((y-480.)/311.,0,1)
    rx=130.+h*99.+1.4*np.sin(3.14*h)-9.*soft(1.39,.52,a)
    rz=110.+h*24.
    sh=soft(1.04,1.64,a)
    t=soft(426.,571.,y)
    rx+=sh*(3.+26.*t)
    rz=mix(rz,52.+55.*t,sh)
    dc=mix(-80.-h*17.8,-94.-26.*t,sh)
    y=y-14.*sh*soft(493.,462.,y)
    x=(rx+r)*np.sin(a)
    z=dc+(rz+r)*np.cos(a)+d
    # Return the first slats behind the shoulder. Shift both faces, the
    # rolled edges and the lining together; leave the visible ends full.
    z-=(1.-soft(.67,1.30,a))*soft(470.,533.,y)*(1.-soft(663.,792.,y))*53.
    return np.stack([x,y,z],-1)
def mantle():
    # A lap of rectangular, rolled-edge leather slats. Heights and edge wear
    # are offset by hand along each curved row.
    rng=np.random.default_rng(3747)
    for row,(top,low,limit,count) in enumerate([(462.,566.,pi,10),(532.,643.,pi,11),(609.,732.,1.456,5),(685.,808.,1.493,5)]):
        start=[.439,.423,.448,.437][row]
        stops=np.linspace(start,limit,count+1)
        for i in range(count):
            s=stops[i]+.0035;e=stops[i+1]-.0035
            shift=.012*np.sin(i*3.31+row)
            v=np.linspace(0,1,8)[:,None]
            u=np.array([0,.052,.125,.39,.67,.898,.945,1.])[None,:]
            a=mix(s,e,u)+v*shift
            tail=low+rng.uniform(-8,6)
            h=mantle_y(a,mix(top,tail,v))+mix(-1.4,3.87,u)
            h-=soft(.82,1,v)*3.4*(soft(.16,.0,u)+soft(.85,1.,u))
            surface=4.+np.sin(u*pi)*2.92+15.*v-1.78*row-.064*np.maximum(h-742,0)
            surface-=2.55*(soft(.129,.0,u)+soft(.87,1.,u))
            p=mantle_pt(a,h,surface)
            # Front edges lie behind the arm bend; the lower tips are visible past it.
            p[:,:,2]-=(1-soft(.32,.78,a))*5.6
            pigment=col(['8c7571','8b7570','79625c','826865','826b68'][rng.integers(5)])
            c=color(pigment,(.79+.235*soft(.0,.39,v))*(.899+.09*np.sin(u*pi)+.025*np.sin(u*14.)))
            q=grid('Mantle • course %d slat %02d'%(row+1,i+1),p,c,5,.41,CAPE)
            mirror(q)
            reverse=mantle_pt(a,h-1.33,surface-6.76)
            reverse[:,:,2]-=(1-soft(.32,.78,a))*5.6
            mirror(grid('Inner leather',reverse,'574544',5,.18,CAPE,flip=True))
            mirror(grid('Crown return',np.stack([reverse[0],p[0]]),'635052',5,.35,CAPE))
            for side in (0,-1):
                seam=np.stack([p[:,side],reverse[:,side]],axis=1)
                mirror(grid('Folded edge',seam,'514042',5,.31,CAPE,flip=side==0))
            mirror(grid('Fold under',np.stack([p[-1],reverse[-1]]),'514041',5,.52,CAPE))
            pos=mantle_pt(a[-1],h[-1]-4.6,surface[-1]+.69)
            pos[:,2]-=(1.-soft(.32,.78,a[-1]))*5.6
            mirror(wire('Wear at hem',pos,'594848',.81,CAPE,k=1,seg=5))
            if i<4:
                for k in (1,2):
                    lf=1 if k==1 else 6
                    seq=p[2:,lf]+np.array([.65,0,.56])
                    seq=np.column_stack([seq,[.04,.34,.49,.51,.41,.15]])
                    mirror(wire('Leather • worn crease',seq,'594445' if k==1 else 'ac9086',group=CAPE,k=1,seg=4))
    # Unbroken lining keeps the cape opaque through the spaces between the slats.
    a=np.linspace(.40,pi,48)[None,:];t=np.linspace(0,1,18)[:,None]
    h=mantle_y(a,mix(463,799.-159.*soft(1.19,1.5,a),t))
    mirror(grid('Mantle • lining',mantle_pt(a+0*h,h,-5.6,-6.7),'4f403d',5,.39,CAPE))
def core(a,y):
    rows=np.array([[408,46,-93,25],[457,114,-95,52],[498,149,-107,77],[558,180,-120,91],[611,204,-128,106],
        [685,236,-134,115],[748,259,-138,117],[826,280,-138,111],[895,284,-139,99],[928,277,-145,86],[948,259,-142,66],[960,242,-134,40],[965,219,-131,9]])
    rows=spline(rows,5)
    rx,dc,rz=[np.interp(y,rows[:,0],rows[:,i]) for i in range(1,4)]
    theta=a+.022*np.sin(y*.036+a*4.17)+.009*np.sin(y*.04+a*7.82)
    billow=(np.cos(a*12.+y*.016)+np.sin(a*17.-y*.023)*.37)*soft(484,715,y)
    x=(rx+2.43*billow)*np.sin(theta)
    z=dc-(rz+2.61*billow)*np.cos(theta)
    # A center part opens out in two lobes below the nape.
    crease=soft(531,895,y)*np.exp(-(x/34.)**2)
    z+=41.*crease*np.cos(theta)
    z+=5.41*np.exp(-(x/12.)**2)*soft(541.,690.,y)*np.cos(theta)
    y=y-37.*crease*soft(838,965,y)-13.*soft(842,952,y)*np.sin(a*7.)**2
    return np.stack((x,y,z),-1)
def fleece():
    rng=np.random.default_rng(6327)
    a=np.arange(132)[None,:]*2*pi/132
    y=np.linspace(409,964,56)[:,None]
    p=core(a,y)
    c=color('dfdacc',.94+.06*np.cos(a*4.+y*.007)*.35+.034*np.cos(a*15.-y*.006))
    w=p[:,:,0];b=p[:,:,1];d=p[:,:,2]
    c*=(1.026-.13*np.exp(-(w/18.)**2)*soft(518.,634.,b)-.088*soft(811.,959.,b)+.028*np.sin(d*.05+w*.026))[...,None]
    grid('Fleece • continuous undercoat',p,c,9,.68,BACK,loop=True,flip=True)
    # The undercoat closes softly behind its last row, hidden behind the leg folds.
    p2=np.stack([p[-1],p[-1]*[.81,1.,.87]+[0,-18,-22],p[-1]*[.004,.046,.051]+[0,870,-117]])
    grid('Undercoat hem',p2,'c9bfab',9,.31,BACK,flip=True,loop=True)
    def tuft(angle,base,length,w,out,bend,side,ink=.2,small=False):
        a=angle*side
        normal=np.array([sin(a),0.,-cos(a)])
        y0=base+length*np.array([.0,.28,.52,.79,.921,1.])
        swing=np.array([0,.17,.34,.7,.93,1.])*bend*side
        pp=core(np.full_like(y0,a)+swing,y0)
        pp+=(np.array([-12.,-6.,.6,.49,.75,1.])*[1,1,out*.28,out,out,out])[:,None]*normal
        pp[:,1]+=np.maximum(0,y0-955.)*.44
        thickness=w*np.array([.09,.775,1.,.717,.346,.004])
        ratio=.17 if not small else .24
        rows=np.column_stack((pp,thickness,thickness*ratio))
        def tip(c,P,A,T):
            return color(c,(.945+.051*soft(.31,.8,T)+.024*np.sin(A*4.11+T*3.1)))
        cc=['e0dcce','e9e4d5','e2ddd1','dcd8cb','dedbce'][rng.integers(5)]
        obj=sweep('Tapered lock',rows,cc,9,ink,BACK,seg=9 if not small else 7,k=2,guide=normal,paint=tip)
        x,y,z=obj['p'].T
        body=norm(np.stack([x*.47,-.21*soft(620.,440.,y)*108.+.09*(y-741.),z+136.],-1))
        fade=soft(.26,.94,obj['uv'][:,1])
        obj['n']=norm(mix(body,normalise(obj),(.145+.226*fade)[:,None]))
        return obj
    # Loose brush-shaped clusters on either flank leave an open central plane.
    for side in [-1.,1.]:
        for angle,y,l,splay,reach,half in [
                (.056,526,179,.012,7.,12.),(.14,588,125,-.12,4.,9.6),
                (.05,684,142,.09,4.4,9.),(.026,712,107,-.025,5.,7.),
                (.39,523,151,.064,4.6,28.),(.62,537,147,.32,6.,21.),
                (.86,556,114,.128,7.9,15.),(.77,759,162,.41,6.,26.),
                (.915,788,93,.206,7.,20.),(.18,829,135,-.06,7.,20.),
                (1.12,580,134,.24,12.,25.),(1.04,646,141,.16,11.,24.),
                (1.38,701,179,.12,17.,30.),(1.03,825,126,-.11,13.,24.),
                (1.92,516,204,-.227,10.,39.),(2.27,631,153,-.236,6.,26.),
                (2.12,720,164,-.18,13.,35.),(2.2,787,134,-.24,11.,31.)]:
            tuft(angle,y+rng.uniform(-18,13),l,half,reach,splay,side,.095)
        for a,y,l,lean,w,reach in [
                (1.452,509,136,-.092,27,18),(1.718,539,151,.19,21,26),
                (1.352,614,149,-.304,25,19),(1.68,670,135,.065,34,27),
                (1.534,729,135,-.155,23,31),(1.83,736,115,.177,26,26),
                (1.535,796,153,.18,33,40),(1.22,829,132,.021,28,19),
                (1.807,839,112,.06,22,25)]:
            y+=rng.uniform(-15.,16.)
            l*=rng.uniform(.82,1.05)
            tuft(a,y,l,w,reach,lean,side,.29)
            for j in range(4):
                phase=rng.uniform(-.1,.1)
                tuft(a+phase,y+l*.288,l*rng.uniform(.49,.867),w*rng.uniform(.133,.42),reach+rng.uniform(-6.,8.),lean*.76+phase*.49,side,.179,True)
        for i in range(8):
            y=rng.uniform(606.,809.)
            tuft(rng.uniform(-.024,.067),y,rng.uniform(34.,67.),rng.uniform(2.,4.85),rng.uniform(3.,8.),rng.uniform(-.094,.069),side,.19,True)
    # Wisps collect along the two shoulders, around the part, and above the
    # haunches. Draw the edge of a few locks instead of overlapping the
    # whole back in uniform rows. Separate seed keeps the flanks unchanged.
    rng=np.random.default_rng(14471)
    for side in (1.,-1.):
        for a,y,lean,reach,w,L in [
            (.231,571,-.12,5.,8.,84.),(.39,568,.041,8.,10.,106.),
            (.603,593,.146,9.,11.,76.),(.924,602,.15,7.,13.,104.),
            (.175,644,.126,6.,9.,93.),(.661,654,.12,7.,10.,92.),
            (.481,662,.118,5.,15.,116.),(.878,702,.12,6.,8.,65.),
            (.136,747,.0,9.,8.,83.),(.242,753,-.091,7.,13.,119.),
            (.536,783,.13,6.,11.,76.),(.829,801,.17,6.,10.,79.),
            (.715,865,-.006,7.,11.,79.),(.426,844,.036,6.,10.,107.)]:
            a+=rng.uniform(-.041,.049)
            y+=rng.uniform(-17.,22.)
            L=min(L*rng.uniform(.96,1.13),966.-y)
            lean+=rng.uniform(-.067,.064)
            m=tuft(a,y,L,w,reach,lean,side,.059,True)
            mid=soft(.45,.8,m['uv'][:,1])
            m['c']*=.965+.044*mid[:,None]
            for off in ([-.038,.03] if rng.random()>.6 else [-.025]):
                t=y+.18*L
                end=L*rng.uniform(.68,.91)
                tuft(a+off,t,end,w*.346,reach+rng.uniform(.4,3.9),lean+off*.461,side,.091,True)
def tail():
    # Flexible root emerges behind the breeches. The underside turns towards the left paw.
    path=[(-12,995,-112,33,32),(-41,1034,-159,43,40),(-92,1069,-169,46,41),
        (-162,1089,-162,47,43),(-225,1092,-140,47,42),(-276,1078,-106,43,39),
        (-301,1054,-91,32,29),(-304,1039,-83,15,16),(-301,1030,-80,.12,.1)]
    sweep('Tail',path,'dcc9a9',2,.86,BACK,k=4,seg=27)
def make():
    chest()
    start=len(data)
    fleece()
    for o in data[start:]:
        x,y,z=o['p'].T
        # Tuck wool beneath the yoke, retaining the loft of the
        # undercoat below the upper two courses of plaited leather.
        nearer=soft(586.,520.,y)
        side=soft(653.,565.,y)*soft(107.,155.,np.abs(x))*soft(-173.,-61.,z)
        x*=1.-.066*nearer-.082*side
        z+=(.116*nearer)*(-117.-z)
        y+=6.*nearer
        high=soft(611.,526.,y)
        # Set an oval clearance for the back course; immediately below it
        # allow the wool to return behind the vertical front slats.
        rear=soft(-108.,-159.,z)
        x*=1.-.062*high
        x*=1.-.042*soft(598.,556.,y)*soft(112.,176.,abs(x))
        z-=.172*high*rear*(z+113.)
        near=soft(842.,781.,y)*soft(115.,183.,abs(x))
        z-=near*(np.logaddexp(0.,(z+104.)*.104)/.104)*.966
    stop=len(data)
    mantle()
    # Cylindrical clearance field centered on the undercoat. Dilate the
    # sampled inside of the slats over their gaps, then apply a soft min
    # so that the corners of the silhouette remain rounded.
    shells=np.concatenate([x['p'] for x in data[stop:] if x['name'].startswith(('Inner leather','Fold under'))])
    x,y,z=shells.T
    a=np.arctan2(abs(x),-z-112.)
    r=np.hypot(x,z+112.)
    lo=np.full((200,116),500.)
    np.minimum.at(lo,((y*.214).astype(int),(a*35.).astype(int)),r)
    for _ in range(5):
        pad=np.pad(lo,1,mode='edge')
        lo=np.minimum.reduce((lo,pad[1:-1,2:],pad[1:-1,:-2],pad[2:,1:-1],pad[:-2,1:-1]))
    val=np.minimum(lo,379.)
    for _ in range(18):
        pad=np.pad(val,1,mode='edge')
        val=.22*val+.195*(pad[1:-1,2:]+pad[1:-1,:-2]+pad[2:,1:-1]+pad[:-2,1:-1])
    for o in data[start:stop]:
        x,y,z=o['p'].T
        a=np.arctan2(abs(x),-z-112.)
        r=np.maximum(1.,np.hypot(x,z+112.))
        j=np.clip(y*.214,0.,198.99);k=np.clip(a*35.,.1,114.99)
        j0=j.astype(int);k0=k.astype(int)
        r0=mix(mix(val[j0,k0],val[j0,k0+1],k-k0),mix(val[j0+1,k0],val[j0+1,k0+1],k-k0),j-j0)
        b=1.-np.logaddexp(0.,.17*(r-r0+2.8))/.17/r
        x*=b
        z[:]=(z+112.)*b-112.
    tail()

