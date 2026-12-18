"""Living forms for the open glade, laid out at the scale of one flower."""
from Geo import *
STAR='01 Everlasting';GRASS='02 Tufts';GRACE='03 Veined leaves';FLAKE='04 Wind';THATCH='05 Surface plants'
def bouquet(nm,ring,start,tip,half,c,leaf_type,group,bends,lo,lean=.27,flip=False,soft_normals=.64,twirl=0.,coverage=.27,crown=0.):
    # A creased, tapered fan on a curve. Each vertex has a bend amount
    # and a swatch at the root and tip. Smaller LODs keep the same perimeter.
    forward=v(sin(ring),0.,cos(ring))
    side=v(cos(ring),0.,-sin(ring))
    if lo==2:u=np.array([0.,.59,1.])[:,None];k=np.array([-1.,1.])[None,:]
    elif lo==1:u=np.array([0.,.493,.79,1.])[:,None];k=np.array([-1.,1.])[None,:]
    else:u=np.array([0.,.24,.44,.676,.872,1.])[:,None];k=np.array([-1.,-.41,0.,.41,1.])[None,:]
    if crown and lo==0:
        u=np.array([0.,.158,.297,.519,.748,.889,.961,.991,1.])[:,None]
    w=half*(.009+np.clip(np.sin(pi*u),0.,1.)**.71*(.758+.459*u))
    if crown:
        w=half*(.012+np.clip(np.sin(pi*u),0.,1.)**.57*(.739+.476*u))
    xyz=(u[...,None]*np.array(tip)+(1.-u[...,None])*np.array(start))
    xyz=xyz+np.sin(pi*u)[...,None]*(bends[0]*forward+bends[1]*Yup+bends[2]*side)
    radial=(np.cos(lean+twirl*u)[...,None]*side+np.sin(lean+twirl*u)[...,None]*Yup)
    P=xyz+radial*(k*w)[...,None]+Yup*(coverage*w*abs(k))[...,None]
    if crown:
        s0=np.sin(pi*u)
        # Fold up the margins and bow the tip, preserving a shallow throat.
        P+=Yup*(half*(.116*k*k*s0-.181*soft(.68,1.,u)+.096*k*s0*np.sin(u*3.4+ring*2.1)))[...,None]
        P+=forward*(half*.07*np.cos(4.73*k+ring)*s0)[...,None]
    if leaf_type==55:
        turn=.088*np.sin(14.6*u+ring)+.143*np.sin(9.2*u+ring*2.4+.85*k)
        P+=Yup*(w*(turn*k*k-.22*abs(k)+.173*np.exp(-k*k*19)))[...,None]
        P+=side*(w*(.111*k*np.sin(13.*u+ring)))[...,None]
        P+=Yup*(soft(.66,1.,u)*half*(-.43+.364*np.sin(ring*3.)))[...,None]
    if crown:
        lift=.093*np.sin(8.54*u+ring*3.7+.85*k)
        P+=Yup*(w*(lift-.163*s0*(1.-k*k)))[...,None]
        P+=side*(w*lift)[...,None]
        P+=forward*(soft(.72,1.,u)*half*(-.24+.19*np.sin(ring*9.)+.142*k))[...,None]
    n=norm(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)))
    n=np.where(n[:,:,1:2]<0,-n,n)
    n=norm(n*(1.-soft_normals)+soft_normals*(Yup+.214*forward))
    pigment=color(c,.703+.303*soft(.0,.65,u)+.101*k+.059*(1.-abs(k)))
    if crown:
        pigment=color(c,.947+.041*soft(.37,.9,u)+.015*k+.013*abs(k))
        pigment=mix(pigment,col('e1a7b0'),(.657*soft(.535,.0,u)+.0*k)[...,None])
        pigment+=.51*soft(.36,.0,abs(k))[...,None]*[1.,2.,2.]
        pigment+=np.exp(-np.square(k/.13))[...,None]*[-9.,-11.,-5.]
    st=np.stack(np.broadcast_arrays(k,u),-1)
    return sheet(nm,P,pigment,leaf_type,group,n=n,reverse=not flip,st=st,weight=1.)
