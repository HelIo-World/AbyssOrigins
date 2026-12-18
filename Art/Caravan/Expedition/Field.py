"""Riko's first expedition outfit. Sides are as a viewer facing the model.
The centre seam corresponds to the construction centre of the head.
"""
from Cut import *
def colors():
    A.palette({
    'biscuit':'bc8c5c cotton','khaki':'d3a676 cotton','ochre':'aa774c cotton',
    'welt':'f5d3a0 linen','pale bark':'e3be8c cotton','felt':'775037 nubuck','fold':'91633f cotton',
    'buckskin':'bb8c5c nubuck','cuff':'d9b480 nubuck','russet':'865037 leather','oxblood':'84403b leather',
    'oak':'684836 leather','earth':'533a2f leather','oil':'40302c leather','sew':'432826 ink',
    'bone':'f7e3c2 leather','tea':'d6b488 leather','tea dark':'79543b nubuck','welt line':'916342 ink',
    'sock':'8384a4 cotton','garter':'84523b nubuck','welt edge':'dda573 leather',
    'olive':'464c3e cotton','green':'5b6251 cotton','hemp':'c0a579 linen','moss':'7d7b55 linen',
    'foot':'433334 leather','cap':'535352 enamel','tread':'2c2426 nubuck','piping':'ae6454 leather',
    'twill':'412f2a cotton','tabard':'523e31 cotton','shade':'301f1d ink','ember':'e64a41 enamel',
    'brick':'a82b28 enamel','sun':'f8af80 enamel','alloy':'bcb2a6 iron','rivets':'644739 brass',
    'nickel':'686569 iron','aged':'c89a5b brass','copper':'ce8a63 brass','straw':'dfbf8f cotton',
    'amber':'ffcfad skin','muff':'744c34 leather','thread':'f5deb4 ink','felt shadow':'432f28 cotton',
    'charcoal':'2f2524 ink','cord':'392c2e nubuck','foil':'ffebd1 iron','lace':'d8aa75 linen'
    })
def body():
    A.use('20 • Body','spine')
    # The neck flares into the trapezius, inside the folded collar.
    loft('Throat and clavicles',[
      (630,43,31,7),(661,54,44,5),(688,71,50,2),(705,76,44,-1,.0,.94),(718,64,42,-2,0,.96),
      (725,50,39,-3),(734,35,34,-4),(745,29,32,-4),(759,27,32,-2),
      (776,26.4,32,1,0,.96),(787,27.8,33,4,0,.91),(797,31,36,5,0,.9),
      (807,33,39,4,0,.86),(834,34,38,3,0,.79)],'amber',28,sub=2,ink=.35)
    A.use('21 • Base layers','spine')
    def tunic(p,t,l):
        x,y,z=p.transpose(2,0,1)
        ph=2.6*np.sin(5*t+z*.02)+.95*np.sin(9*t-z*.007)
        amp=np.exp(-((z-519)/50)**2)
        p[:,:,1]+=amp*ph
        phi= z+ x*.123+3.21*np.sin(x*.035+z*.087)
        w=smooth(595.,530.,z)*smooth(487.,512.,z)*smooth(-.15,.56,np.cos(t))
        crease=2.83*np.exp(-((phi-518)/6.)**2)-2.2*np.exp(-((phi-508)/6.3)**2)
        crease+=(3.2*np.exp(-((phi+2.-x*.32-546.)/7.)**2)-3.82*np.exp(-((phi-x*.32-552)/5.9)**2))*smooth(-34.,48.,x)
        y+=w*crease
        l*=1.+.022*np.sin(6*t)+.039*amp*ph+.044*crease*w
    loft('Expedition tunic',[(448,71,56,-3),(475,74,57,-2),(491,73,57,-1),(497,71,56),
        (505,72,59),(510,73,57),(519,71,59),(546,68,54),(595,64,49),(625,67,51),
        (655,70,52),(669,70,53),(676,66,51),(680,57,48),(682,44,42)],
        'twill',k=32,s=4,fn=tunic,ink=.56)
    A.use('22 • Shorts','hips')
    def hem(p,a,l):
        x,y,z=p.transpose(2,0,1)
        z+=7*smooth(459,421,z)*np.exp(-(x/26)**2)
    loft('Shorts • seat',[(425,41,29,-4),(428,64,43,-3),(434,79,54,-3),(449,86,62,-3),(468,84,63,-2),(493,76,56),(508,71,51)],'tabard',k=36,power=.825,fn=hem)
    for b in (-1,1):
        A.use('22 • Shorts','hip'+str(b))
        loft('Shorts • turnup',[(413,38,42,-6,b*43),(417,41,46,-6,b*43),(421,41.5,48,-6,b*43),
            (427,41.6,50,-6,b*43),(445,44,56,-6,b*41),(457,43,55,-6,b*40),(478,35,47,-6,b*38)],'tabard',k=20,power=.86)
        loft('Shorts • cream welt',[(411,39,41,-6,b*43),(412,41.4,45,-6,b*43),(414,42,46,-6,b*43),
            (420,42.5,48,-6,b*43),(424,42.6,49,-6,b*43),(426,40,47,-6,b*43)],'bone',k=22,power=.86,ink=.4)
