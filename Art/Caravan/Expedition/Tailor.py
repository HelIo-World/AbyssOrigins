from Cut import *
def fit(p,v):
    # Linear evaluation at draw lines and derivatives taken after subdivision.
    v=np.asarray(v);lower=np.clip(np.floor(v).astype(int),0,len(p)-2)
    return p[lower]+(p[lower+1]-p[lower])*(v-lower)[...,None]
def sleeve(b):
    # A shallow continuous sleeve cap, then a rolled open cuff with a darker
    # fabric return. Positive meridian points away from the trunk on each side.
    A.use('26 • Sleeve','sleeve'+str(b))
    profiles=np.array([
      [38,-4,729,8,9,-.11],[49,-4,729,19,24,-.16],[58,-4,725,27,32,-.153],
      [67,-3,717,32,39,-.045],[72,-3,707,35,44,.052],[76,-3,692,36.6,46.5,.141],
      [80,-2,677,36.0,45,.183],[86,-2,661,34.4,42.4,.281],[91,-1,650,34.8,41.4,.328],
      [95,0,641,35.2,42.1,.339],[98,1,632,33.,38.6,.344],[99,1,630,30,35,.344]])
    def surface(u,v,add=0):
        t,v=np.broadcast_arrays(np.array(u),np.array(v))
        x,d,h,w,q,rot=np.moveaxis(fit(profiles,v),-1,0)
        tangle=np.sin(t);along=np.cos(t)
        f= (-2.76*np.exp(-((v-7.22-.92*np.cos(2*t)+.60*tangle)/.38)**2)
          +1.9*np.exp(-((v-7.85-.94*np.cos(2*t)+.50*tangle)/.43)**2)
          -2.3*np.exp(-((v-8.76+.62*np.sin(3*t))/.28)**2)
          +1.62*np.exp(-((v-9.15+.85*np.sin(3*t))/.42)**2))
        f*=1.5
        f+=(.84*np.sin(6*t-.21*v)+1.03*np.sin(4*t+.116*v))*smooth(2,7,v)
        f-=np.exp(-((v-6.45+.46*np.cos(t))/.54)**2)*smooth(.53,-.58,np.sin(t))*3.1
        q+=f+add;w+=f+add
        p=cols(b*(x+w*tangle*np.cos(rot)),d+q*along,h+w*tangle*np.sin(rot)+add*smooth(6,0,v))
        shade=(1+.04*f)*(1.-.13*smooth(.2,-.74,tangle))*(1-.15*smooth(8,9.6,v))
        return p,shade
    U=np.linspace(0,2*pi,32,endpoint=False)
    V=np.r_[0.,1.,2.,3.,4.,5.,np.linspace(5.52,9.64,16),10.,11.]
    p,sh=surface(*np.meshgrid(U,V))
    grid('Sleeve • cotton folds',p,'biscuit',1,sh,.51,caps=True,hint=True)
    # A bone coloured stripe along the arm, from the collar piping to the roll.
    p,sh=surface(*np.meshgrid(pi/2+np.array([-.133,-.127,-.055,.06,.124,.131]),V))
    p,_=surface(*np.meshgrid(pi/2+np.array([-.133,-.127,-.055,.06,.124,.131]),V),add=1.15)
    grid('Sleeve • ribbon',p,'welt',1,sh,.13,False,hint=[b,0,.33],th=1.3)
    for f in (-1,1):
        line,_=surface(pi/2+.135*f,V,1.09)
        cord('Sleeve • stripe line',line,.53,'fold',face=(0,1,0),s=1)
        line,_=surface(pi/2+.16*f,V,.52)
        stitch('Sleeve • thread',line,'tea dark',face=(0,1,0),s=1,r=.29)
    a=U[None,:]
    # Continuous rolled lining surrounds the arm rather than intersecting it.
    profile=np.array([(-11,32,38,.71),(-13,35,41,.8),(-12,40,46,.97),(-10,41,46.5,1.),
     (-7,41.7,46.5,1.04),(-2,41.4,46,1.03),(6,41.7,46.3,1),(12,41.,46.,.97),(15,40.3,45,.9),
     (17,38.6,43,.85),(17.6,35.,39.4,.71),(17,30.,34.,.53),(16,25.,28,.55),(14,22,24,.49),
     (10,22,24.,.57),(-5,23,25,.54)])
    def cuff(profile):
        l,w,d,sh=profile.T[:,:,None]
        x=98+l*.337;h=634-l*.942
        z1=1.58*np.sin(2*a+.61*b)-1.46*np.sin(a-.66)
        f=1.21*np.sin(3*a+.062*l)+.77*np.cos(5*a-.32)
        r=(w+f)*np.sin(a)
        return cols(b*(x+.945*r),.5+(d+f)*np.cos(a)+l*.047,h+.334*r+z1),sh*(.998+.026*f)
    p,sh=cuff(profile)
    grid('Sleeve • folded return',p,'pale bark',2,sh,.46,hint=True,loop=True)
    for h in [-7.,12.]:
        line,_=cuff(np.array([[h,41.85 if h==-7 else 41.1,46.5,1.0]]))
        stitch('Sleeve • roll stitch',line[0],'buckskin',s=1,loop=True,face=[0,0,1],r=.31)