def blade(a,r,h,w,u,lo,kind,group,c,spread=.013):
    s=v(cos(a),0,-sin(a))
    t=v(sin(a),0,cos(a))
    b=t*r+v(0,-.013,0)
    tip=b+Yup*h+t*u+s*spread
    n=norm(t*.283+Yup)
    if lo==2:
        p=np.array([b-s*w,b+s*w,tip])
        return addmesh('Grass point',p,[(0,2,1)],color(c,[.68,.706,1.07]),kind,group,
                   st=np.array([(-1.,0.),(1.,0.),(0.,1.)]),n=np.tile(n,(3,1)),weight=1)
    ct=2 if lo==1 else 4
    g=np.linspace(0,1,ct)[:,None]
    ix=np.array([-1.,1.])[None,:]
    mid=mix(b,tip,g[...,None])+np.sin(g*pi)[...,None]*(.142*h*Yup-.191*u*t)
    p=mid+(w*ix*(1.03-g**1.75))[...,None]*s
    st=np.stack(np.broadcast_arrays(ix,g),-1)
    colr=color(c,.596+.472*soft(.012,.915,g)+.044*ix)
    return sheet('Swept grass',p,colr,kind,group,st=st,n=np.broadcast_to(n,p.shape),reverse=True,weight=1)
def reeds(lod,index=0):
    r=np.random.default_rng(6303+index)
    count=15 if index==0 else 10
    for i in range(count):
        a=i*2.404+r.uniform(-.23,.23)
        color=palette('418136','93cd48',r.uniform(.067,.998))
        d=r.uniform(.007,.061)
        rise=r.uniform(.068,.157) if index==0 else r.uniform(.101,.208)
        wid=r.uniform(.007,.015) if index==0 else r.uniform(.009,.016)
        dist=r.uniform(.011,.098)
        offset=r.uniform(-.024,.024)
        if i<[count,count-4,5][lod]:
            blade(a,d,rise,wid*[1.,1.211,1.868][lod],dist,lod,51,GRASS,color,offset)