def leg(b):
    A.use('24 • Leggings','leg'+str(b))
    # A gentle offset of knees and ankles, one foot half a sole ahead.
    a=1 if b>0 else -1
    def rise(z):
        ph=smooth(440,155,z)
        x=b*(44+17*ph+2.4*np.sin((z-127)*.021))+.9
        d= -4-13*b*ph+10*np.exp(-((z-289)/41)**2)-4*np.exp(-((z-204)/40)**2)
        return x,d
    def band(n,rows,c,fn=None,power=.945,ink=.48,k=26,sub=1):
        q=[]
        for z,w,d,*tint in rows:
            x,y=rise(z);q.append([z,w,d,y,x,*tint])
        return loft(n,q,c,k,sub=sub,power=power,fn=fn,ink=ink)
    band('Linen • thigh',[ (360,33,35),(374,35,37),(400,36.5,39),(425,37.6,40),(445,38,39)],'amber')
    # Fine seams separate front facing and dark lateral stripes. The knee is
    # a change of shape in the fabric, with only a low contrast value break.
    zwd=[(122,25,27),(152,29,31),(178,32,36),(196,33,36),(214,34,37),(236,33,36),(256,30,33),
         (271,29,31),(284,29.5,32),(293,30.6,33),(305,31,32),(326,32.5,33.6),(346,34.1,35),(363,35,36),(378,35.6,36),(386,34,35)]
    def cloth(p,t,l):
        x,y,z=p.transpose(2,0,1)
        y+=2.1*np.cos(t)*np.exp(-((z-287)/16)**2)*np.maximum(0,np.cos(t))**5
        l*=1-.117*np.exp(-((z-278)/9)**2)*np.maximum(0,np.cos(t))**8-.08*np.exp(-((z-306)/12)**2)*np.maximum(0,-np.cos(t))**2
    ob=band('Gaiter • cornflower knit',zwd,'sock',cloth,k=36,sub=2)
    p=positions(ob).reshape(len(zwd),36,3)
    a=np.arange(36)[None,:]*2*pi/36
    z=p[:,:,2]
    def facing(f,band):
        val=cc(a-.095*b,.94)*f
        mask=smooth(band-.08,band+.02,val)
        return mask
    near=facing(1.,.875-.042*smooth(251,346,z))
    back=facing(-1.,.610)
    t=np.maximum(near,back*.76)
    val=(.92+.14*np.cos(a-.1)**2)*(.70+.30*smooth(180,222,z))*(1-.20*smooth(332,371,z))
    val*=1-.13*np.exp(-((z-276)/12)**2)*near
    tint(ob,((1-t[:,:,None])*rgb('525077')+t[:,:,None]*rgb('b3b7cc'))*val[:,:,None])
    # Paired notched guards with soft inner fabric at the knee.
    def guard(p,t,l):
        x,y,z=p.transpose(2,0,1)
        dr=np.arctan2(np.sin(t-.12*b),np.cos(t-.12*b))
        d=smooth(.37,0,abs(dr))**1.32
        z+=d*(3.+12.*smooth(411,393,z))
        z+=b*.05*(x-b*44)
        l*=1+.046*d
    band('Thigh • narrow stay',[(388,36,39,.8),(389,39,41),(391,40,42),(404,40.7,43),(407,40,42.5),(408,36,40)],'russet',guard,k=48)
    for j in (-1,1):
        t=.53*j+.12*b;x,y=rise(399)
        normal=np.array([sin(t),cos(t),0]);base=[x+41*sin(t),y+44*cos(t),400]
        button('Thigh • socket',base,normal,4.7,'oil')
        button('Thigh • dark rivet',base+normal*1.4,normal,3.57,'nickel')
    def vnotch(p,t,l):
        x,y,z=p.transpose(2,0,1)
        dr=np.arctan2(np.sin(t-.10*b),np.cos(t-.10*b))
        j=np.maximum(0,1.-np.abs(dr)/.37)
        z+=j*(1+16*smooth(380,352,z))
        z+=.046*b*(x-b*46)
    band('Knee • rolled bell',[(350,39,39,.79),(350.6,43.5,43,.89),(353,44,43.7,.97),(358,42,42.6),(370,40,41),
        (376,39,41),(378.4,38,40),(379,35,38)],'garter',vnotch,k=48)
    band('Knee • turned edge',[(350.4,42,42),(351,44,43.8),(352.7,44.5,44.2),(354.2,44,43.4),(355,42.6,42.3)],'tea dark',vnotch,k=48,ink=.14)
