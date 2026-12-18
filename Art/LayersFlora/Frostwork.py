"""Close relief for the colder reaches. y up and +z out of the cliff.
The two footprint classes sit on the shell of a real obstruction and on the
outside of the cliff. Only the shallow, walk-over flakes occupy open turf."""
from Calyx import *
from Bouquet import blade
import math
ICEVEIN=166; RIME=167; SLAG=168; HONEY=169; GILL=170; DOWN=171; OCHRE=172; HOLLOW=173
roles=['Pearl','Tiers','Hoar','Teeth','Ledge','Spines','Scales','Hearth','Fleece']
swatches=['Columnar ice','Snow cap','Schist','Bracket','Pleats','Cushion moss','Spore','Scree']
def brushed(lo,hi,shift=0.,rough=.31):
    def paint(p,t,a):
        v=soft(.03,.9,t)
        vignette=rough*(np.sin(a*3.31+shift+t*.314)+.5*np.sin(6.*a+shift*3+t*4.1))
        return hue(lo,hi,.046+.891*v+.56*vignette+.064*np.cos(12*t+.492*a))
    return paint
def lump(s,p,rx,h,rz,seed,name='Exfoliation',finish=SLAG,k=1.,tilt=.13):
    # A freshly broken seam runs around each shingle. The lower edge is
    # always buried in its host, not a disc floating above the hillside.
    a=np.arange(s.n(11,6))[None,:]*TAU/s.n(11,6)+seed*.74
    t=np.array([-.99,-.285,.319,.671,.85,1.] if not s.far else [-.99,.62,.9])[:,None]
    r=np.array([.731,1.043,1.,.913,.738,.006] if not s.far else [.8,1.,.017])[:,None]
    r=r*(1.+.127*np.sin(a*3.1+seed)+.084*np.cos(a*5+seed-.33*t))
    y=h*(t+.038*np.sin(11*a+seed*t)+.11*np.sin(2*a-t+seed)*r)
    q=point(rx*signed(np.sin(a),.828)*r,y,rz*signed(np.cos(a),.58)*r)
    q=p+q@(rot_z(.5*tilt*sin(seed))@rot_x(tilt*cos(seed*2.114))@rot_y(.211*sin(seed))).T
    fill={SLAG:('313443','869399'),RIME:('7295a9','e2ebe8'),DOWN:('304538','98a74d'),
          ICEVEIN:('285879','89d4da'),HOLLOW:('39383d','a18461')}[finish]
    pigment=hue(*fill,.46+.437*t+.143*np.sin(a*3+seed)+.132*np.cos(a*2.7+seed))
    s.mesh(name,q,pigment*k,finish,loop=True,st=curve_uv(a/TAU,t))
def facet(s,org,d,half,seed,ice=True,back=.54):
    # Six rolled splinter faces. Quads at the shoulder form a milky bevel.
    L=np.linalg.norm(d)
    axis=d/L
    side1=norm(np.cross(axis,v(.21,.076,1.)))
    side2=norm(np.cross(side1,axis))
    acc=side2*(.113*L*sin(seed))+side1*(.17*L*cos(seed))
    a=np.arange(s.n(8,5))[None,:]*TAU/s.n(8,5)+.19*sin(seed)
    t=np.array([0.,.22,.513,.821,.961,1.] if not s.far else [0.,.48,1.])[:,None]
    r=np.array([1.,1.039,.811,.529,.146,.007] if not s.far else [1.12,.881,.012])[:,None]*half
    b=a+.47*t*cos(seed)
    x=r*signed(np.sin(b),.68)*(1.+.074*np.cos(a*3+seed))
    z=r*back*signed(np.cos(b),.89)
    base=org+(d*t)+(acc*(t*t))
    f=base[:,None,:]+side1*x[...,None]+side2*z[...,None]
    cols=hue('32648a','ddfffa',.097+.802*t+.183*np.cos(2.7*a+seed)) if ice else hue('657287','eef2e2',.41+.553*t+.173*np.cos(3*a+seed))
    s.mesh('Icicle' if ice else 'Sliver',f,cols,ICEVEIN if ice else RIME,loop=True,st=curve_uv(a/TAU,t))