def flower(lod,index=0):
    rng=np.random.default_rng(4246+index)
    # The corolla sits to one side of a curved green stem.
    m=[.046,.063,.057][index]
    y=[.161,.19,.118][index]
    o=v(-.018,y,.016)
    cap=['fcf7fc','f6effb','fffbfb'][index]
    a0=[.68,1.72,2.98][index]
    count=[6,7,6][index]
    if lod<=1:
        tube('Stalk',[(.0,-.021,.0,.0028),(.002,y*.524,.005,.0022),(*o,.0023)],
              '5d973e',52,STAR,seg=5 if lod==0 else 3,k=2 if lod==0 else 1)
        for i in range(4 if lod==0 else 3):
            a=a0+i*pi*.637
            base=v(.0,.012,.0)
            tem=base+v(sin(a)*.047,.065+cos(i*1.61)*.023,cos(a)*.047)
            bouquet('Basal leaf',a,base,tem,.012,'519b51',51,STAR,(-.01,.013,.004),min(lod+1,2))
    for j in range(count):
        a=j*2*pi/count+a0+rng.uniform(-.11,.11)
        rad=m*rng.uniform(.932,1.13)
        reach=v(sin(a),0,cos(a))*rad
        h=m*(.197+.288*cos(a-a0)+.117*sin(a*3)+[.01,.298,.527][index])
        W=m*(.332 if index!=1 else .298)*rng.uniform(.949,1.16)
        end=o+reach+v(.002,h,.002)
        edge=rng.uniform(-.19,.19)
        if lod==0:
            bouquet('Six ray • curled petal',a,o,end,W,cap,53,STAR,(m*.051,-m*.056,.001),0,lean=edge,soft_normals=.292,twirl=.224,coverage=.366,crown=1.)
        elif lod==1:
            side=v(cos(a),0,-sin(a))+Yup*edge
            mid=mix(o,end,.52)
            # Preserve enough width where the lobes overlap at medium distance.
            near=mix(o,end,.384)+Yup*(.049*W)
            far=mix(o,end,.775)+Yup*(.16*W)
            p=np.array([o,near-side*W*.91,near+side*W*.91,far-side*W*.918,far+side*W*.918,end])
            uv=np.array([(0.,0.),(-1.,.384),(1.,.384),(-1.,.775),(1.,.775),(0.,1.)])
            n=norm(Yup-.428*(h/rad)*reach/rad-.13*side)
            colr=np.array([col('c6acd6'),col('f1e6f8'),col('f3eaf6'),col(cap),col(cap),col(cap)])
            addmesh('Open bloom',p,[(0,1,2),(2,1,3),(2,3,4),(4,3,5)],colr,53,STAR,uv,n=np.tile(n,(6,1)),weight=1)
        else:
            side=v(cos(a),0,-sin(a))
            mid=mix(o,end,.526)
            p=np.array([o-.02*reach,mid-side*W*1.18,mid+side*W*1.18,end])
            uv=np.array([(0.,0.),(-1.,.51),(1.,.51),(0.,1.)])
            n=norm(Yup+.245*reach/max(m,.001)-v(.0,.0,.245))
            colr=np.array([col('e3d7f2'),col(cap),col(cap),col(cap)])
            addmesh('Petal',p,[(0,1,2),(2,1,3)],colr,53,STAR,uv,n=np.tile(n,(4,1)),weight=1)
    if lod==0:
        blob('Amber pistils',o+[0,.002,0],(.0079,.0051,.0078),'e3a442',54,STAR,rng,segments=8,layers=5,power=1.)
        for i in range(7):
            a=.51+i*pi*2./7.
            top=o+v(sin(a)*.008,.0084+.0017*sin(8.55*i),cos(a)*.008)
            tube('Filament',[(*o,.0012),(*top,.00122)],'f6da8e',54,STAR,seg=4,k=1)
            blob('Stamen',top,(.00144,.00192,.00148),'ffdd7a',54,STAR,rng,segments=4,layers=3)
    elif lod==1:
        ang=np.arange(6)*pi/3
        p=o+point(.009*np.sin(ang),.003,.009*np.cos(ang))
        addmesh('Corolla center',p,[(0,j,j+1) for j in range(1,5)],'f7dc73',54,STAR,n=np.tile(Yup,(6,1)))
def broad(lod,index=0):
    r=np.random.default_rng(2215+index)
    for i in range([14,10,6][lod]):
        a=i*2.408+r.uniform(-.29,.29)
        t=v(sin(a),0,cos(a))
        h=r.uniform(.142,.368)
        d=r.uniform(.096,.29)
        base=v(.0,-.027,.0)
        end=t*d+v(.0,h,.0)
        c=palette('145746','88bd4a',r.random())
        end+=Yup*(.017*sin(a*3.55))
        bouquet('Palmate leaf',a,base,end,r.uniform(.022,.048),c,55,GRACE,(-.043,.082,.019),lod,lean=r.uniform(-.44,.383),soft_normals=.34,twirl=.515)
def spore(lod):
    o=v(0,0,0)
    bouquet('Blown petal',.96,o,v(.044,.014,.036),.019,'fff8fd',58,FLAKE,(.007,.006,.001),lod,lean=.28,soft_normals=.785)
species=[('Fescue',reeds,0),('Spike',reeds,1),('Eden',flower,0),('Bold',flower,1),('Lilac',flower,2),('Bay',broad,0),('Calm',spore,None)]
from Adnate import species as aerophytes
species+=aerophytes
def templates():
    pieces=[]
    for name,fn,idx in species:
        for lod in [0,1,2]:
            start=len(data)
            if idx is not None:fn(lod,idx)
            else:fn(lod)
            for part in data[start:]:part['group']+=' • '+name+' '+str(lod)
            pieces.append((name+str(lod),start,len(data)))
    return pieces