def shell(t,v,add=0.):
    # V runs from hem to neck, T across the opening and around the back.
    # Chest dart, shoulder slope and 4 low-tension folds at the sweep.
    t,v=np.broadcast_arrays(np.array(t,float),np.array(v,float))
    seq=np.array([
      [435,119,90,-8,57],[451,116,87,-8,56],[492,103,79,-8,53],
      [532,94,74,-7,48],[580,83,67,-6,38],[625,81,63,-5,31],
      [679,86,61,-4,29],[703,86,58,-4,31],[720,82,53,-4,37],
      [733,61,44,-4,40],[740,49,39,-5,42]])
    z,rx,ry,cy,phi=[np.interp(v,np.arange(len(seq)),a) for a in seq.T]
    a=np.deg2rad(phi)+(np.pi-np.deg2rad(phi))*t
    rip=.5+smooth(6,0,v)*.72
    r= (2.42*np.sin(7.*a+v*.21)+1.63*np.cos(11*a+v*.068)+.71*np.cos(17.*a-v*.097))*rip*smooth(9.6,4.,v)
    depth=np.cos(a);width=np.sin(a)
    z=z+3.7*np.cos(3*a)*smooth(4,0,v)+4*smooth(5,0,v)*depth-6.0*smooth(6,9.1,v)*np.sin(a)**2
    x=(rx+r+add)*width
    y=cy+(ry+r+add)*depth+9*smooth(5,0,v)*smooth(.47,.01,t)
    return cols(x,y,z)