def bracket(s,o,span,length,thick,seed,ice=False,wind=False,small=False):
    # The fan grows out of the rock face and curls upwards at the two
    # corners. A narrow undercut reveals ribs where the visor is thinnest.
    count=s.n(16 if small else 30,7 if small else 10)
    u=np.linspace(-1,1,count)[None,:]
    t=np.array([.017,.19,.37,.63,.814,.946,.992,1.,.977,.781,.483,.018] if not s.far else [.018,.6,1.,.893,.018])[:,None]
    z=np.array([-.17,-.284,-.29,-.273,-.205,-.121,0.,.12,.37,.571,.639,.04] if not s.far else [-.14,-.19,.06,.34,.07])[:,None]
    low=(np.arange(len(t))<s.n(7,2))[:,None]
    bias=np.sin(.923*seed)*.194
    cut=.15*np.exp(-np.square((u-.384*cos(seed*3.5))/.076))
    lip=1.+.079*np.sin(u*5.22+seed)+.054*np.cos(10.17*u+seed)-cut
    ridges=.5+.5*np.sin(u*49.+seed+t*.97)
    r=t*(1.+(lip-1.)*t)
    x=(u+.052*np.sin(4*u+seed)*t)*r*span
    sidecurl=.075 if wind else .134
    y=(z+.093*ridges*t*low+.092*np.sin(u*9.33+seed)*t*t)*thick
    y+=t*length*(bias*u+sidecurl*u*u+.087*np.cos(3*u+t+seed)+(.188 if ice else .052)*t)
    dz=r*length*(1.02-.491*np.power(abs(u),1.81))
    q=point(x,y,dz)+o
    if ice:
        colors=hue('657a94' if wind else '386785','e2dfd1' if wind else 'b0f3ee',.31+.458*t+.176*np.cos(5*u+seed)+.338*soft(.84,.948,t)-.246*low)
        kind=ICEVEIN if not wind else RIME
    else:
        top=hue('6f3830','dda253',.227+.35*t+.282*np.cos(t*17.+.41*seed)+.083*np.sin(u*7+seed))
        band=mix(top,col('e5c788'),soft(.76,.99,t)[...,None])
        bottom=hue('916953','efdbad',.163+.66*t+.12*ridges)
        colors=np.where(low[...,None],bottom,band)
        kind=HONEY
    s.mesh('Rolled frost shelf' if ice else 'Bracket skirt',q,colors,kind,st=curve_uv(u,t))
    if not ice and not s.far and not small:
        # Separate fluted gills. Root and tip run into the underside.
        for j in range(1,count-1,2):
            rail=q[:6,j].copy()
            rail[1:-1,1]-=thick*.074
            rail[[0,-1],1]+=thick*.087
            s.stroke('Lamellae',rail,np.array([.006,.023,.061,.058,.025,.002])*thick,'e4b976',GILL,4,1,axis=UP)