def collar(b):
    A.use('31 • Coat neckline','spine')
    # Turn the collar around a single continuous neckline and soften the corners.
    anchors=[
        [-1.5,-37.5,762,-1.7,-58,733], [18,-33.5,762,28,-52,733],
        [31,-21,760,47,-35,730],[35,0,756,57,-7,723],[34,15,749,58,18,716],
        [30,29,738,56,42,704],[26,35,728,54,52,696],[21,41,717,51,55,693],
        [18,45,709,48,57,696],[15,49,701,41,59,700],[13,52,694,32,61,700],
        [10,54,689,24,62,695],[9,55,686,20,62,687],[9,56,685,18,61,684]]
    samples=sample(anchors,2)
    aa=samples[:,:3]*[b,1,1];bb=samples[:,3:]*[b,1,1]
    tt=np.array([0,.06,.22,.48,.76,.88,.97,1])[:,None,None]
    x=aa[None,:,:]*(1.-tt)+bb[None,:,:]*tt
    away=norm(x*np.array([1,1,0])+[0,0,31])
    x+=np.sin(tt*pi)*3.6*away
    grid('Collar • rolled lapel',x,'felt',1,.92+.105*np.sin(pi*tt[:,:,0]),.43,False,hint=[b,.6,.84],th=3.3,bevel=.65)
    h=np.array([aa,aa*[.945,.948,1]+[0,0,-6],aa*[.927,1,1]+[0,0,-25]])
    grid('Collar • lined stand',h,'tea dark',1,.80,.31,False,hint=[-b,.26,.16],th=3.)
    cord('Collar • contrast rim',bb,2.36,'welt',face=(0,0,1),s=1,k=8,sub=1)
    stitch('Collar • seam',x[4]+away[4]*.67,'buckskin',step=4,r=.39,face=(0,0,1),s=1)
    # The whistle hangs from actual loops at the base of the collar.
    pt=np.array([b*28,60,684])
    button('Lanyard • shoulder stay',pt,[b*.39,1,0],7.2,'oil')
    button('Lanyard • ring',pt+[0,2,0],[b*.39,1,0],5.2,'nickel')
    button('Lanyard • eyelet',pt+[0,3.4,.1],[b*.39,1,0],3.47,'shade')
    cord('Lanyard • tied cord',[pt+[0,5,0],pt+[-b*3,6,-1],(b*16.,67,681),(b*8.,69.5,678),(b*1,71,679)],1.47,'cord',k=8,sub=1)
def adjust():
    # Contour and pigment changes together, with piping following the flap.
    for o in A.root.all_objects:
        if o.type!='MESH':continue
        group=o.users_collection[0].name[:2]
        n=o.name
        if int(group)<20:continue
        p=positions(o);x,d,z=p.T
        area=group=='25'
        if area:
            mask=smooth(556,441,z)
            x*=1+mask*.07
            # The lower panels hang from the side seams.
            d+=3.6*np.sin(x*.076+z*.024)*smooth(632,491,z)*smooth(0,-46,d)
            z+=1.16*np.sin(x*.141+z*.037)
        if group=='33' and n.startswith('Pocket'):
            x-=np.sign(x)*4.8;z+=11.7;d+=3.4
            z+=np.sign(x)*.06*(x-np.sign(x)*58)
        if n.startswith('Hem •'):
            x-=np.sign(x)*4.;d+=15.;z+=1.52
        if group=='35':
            x+=2.8;d-=2.2;z+=5
        if n.startswith('Glove • turned'):d+=.8
        if group=='28' or group=='27':
            # Slight extension of the wrist on the left and adduction of
            # the opposite hand keep both palms legible and relaxed.
            u=smooth(514.,401,z)
            d+=u*(5.+7.*np.sign(x))
            if 'piped' in n or 'padded' in n:
                x-=np.sign(x)*(1.39+2.12*u)
                d-=1.05
            if n.startswith('Glove • digit'):
                x+=np.sign(x)*u*1.
        if group=='24' and n.startswith('Gaiter'):
            z-=10.*smooth(361,386,z)
        if group=='24' and n.startswith('Thigh'):
            z+=1.7*smooth(411,402,z)
        if group in ('22','24') and 'thigh' in n.lower() and 'Linen' in n:
            x0=np.sign(x.mean());x-=x0*.11
        o.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel());o.data.update()