def coat():
    A.use('25 • Field jacket','coat')
    for b in (-1,1):
        def sheet(n,t,v,k,offset=0.,c=.52,th=0):
            t,v=np.meshgrid(t,v)
            p=shell(t,v,offset);p[:,:,0]*=b
            values=1.-.09*np.exp(-((v-6.8)/1.6)**2)*np.sin(3.*t+.18)**4
            values*=1.-.12*smooth(8.0,10.1,v)
            values*=1+.031*np.sin(12*t+v*.2)*smooth(7,1,v)
            # open curved panels face outwards
            return grid(n,p,k,1,values,c,closed=False,flip=(b<0),th=th,bevel=th*.19)
        R=np.r_[.0,.013,.032,np.arange(.066,.975,.024),1.0,1.006]
        V=np.r_[0,.034,np.arange(.19,9.9,.4),10.]
        sheet('Coat • field twill',R,V,'biscuit',th=3)
        sheet('Coat • bound facing',np.array([-.002,.003,.026,.034]),V,'khaki',1.7,c=.25,th=1.5)
        sheet('Coat • hem',R,[0,.07,.25,.61,.80,.94],'hemp',1.79,c=.38,th=1.9)
        sheet('Coat • dark piping',R,[.38,.46,.54,.60],'olive',2.4,c=.09)
        sheet('Coat • shoulder yoke',R,[6.97,7.,7.26,7.7,8.3,8.8,9.2,9.45,9.8,10],'ochre',1.70,c=.31,th=1.6)
        # waist darts narrow rather than forming a cylindrical coat.
        def edge(u,v,pad):
            a=shell(u,v,pad);a[...,0]*=b
            return a
        cord('Coat • edge',edge(.033,V,2.08),.59,'welt line',s=1)
        cord('Coat • hem stitch base',edge(R,.94,1.77),.56,'felt',face=(0,0,1),s=1)
        stitch('Coat • topstitch',edge(R,1.05,1.05),'tea dark',s=1,face=(0,0,1))
        stitch('Coat • back yoke',edge(R,7.117,2.04),'felt',s=1,face=(0,0,1))
        cord('Coat • sleeve piping',edge(.31,V[(V>=.94)&(V<=8.55)],.83),.73,'welt line',s=1)
        stitch('Coat • open edge',edge(.018,V[(V>=.85)&(V<=8.55)],1.98),'welt line',s=1)
def arm(b):
    A.use('26 • Sleeve','sleeve'+str(b))
    # Elbow hangs beneath the shoulder. The hand rolls softly toward the thigh.
    def cut(name,rows,c,**kw):
        return tube(name,[(x*b,y,z,w,d,*extra) for x,y,z,w,d,*extra in rows],c,**kw)
    from Tailor import sleeve
    sleeve(b)
    cut('Arm • elbow and wrist',[(96,0,642,24,25),(102,2,625,24.8,25),(109,3,599,23.6,24),
        (116,4,579,22.5,23.4),(121,6,562,21,22),(123,7,557,21,21.7),
        (126,10,548,23,24),(132,19,526,23,23),(140,30,502,20,20),(145,37,480,17,17)],'amber',k=20)
    A.use('27 • Gauntlets','glove'+str(b))
    cut('Glove • cuff guard',[(131,16,526,23,25),(132,17,523,33,35),(135,19,517,34,36),
        (140,23,500,29,31),(145,34,473,25,26),(147,38,466,23,24),
        (149,42,455,25,25),(152,47,441,23,25)],'oak',k=20,s=1)
    cut('Glove • turned edge',[(125,13,540,23,24,.62),(126,14,539,30,32),
        (127,15,537,36,37),(133,18,524,37,38),(135,20,517,37,38),
        (136,21,515,32,35),(136,21,514,28,31)],'buckskin',s=1,k=22,sub=2)
    hand(b)
def hand(b):
    A.use('28 • Gloved hands','hand'+str(b))
    # Thumb side curves towards the front. The outer hand is visible in 3/4.
    axis=np.array([b*.51,-.855,.015])
    out=norm([b*.838,.504,.16]);down=norm([b*.13,.15,-1])
    base=np.array([148*b,41,461+b*4])
    def pos(u,v,t):return base+u*axis+v*out+t*down
    def part(n,p,c='oak',**kw):
        return tube(n,[(*pos(*r[:3]),*r[3:]) for r in p],c,face=out,**kw)
    part('Glove • palm',[(0,0,-14,18,17),(0,0,-3,21,18.5),(0,0,7,20,18),
        (0,0,16,25,19),(0,-1,33,27,17),(0,-2,42,25,13),(0,-3,46,20,7)],k=20,s=1,power=.8)
    for j,(u,end) in enumerate([(-17,78),(-5.8,85),(6,82),(17.5,73)]):
        tilt=.025*u;curl=3.2*j
        part('Glove • digit '+str(2+j),[(u*.92,-2,33,5.7,8),(u,-1.1,41.5,6.7,9.2),
           (u*1.065,-1,51,6.55,8.5),(u*1.14,-2.-.61*curl,60,6.27,8.1),
           (u*1.157,-6.-.83*curl,66+(end-77)*.4,6.1,7.82),
           (u*1.12,-12.-curl,end-4,5.9,6.9),(u*1.09,-15.-curl,end,5.1,5.4),
           (u*1.08,-17.-curl,end+1.7,2.5,2.8)],k=10,s=1,sub=2,power=.835,ink=.41)
    part('Glove • thumb',[(-12,-3,10,9,10),(-18,-8,19,12,13),(-24,-11,26,11,12),
        (-31,-15,36,9.9,9.7),(-34,-19,45,8,8.8),(-34,-21,50,6.6,7.4),(-33,-23,53,3.,5.)],k=12,s=1,sub=2)