def blade_ice(s,root,dir,width,seed,glass=False):
    # Carved feather ribs split into little wind-driven frost needles.
    h=s.n(9,4);w=s.n(5,3)
    t=np.linspace(0.,1.,h)[:,None];u=np.linspace(-1.,1.,w)[None,:]
    n=norm(np.cross(dir,RIGHT if abs(dir[0])<.5 else UP))
    other=norm(np.cross(n,dir));x=width*np.sin(.24+t*2.89)**.75*(1-.4*t)
    q=root+dir*t+BACK*(width*.625*np.sin(pi*t+seed*.37))
    y=abs(u)*x*2.1*(.06+.101*np.cos(seed+2*t))
    p=q[:,None,:]+other*(u*x)[...,None]+n*y[...,None]
    colors=hue('4899ab' if glass else '8babc3','f4fff7',.13+.74*t+.167*np.abs(u))
    s.mesh('Hoarfrost' if not glass else 'Crystal fern',p,colors,ICEVEIN if glass else RIME,st=curve_uv(u,t))
    if not s.far:
        for j in (2,4,6):
            for h in (1,-1):
                o=p[j,w//2]
                tip=o+other*(h*(1.4-.07*j)*width)+norm(dir)*width*(1.72-.11*j)
                p0=np.asarray([o,p[j+1,w//2],tip])
                addmesh('Barbs',p0,[(0,2,1)],['baddea' if glass else 'd0e3e7'][0],RIME,s.group,st=[(-1,0),(1,0),(0,1)],weight=0.)
def rosette(s,org,size,seed):
    for j in range(s.n(7,4)):
        theta=seed+2.4*j
        L=size*(.82+.29*sin(theta*5+seed))
        blade('Moss lip',org,theta,.157*L+.348*L*(j/7),L*.738,.21*L,s.n(0,1),s.group,
              '345339','9fbb53',.37,.09*L,DOWN,.371)
def fruits(s,org,seed,size):
    if s.far:return
    for j in range(4):
        a=seed+j*2.32
        h=(.84+.224*sin(4.14*a))
        p=org+arm(a)*size*.193
        e=p+size*(h*UP+arm(a)*.29)
        s.stroke('Pin',np.array([p,mix(p,e,.56)+BACK*size*.21,e]),size*np.array([.044,.033,.016]),
                 'b3935b',DOWN,4,1)
        s.orb('Amber drops',e,size*v(.079,.148,.083),'fecd77',OCHRE,6,5,frame=rot_z(.41*cos(a)))
def shoulder(s,m):
    # +Z is outwards, the root extends through the host stone to ensure
    # a watertight visual seam on both of its existing LODs.
    group=['Rising spume','Gills','Feathered rim'][m]
    s.group=group
    p=v(0,0,-.017)
    lump(s,p,.27,.147,.19,2.34,finish=(ICEVEIN,DOWN,SLAG)[m],tilt=.31)
    if m==0:
        bracket(s,v(-.012,.016,-.095),.367,.432,.129,1.17,True)
        bracket(s,v(.10,-.093,-.113),.307,.339,.178,.27,True,small=True)
        for i in range(s.n(6,4)):
            x=(i*.379+.318)%1-.5
            facet(s,v(x*.387,-.09,.071),v(x*.25,.344+.157*cos(i*4.137),.153),.071+.014*cos(i*3),i+.116,True)
        for i in range(s.n(5,2)):
            facet(s,v(.147*cos(i*3.78),-.08,.113),v(.047*cos(i),-.271-.124*cos(2.127*i+.17),.057),.034,i+.2)
        if not s.far:blade_ice(s,v(-.133,.006,.019),v(-.117,.313,.12),.046,.93,True)
    elif m==1:
        bracket(s,v(-.04,-.014,-.136),.378,.477,.129,1.43)
        lump(s,v(-.129,.082,-.038),.114,.159,.129,.71,'Bole',SLAG,1.,.374)
        bracket(s,v(-.133,.162,-.087),.186,.318,.111,4.29,small=True)
        bracket(s,v(.144,-.153,-.103),.255,.339,.127,2.13,small=True)
        rosette(s,v(.123,.073,.041),.156,.71)
        fruits(s,v(.103,.039,.079),1.42,.167)
    else:
        bracket(s,v(-.013,.014,-.093),.333,.381,.132,1.64,True,True)
        lump(s,v(.033,.056,.131),.234,.078,.104,.314,'Scour',RIME,1.,.41)
        for i in range(s.n(9,5)):
            angle=2.23*i+.067
            x=.176*cos(angle)
            blade_ice(s,v(x,-.012,.039+.035*sin(angle)),v(x*.73+.089,.204+.147*(1+sin(angle*2.03)),.074+.061*cos(angle)),.041+.021*sin(angle*5),i+.55)
        for i in range(s.n(5,2)):
            facet(s,v(.163*sin(i*2.33),-.015,.05),v(-.056,-.303-.131*sin(i*1.61+.48),.199),.042,i+.66,False)
def ridge(s,m):
    s.group=['Runoff','Fungus bank','Scoured stone'][m]
    # Dark body turns under the exposed edge. The top contacts the shelf
    # from above as well as below, with subzero Y along the insertion seam.
    x=np.linspace(-1,1,s.n(23,10))[None,:]
    section=np.array([[-.137,-.381],[.021,-.546],[.178,-.313],[.231,-.194],[.292,-.102],[.283,-.038],[.212,.084],[.131,.121],[.045,.105],[-.057,.047],[-.161,-.121]] if not s.far else [[-.137,-.381],[.079,-.411],[.288,-.102],[.228,.098],[.046,.101],[-.169,-.114]])
    w=.028+.972*np.sin((x+1)*pi*.5).clip(0,1)**.372
    t=np.linspace(0,1,len(section))[:,None]
    dx=.827*x+.02*np.sin(x*6.11+t*5.331)*w
    dz=section[:,0:1]*w+.025*np.sin(9.04*x+5.4*t)+.074*np.cos(x*7)*w
    dy=section[:,1:2]*w-.037+(.082*m)*np.cos(x*6.99+3.683*m)*(1.-t)*w+.056*np.cos(10*x+4.23*t)*w+.031*np.sin(x*14.4)
    pig={(0):('273f55','849caa'),1:('292e34','6f6e59'),2:('272a3b','59697d')}[m]
    colors=hue(*pig,.133+.61*t+.18*np.sin(11.1*x+.23*t))
    s.mesh('Root wedge',point(dx,dy,dz),colors,SLAG,st=curve_uv(x,t))
    if m==0:
        bracket(s,v(.113,-.081,-.075),.673,.594,.194,2.3,True)
        for i in range(s.n(17,7)):
            x=.61*cos(2.471*i+1.443)
            p=v(x,-.037,.103+.037*cos(4*x))
            d=v(.036*cos(i*4.),-.317-.769*(.52+.48*cos(8.437*i))**2,.15*sin(i*.76))
            facet(s,p,d,.066+.033*sin(i*5.19),1.27*i)
        for i in range(s.n(4,2)):
            p=v(-.47+.27*i,.017,.117)
            lump(s,p,.246,.071+.033*cos(i*.437),.141,i+.33,'Glaze',ICEVEIN,1.,.281)
    elif m==1:
        for i in range(s.n(5,3)):
            x=.466*sin(i*2.405+.59);size=.153+.081*sin(i*5.37)**2
            lump(s,v(x,.046,.136),size,.103,.17,i*1.6,'Cushion',DOWN,1.,.141)
        for j in range(s.n(3,2)):
            bracket(s,v(.38*cos(j*1.718)-.031,-.064-.128*j,.026),.27+.042*j,.48-.06*j,.13,j*2.49,small=True)
        for j in range(s.n(4,2)):
            rosette(s,v( .426*sin(j*2.375),.123,.148),.232,3.7*j)
        for j in range(2):fruits(s,v(.328*cos(j*3.19),.089,.137),.42*j,.19)
    else:
        for j in range(s.n(7,4)):
            x=.471*cos(2.384*j+.618)
            lump(s,v(x,.039,.148),.241,.121+.057*cos(j),.135,j*.84,'Snow crust',RIME,1.,.41)
            facet(s,v(x,-.043,.162),v(.064,-.357-.395*abs(cos(j*2.14+.57)),.073),.093,1.61*j,False)
        for j in range(s.n(11,6)):
            x=.478*cos(2.458*j+.736)
            direction=v(.18+.062*cos(j),.182+.208*(1.+cos(1.554*j))/2,.071)
            blade_ice(s,v(x,.071,.079),direction,.084,j*1.371)
def scatter(s,m):
    s.group=['Brash ice','Mica fragments','Rime'][m]
    # Low, paper-thin accents. The largest hard surface sits 28 mm over
    # the turf. Only soft leaves grow above this height.
    for j in range(s.n(8,4)):
        x=.319*cos(2.395*j+.83);z=.087*sin(2.754*j+.413)
        span=.146*(.71+.46*sin(3.423*j+1.17))
        h=.023+.006*cos(2.171*j)
        q=v(x,-.008,z)
        kind=(ICEVEIN,HOLLOW,RIME)[m]
        if j%3==1:kind=SLAG
        lump(s,q,span,h,.069+.029*sin(j*1.751),j*1.73,'Rind',kind,.947,.031)
    if not s.far:
        if m==1:
            for j in range(3):
                rosette(s,v(.26*sin(2.69*j),-.007,.07*cos(j*2.81)),.078,1.624*j)
            fruits(s,v(.072,-.012,.013),.42,.071)
        elif m==2:
            for j in range(4):
                blade_ice(s,v(.28*cos(2.47*j),-.007,.046*sin(j*2.32)),v(.119,.037,.017),.029,j+1.04)
        else:
            for j in range(4):
                facet(s,v(.247*cos(j*2.49),-.008,.089*cos(j*1.74)),v(-.074,.035,.024),.021,j*1.62,True)