def outfitting():
    A.use('31 • Coat neckline','spine')
    from Tailor import collar
    for b in (-1,1):collar(b)
    # Dark vest and brass snaps under the lanyard.
    for b in (-1,1):
        tube('Bib • brace',[(b*x,d,z,w,2.45) for x,d,z,w in [(34,2,735,9),(34,24,729,9),(34,41,716,10),(31,49,693,11),(28,54,674,11),(25,55,637,12)]],'tea dark',k=10,s=3,power=.51,ink=.27)
    for n,dim,d,col in [('Bib • shadow',46,52,'earth'),('Bib • edge',44,55,'russet'),('Bib • centre',34,58,'oil')]:
        seat(n,[0,d,647],[0,1,.075],dim*.893,dim*.893,3.3,5,col,ang=45,ink=.35)
    for b in [-1,1]:
        stitch('Bib • pick',[(b*37,59,628),(b*29,59.4,619),(b*14,59.2,606),(b*1.2,58.9,596)],'tea',step=5,r=.42)
        button('Bib • clasp',[b*27,59,673],[0,1,0],4.24,'aged')
        button('Bib • stop',[b*27,60.3,673],[0,1,0],1.91,'oil')
        cord('Whistle • neck cord',[(b*x,d,z) for x,d,z in [(29,-13,747),(31,9,732),(28,28,717),(23,45,705),(12,60,693),(3,70,685)]],2,'cord',s=3,k=9,sub=1)
    A.use('32 • Red whistle','pendant')
    # The circular chamber is visible from either side.
    cord('Whistle • bail',[(6.6*cos(t),71.4,682+6.8*sin(t)) for t in np.arange(16)*pi/8],1.9,'aged',loop=True,s=1,k=8)
    seat('Whistle • chamber',[0,73.4,666],[1,0,0],14,14.5,14.95,13.6,'brick',ink=.4)
    for side in (-1,1):
        button('Whistle • cheeks',[side*15,74,666],[side,0,0],13,'ember',1.6)
    for n,x,y,z,w,h,f,c in [
      ('barrel',0,81,655,14.4,26,7,'brick'),('face',0,86.2,657,13.7,23.5,2.7,'ember'),
      ('lip',0,86.5,674,13.9,5.5,3.2,'ember'),('window',0,89,661,12.1,3.4,1.12,'charcoal'),
      ('beak',0,87.0,631.5,13.6,3.9,3.2,'brick'),('beak • bevel',0,89.4,633,12.,1.4,1.8,'ember')]:
        seat('Whistle • '+n,[x,y,z],[0,1,.066],w,h,f,min(2.3,h*.61),c,ink=.25)
    cord('Whistle • glint',[(-9,90.3,677),(-3,90.7,677.6),(2,90.7,677.5)],.43,'sun')
    A.use('33 • Pockets','coat')
    for b in [-1,1]:
        # Follow the button stand, clear the elbow.
        D=norm([b*.475,1.,.007]);U=norm([1.,-b*.475,0]);V=norm(np.cross(U,D))
        base=np.array([b*63,45,640])
        def q(x,y,d):return base+U*x+V*y+D*d
        def patch(n,x,y,d,w,h,r,c,dep=3.85):
            tablet('Pocket • '+n,q(x,y,d),(U,V,D),(w,h,dep),r,c,ink=.35)
        patch('gusset',0,0,3,18.5,22.9,7.6,'fold',6.8)
        patch('twill',0,-1,7.8,18.3,21.9,7.3,'buckskin',6)
        patch('flap shadow',0,11,12.24,19.,10.36,4.6,'felt',2.5)
        patch('flap',0,13,12.83,19.45,11.,5.8,'khaki',3.26)
        seam=[q(x,y,16.23) for x,y in [(-15,20),(-15,9),(-13,6),(-7,5),(0,5),(10,5),(14,7),(15,18)]]
        stitch('Pocket • stitched flap',seam,'tea dark',step=4,r=.34)
        button('Pocket • stud',q(0,10,16.3),D,2.48,'aged')
        cord('Pocket • pleat',[q(0.1,-18,14),q(0,-10,14),q(.1,-2,14)],.54,'welt line')
        # Leather shoulder tabs fall behind the box pockets.
        placket=[(b*x,d,z) for x,d,z in [(65,-5,726),(62,20,721),(59,42,710),(57,51,695),(57,55,670),(57,56,653)]]
        tube('Coat • shoulder stay', [(*point,7.9,1.95) for point in placket],'fold',k=10,power=.53,ink=.31)
        cord('Coat • shoulder stay edge',[(x-b*5,d+1.68,z+.74) for x,d,z in placket],.72,'tea')
        # Buckskin storm tabs. End pins sit over the front placket.
        strap=np.array([(28,65,649,5),(30,66,647,8),(33,67,641,9),(41,64,620,8.4),(54,59,595,8.1),
         (69,54,570,8.08),(80,49,549,8.6),(88,43,531,8.8),(89.5,42.6,527,7),(90,42.2,525,4)])
        def tape(name,c,rise,w,h):
            pts=[(b*x,d+rise,z,a+w,h) for x,d,z,a in strap]
            cut=tube(name,pts,c,k=12,s=2,power=.43,ink=.28)
        tape('Braces • edge','tea dark',-.82,.9,3.36)
        tape('Braces • calfskin','bone',1.12,0,2.52)
        stitch('Braces • edging',[(b*(x-3.85),d+3.72,z-1.8) for x,d,z,a in strap[2:-2]],'tea',step=4,r=.35)
        for x,d,z in [(31,70.5,641),(87,47.,533)]:
            p=[b*x,d,z];N=norm([.2*b,1,0])
            button('Braces • inset',p,N,5.74,'earth')
            button('Braces • buckle',p+N*1.43,N,4.92,'alloy')
            button('Braces • pin',p+N*3.23,N,1.83,'nickel')
        # Lower corner reinforcement.
        N=norm([.8*b,.72,.12])
        anchor=np.array([105*b,32,454])
        seat('Hem • corner plate',anchor,N,15.2,15,3.75,4.2,'moss',ang=-5*b,ink=.4)
        for j in [-1,1]:
            button('Hem • vent',anchor+N*4+j*np.array([b*4.7,-5.1,0]),N,3.4,'oil')
        seat('Hem • slot',anchor+N*4+[0,0,8.8],N,10.,2.,1,1.6,'olive',ink=0)
def belt():
    A.use('34 • Webbing','hips')
    loft('Belt • core',[(481,79,60,-1),(482,81,63,-1),(497,81,63,-1),(498,79,61,-1)],'tea dark',36,power=.86)
    loft('Belt • cream',[(482,80,62,-1),(482.5,82,64,-1),(484,82,64,-1),(496,82,64,-1),(497,80,63,-1)],'bone',36,power=.86,ink=.33)
    for x in [-24,24]:
        seat('Belt • keeper',[x,61,490],[x*.006,1,0],3.75,10,3.1,2.4,'tea')
    def ring(n,x,y,z,w,h,r,c,th):
        path=[[x+u,y,z+v] for u,v in rounded(w,h,r,5)]
        cord(n,path,th,c,s=1,k=9,loop=True,sub=1)
    ring('Belt • buckle inlay',5,65,490,16.5,10.5,3.0,'oil',3.26)
    ring('Belt • buckle',5,67,490,16.4,10.25,3.85,'alloy',2.67)
    cord('Belt • pin',[(21,65,490),(20,69,490),(8,69,490),(6,68,490)],1.86,'nickel',k=9)
    button('Belt • pin mount',[6,68,490],[0,1,0],2.3,'tea dark')
    for i in range(2):button('Belt • notch',[-36-9*i,59.-3.9*i,490],[-.33,1,0],1.54,'tea dark',ink=.06,k=10)
    # Sand-coloured piping on a split, bell shaped fob.
    path=np.array([(-5,8),(-7,1),(-8,-25),(-11,-43),(-14,-58),(-16,-68),(-12,-72),(-7,-71),(0,-67),
                   (7,-71),(12,-72),(16,-68),(14,-58),(11,-43),(8,-25),(7,1),(5,8),(0,10)])
    D=norm([.28,1,.03])
    def fob(u,v,d):
        return np.array([43+u,57-.30*u-9*np.sin(v*.034)+d,490+v])
    p=sample(path,2,True)
    q=np.array([[fob(u*r,-28+(v+28)*r,d) for u,v in p] for r,d in [(.88,-3),(1.,-2),(1.,2),(.8,3.0),(.44,3.1),(.08,3.2)]])
    grid('Belt • hanging leather',q,'oak',1,caps=True,hint=True)
    cord('Belt • fob piping',[fob(u,v,2.2) for u,v in p],1.88,'bone',s=1,k=8,loop=True,sub=1)
    for u,v in [(0,0),(-9,-64),(9,-64)]:
        button('Belt • grommet',fob(u,v,3.9),D,4.69,'alloy')
        button('Belt • eyelet',fob(u,v,5.26),D,3.33,'shade')
    # One olive leather purse on the character's right hip.
    A.use('35 • Belt pouch','pouch')
    N=norm([-.596,.805,.095])
    U=norm([.805,.596,.055]);V=np.cross(U,N)
    center=np.array([-83,57,463])
    def q(x,z,y):
        return center+x*U+z*V+y*N
    def pot(n,w,h,d,r,c,z=0,y=0):
        tablet('Pouch • '+n,q(0,z,y),(U,V,N),(w,h,d),r,c,ink=.46)
    pot('full gusset',29,36.8,18,12,'felt')
    pot('bound side',30.6,36.6,14,12,'hemp',0,6)
    pot('body',28,34.4,16,10,'olive',0,7)
    pot('flap trim',30,20,8,10,'buckskin',16,16)
    pot('flap',27.6,18.9,8,8.5,'green',17,18.6)
    for x in [-26.,26.]:
        cord('Pouch • side piping',[q(x*.78,-31,21),q(x,-26,22),q(x,-12,22),q(x,2,22)],1.81,'hemp')
    cord('Pouch • flap piping',[q(x,z,25.9) for x,z in [(-27,23),(-25,9),(-21,4),(-13,2),(0,1),(13,2),(21,4),(25,9),(27,23)]],2.08,'hemp',sub=1)
    pot('clasp strap',5.8,12.,3,3,'buckskin',2,26)
    button('Pouch • button',q(0,2,29.6),N,5.4,'rivets')
    button('Pouch • glint',q(0,2,30.8),N,4.1,'alloy')
    stitch('Pouch • stitching',[q(x,z,26.64) for x,z in [(-23.5,15),(-20,8),(0,5),(20,8),(23.5,15)]],'moss',step=4)

from Cobbler import shoe
from Tailor import adjust
def make(args):
    colors();body();coat();outfitting();belt()
    for side in (-1,1):
        leg(side);shoe(side);arm(side)
    import Detail
    Detail.ribbons()
    adjust();Detail.finish()
