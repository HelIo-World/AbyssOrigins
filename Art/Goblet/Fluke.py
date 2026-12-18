"""Continental shelf landmarks. Shape vocabulary derived from the small
cross-sections in Layer4/002 and 004. In each master the near side is -Z.
No photograph, screen art or prebuilt topology is loaded.
"""
from Thermal import *
from Swale import at,veil
# Tailor long fused blades along plumb ribs, including hollows at each inflection.
# Width is measured along the arc of the wall, depth across its exposed face.
SEA=('111e29','293d4c','42617a','728eac','deedf0')
GULL=('15252d','1f3d48','3e646e','86a8aa','ecf9db')
INDIAN=('0a1827','213248','394b6e','748398','cbdfdf')
FOG=('1b1d2d','2a344c','516375','a1b5b9','eaf8ef')
FROZEN=('222239','334150','465c6a','96aaac','dbe8e7')
ELL=('111926','192433','284754','6a8891','dee7e7')
BONE=('222434','313d50','526c79','8598a2','c7e2e3')

def spine_tone(t,palette):
    k=np.array([col(c) for c in palette])
    return point(*[np.interp(t,[0.,.193,.477,.764,.996],chan) for chan in k.T])

def billow(s,label,rows,palette,seed,frost=False,small=False,openings=0,blades=0,etch=True):
    path=spline(rows,s.n(3 if small else 5,1 if small else 2))
    P=path[:,:3]
    L=np.gradient(P,axis=0)
    F=norm(L)
    G=RIGHT if abs(np.dot(F[0],BACK))>.957 else BACK
    A,B=axes(F,G)
    j=path[:,5,None,None]
    U=A*np.cos(j)+B*np.sin(j)
    W=B*np.cos(j)-A*np.sin(j)
    u=path[:,3,None].clip(.008)
    d=path[:,4,None].clip(.006)
    t=np.linspace(0.,1.,len(path))[:,None]
    k=s.n(13 if small else 41,6 if small else 14)
    ang=np.arange(k)[None]*TAU/k
    yaw=.042*np.cos(t*4.241+seed)+.06*np.sin(3*ang+seed*.21)
    a=ang+yaw
    fr=1.-soft(.79,.991,t)
    flank=np.cos(9.*a+seed*.811+.566*t+np.sin(5*a)*.28)
    gram=np.cos(17.*a-seed*3.11+np.sin(t*4.31)*.831)
    rough=.107*np.sin(3.*a+.12*seed+.76*t)+.058*np.cos(5*a+seed+.711*t)
    rough+=.056*flank+.029*gram+.017*np.cos(8.*a+t*14+seed)
    taper=.537 if frost else .512
    ang_z=signed(np.cos(a),taper)
    # Open the face into a concave fan near the end, keeping some thickness.
    rib=u*(1.+rough)*signed(np.sin(a),.734 if frost else .712)
    bow=(.217*np.sin(ang+.34*t)**2-.103)*soft(.127,.412,t)
    cross=d*(1.+rough+.103*flank+.043*gram)*ang_z-bow*u
    long=(.26*np.cos(5*a+seed*.258)+.121*np.cos(9*a+seed))*d*(.31+soft(.42,.913,t))
    # Front grooves and raised plates continue over the broken ends.
    mesh=P[:,None]+rib[...,None]*U+cross[...,None]*W+long[...,None]*F[:,None,:]
    col_scale=np.clip(.31+1.03*t+.157*rough,.16,.99) if frost else .177+.718*t+.29*rough
    depth=.113*np.cos(3*a+seed)+.071*gram+.026*np.sin(t*37.+seed+3*a)
    trim=np.clip(flank,0.,1.)**4
    rgb=spine_tone(col_scale+depth*.412,palette)
    rgb*=np.maximum(.46,.932+.23*flank+.137*gram+.13*np.cos(3*a+seed))[...,None]
    rgb=hue(rgb,palette[4],(.067+.21*t)*trim)
    if frost:
        rgb=hue(rgb,'e8f2ee',.39*soft(.73,.92,t+.094*flank))
    else:
        rgb=hue(rgb,'597874',.49*soft(.218,.651,rough+.27*fr))
        rgb=hue(rgb,palette[0],.371*soft(.416,.904,-gram)*fr)
    radial=norm(mesh-P[:,None])
    material=ICE if frost else ROCK
    s.mesh(label,mesh,rgb,material,loop=True,st=curve_uv(ang/TAU,t))
    # Seal the small broken ends with a sloped field of triangles.
    for idx,ori in ((-1,1),(0,-1)):
        cap=np.vstack((mesh[idx],np.mean(mesh[idx],axis=0)+ori*F[idx]*d[idx,0]*.19))
        cols=np.vstack((rgb[idx],np.mean(rgb[idx],axis=0)*(1.116 if idx else .724)))
        face=np.array([[m,(m+ori)%k,k] for m in range(k)])
        addmesh('Weathered cut',cap,face,cols,material,s.group)
    if s.far or small:return mesh,radial
    rng=np.random.default_rng(round(abs(seed)*38117))
    if etch:
        for i in range(17 if frost else 13):
            a0=(.476+i*.381966+.034*seed)%1.
            t0=rng.uniform(.092,.804)
            t1=min(.992,t0+rng.uniform(.143,.581))
            tx=np.linspace(.0,1.,s.n(11,5))
            az=a0+.004*np.sin(tx*5.47+seed*.783)+.009*np.sin(2.*tx+seed)
            h=mix(t0,t1,tx)
            n=at(radial,h,az)
            roots=at(mesh,h,az)
            w=(.012+.018*cos(i*2.387+seed)**2)
            r=(.021+np.sin(tx*pi)**.667)*w
            q=roots-n*.002
            s.stroke('Oxide streak' if not frost else 'Etched flute',q,r,palette[3] if i%4 else palette[1],material,4,1)
    for i in range(openings):
        u=(.43+.11*sin(1.81*i+seed)+i*.778)%1.
        h=.292+.429*cos(i*1.821+.173*seed)**2
        p=at(mesh,h,u)
        normal=norm(at(radial,h,u))
        tangent=norm(at(mesh,h+.025,u)-at(mesh,h-.025,u))
        side=norm(np.cross(tangent,normal))
        e=norm(np.cross(normal,side))
        mat=np.stack([side,e,normal],axis=-1)
        r=.151+.288*sin(4.71*i+seed)**2
        s.orb('Cupule',p-normal*r*.116,(r*.799,r*1.16,r*.311),palette[0],ROCK,
              11,6,frame=mat,power=.749,ruffle=.103)
        s.ellipse('Ridge',p+normal*r*.054,r*.794,r*1.18,r*.122,palette[2],
                  ROCK,axes=(side,e),steps=12,seg=5,span=(-.44*pi,.801*pi))
    for i in range(blades):
        f=(i+.131)/blades
        u0=(.21+.661*f+.131*sin(seed+4.12*i))%1.
        h=.219+.557*cos(i*7.14+.41*seed)**2
        p=at(mesh,h,u0)
        n=norm(at(radial,h,u0))
        tangent=norm(at(mesh,h+.021,u0)-at(mesh,h-.021,u0))
        length=.49+.941*sin(6.77*i+seed)**2
        q1=p+.811*length*tangent+.327*length*n
        q2=p+length*1.51*tangent+length*n*(.643+.417*cos(i*1.46+seed)**2)
        a=.167+.164*sin(i*2.791+seed)**2
        r=[[*(p-.287*n),a,a*.837],[*p,a*1.196,a],[*q1,a*.66,a*.399],[*q2,.018,.013]]
        o=s.pipe('Scarred ridge',r,palette[3],material,7,2,axis=norm(np.cross(n,tangent)),power=.714,rough=.147)
        t2=np.linspace(0.,1.,len(o['c'])//7)
        color=spine_tone(h+.157*(t2-.172),palette)
        set_look(o,np.repeat(color,7,axis=0))
    return mesh,radial

def slip(s,exposed,seed):
    """A chipped shear runs across each bed at a slight angle.
    Geometry and occluded lip stay connected to the same displaced face."""
    M,N=exposed
    rng=np.random.default_rng(round(seed*1697))
    for i in range(8):
        a0=.247+.358*rng.uniform()
        if i%3==0:a0=rng.uniform(.047,.711)
        a1=a0+rng.uniform(.099,.372)
        t0=rng.uniform(.249,.827)
        h0=rng.uniform(.052,.193)*(-1. if i%3==0 else 1.)
        u=np.linspace(0.,1.,s.n(19,9))
        t=t0+h0*(u-.5)+.008*np.sin(12.71*u+seed+i*4.811)+.004*np.sin(28.79*u+i)
        # a few lacunae along the upper edge of the strata
        step=soft(.543,.563,u)*.036*abs(sin(i+seed))
        t+=step
        z=(.029+.146*np.sin(pi*u)**.679)*(.873+.128*np.cos(7.991*u+seed))
        shell=np.array([-.169,-.027,-.012,.019,.054,.691])[:,None]
        height=shell*z+t
        a=a0+(a1-a0)*u[None]+shell*.019
        normal=norm(at(N,height,a))
        foot=at(M,height,a)
        gain=(.039+.679*abs(sin(i*7.17+seed)))*z
        f=foot+normal*(gain*np.array([-.47,-.026,.43,.89,.95,-.09])[:,None])[...,None]
        rgb=hue('2a414e','678898',.479+.41*np.sin(2*u+seed+i)+.063*np.cos(7.*u-seed))
        C=rgb[None]*np.array([.589,.436,.523,1.536,1.393,.661])[:,None,None]
        s.mesh('Weathering horizon',f,C,ROCK)
        if i%2==0:
            s.stroke('Calcite band',f[3],.019*(.08+np.sin(u*pi)**.47),'a4bbb2',ROCK,4,1)

def ebb(s,surf,seed,n=7):
    M,N=surf
    rng=np.random.default_rng(round(seed*1439))
    for i in range(n):
        u=.201+.567*sin(seed+i*.737)**2
        h=.168+.537*sin(1.981*i+seed*3.771)**2
        p=at(M,h,u);d=norm(at(N,h,u))
        r=.173+.457*cos(i*2.371+seed)**2
        a=seed+i*2.399
        o=s.orb('Moss drift',p-d*r*.271,(1.413*r,.421*r,.846*r),
           '557a3d',MOSS,s.n(11,6),s.n(6,4),frame=rot_y(a*.6),power=.733,ruffle=.161)
        palette_y(o,'193c31','8ea342',p[1]-.316*r,p[1]+.364*r)
        if s.far:continue
        for j in range(2):
            az=a+j*1.991
            b=arm(az)
            r0=r*rng.uniform(.4,.76)
            q=p+.66*r*b+.283*r*UP
            spray(s,q,.728*r0,az,.973,'a0b953',.153)
            if (i+j)%3==0:chain(s,q-.056*UP+r*.096*b,r*2.679,az,r*1.13,True)
    if s.far:return
    for i in range(8):
        a=.193+.641*sin(i*.441+seed)**2
        h=.193+.516*cos(i*1.793-seed*.771)**2
        p=at(M,h,a)
        d=norm(at(N,h,a))
        for j in range(2+(i%2)):
            r=.093*abs(cos(4.821*j+seed))+.077
            x=p+d*r*.067+RIGHT*(j-1)*.081+UP*.066*j
            normal=unit(d*.71+UP*.63)
            lens=rootframe(p,normal)@rot_y(2.398*i+.42*j)
            path=r*np.array([[-.88,.39,.491],[.111,.397,.571],[.495,.76,.861],
                  [.657,.817,.939],[.703,.514,.743],[.295,.156,.219],[.171,.031,.021]])
            o=s.lathe('Trumpet lichen',x,path,'876237',MOSS,7,1,frame=lens,power=.918)
            set_look(o,np.repeat(np.array([col(c) for c in
                    ('271e27','483239','8e5729','cf9d33','e9c765','713b20','35272c')]),7,axis=0))
            if j==0:
                stem=x-.029*normal
                for k in range(3):
                    direction=lens@arm(1.524*k)
                    s.blade('Sporangium',stem,stem+.241*direction+.037*UP,.057,unit(np.cross(direction,normal)),
                       '385139','94a643',bend=.121*normal,roll=.55,steps=4,cols=3,weight=.293)
def crests(s):
    s.group='01 Surge strata'
    # In cross-section, crests bend up out of a westward continuum.
    # The largest has a thick swept underside and curls back into the air.
    ridge=[
      [[-3.9,-1.66,1.918,4.94,3.16,.09],[-4.62,2.74,1.817,4.27,2.63,.174],
       [-5.967,5.73,1.445,3.481,2.225,.268],[-6.44,9.281,1.21,2.618,2.346,.211],
       [-5.631,11.997,.981,1.945,1.873,.181],[-4.311,13.984,.711,1.581,1.522,.124],
       [-2.947,14.916,.415,1.113,1.175,.172],[-.913,15.134,.214,.603,.664,.188],
       [.631,14.772,-.117,.176,.281,.24],[1.04,14.373,-.476,.025,.037,.411]],
      [[.63,-1.471,1.82,3.197,2.41,.094],[-.19,1.812,1.83,2.479,2.017,.169],
       [-1.911,3.638,1.476,2.146,1.438,.17],[-2.746,6.482,1.123,1.399,1.427,.249],
       [-2.376,8.417,.771,1.29,.832,.266],[-.714,10.616,.457,.729,.657,.316],
       [.849,11.05,.117,.191,.172,.31],[1.477,10.866,.09,.037,.038,.3]],
      [[4.717,-1.763,2.869,4.736,2.62,-.091],[4.291,1.091,2.617,3.513,2.459,.036],
       [2.38,4.52,2.181,3.056,2.141,.371],[2.625,7.516,2.718,2.186,1.896,.196],
       [4.555,10.561,2.951,1.571,1.442,.144],[6.51,12.471,2.887,1.121,1.037,.073],
       [7.815,13.58,2.239,.551,.439,.078],[8.878,14.06,1.403,.179,.311,.136]],
      [[7.7,-1.891,1.071,3.516,2.54,-.273],[7.168,1.482,1.041,2.481,1.87,-.171],
       [5.789,3.671,.499,1.942,1.247,-.117],[6.048,6.173,.55,1.181,1.209,-.196],
       [7.181,7.614,.073,.761,.711,-.177],[8.834,8.388,-.378,.279,.292,-.192],
       [9.766,8.951,-.913,.026,.043,-.213]],
      [[-7.989,-1.251,.138,2.852,2.41,.379],[-8.392,1.67,-.942,2.111,1.97,.214],
       [-8.931,4.873,-1.374,1.183,1.216,.087],[-8.511,7.429,-1.61,.731,.859,.367],
       [-7.879,9.148,-1.594,.229,.312,.156],[-7.243,9.78,-1.489,.02,.036,.327]],
      [[-2.13,-1.373,-1.41,4.178,1.931,.184],[-3.273,1.113,-1.427,2.971,1.578,.231],
       [-4.601,2.338,-1.228,2.286,1.307,.287],[-5.678,4.189,-1.261,1.393,.821,.328],
       [-5.884,6.578,-1.587,.834,.627,.117],[-5.113,8.576,-1.892,.379,.363,.166],
       [-4.831,9.192,-2.106,.171,.199,.11]],
      [[4.372,-1.194,-1.446,3.064,1.984,-.116],[2.181,1.781,-1.749,2.373,1.273,-.076],
       [1.18,3.124,-1.611,1.73,1.471,.127],[1.436,5.311,-1.498,1.037,.886,.163],
       [2.647,6.348,-1.568,.569,.693,.07],[3.631,7.048,-1.249,.177,.316,.177],
       [4.286,7.193,-.847,.273,.201,.191]]]
    levels=[]
    for j,rows in enumerate(ridge):
        surface=billow(s,'Wave abrasion',rows,[SEA,GULL,INDIAN,SEA,GULL,SEA,GULL][j],
            1.571+2.71*j,openings=3 if j%3 else 4,blades=6)
        levels.append(surface)
        if not s.far:slip(s,surface,1.041+j*3.941)
        # The bedding splits into plates and forks in the direction of the crest.
        for i in range(3 if not s.far else 2):
            start=levels[j][0]
            turn=.271*i+.243
            base=at(start,.217,turn)
            arc=[base-UP*.873-norm(at(surface[1],.217,turn))*.41]
            for h in (.333,.464,.568,.72):
                arc.append(at(start,h,turn))
            tip=arc[-1]+.849*norm(arc[-1]-arc[-2])+(.823+.378*cos(j*4.701+i))*norm(at(surface[1],.72,turn))
            offset=arm(j*2.397+i*2.114)
            ctrs=np.vstack([*arc,tip])
            ctrs[:-1]+=offset*.157
            cr=1.167 if j<3 else .759
            path=np.column_stack((ctrs,np.array([.635,.688,.63,.561,.373,.019])*cr,
                                 np.array([.481,.62,.367,.291,.165,.037])*cr,np.repeat(.257,len(ctrs))))
            billow(s,'Cracked strata',path,GULL if i%2 else SEA,i*1.717+1.147*j+.42,small=True)
    s.group='02 Rain shadow'
    for j,m in enumerate(levels):
        ebb(s,m,2.871+1.75*j,7 if not s.far else 3)
    for j,(a,b,x,h,u,t,sag) in enumerate([(0,1,.484,.686,.584,.67,1.286),(2,3,.478,.63,.692,.734,1.136),
                                      (5,6,.573,.644,.443,.57,2.143),(6,3,.541,.861,.385,.659,1.632)]):
        p=at(levels[a][0],h,x)
        q=at(levels[b][0],t,u)
        veil(s,p,q,sag,2.371+2.719*j,.891+.267*j,thick=j%3==0)
    s.group='03 Backwash shale'
    for i in range(s.n(21,9)):
        a=i*2.399
        x=9.211*cos(a)
        z=-2.227-1.411*sin(a)*(.134+.866*abs(sin(a)))
        r=(1.311+.777*cos(i*1.376)**2) if i<9 else .668+.616*cos(i*1.871)**2
        p=v(x,-.416,z)
        facies(s,p,v(1.238*r,r*.817,.824*r),i+1.781,True,master=i<4,mossy=i%3!=2,worn=.831,tilt=.19)
        if i%4==0:
            s.flake('Shale sliver',p+v(.21,r*.818,.07),rot_x(.088)@rot_z(.241),r,r*.937,r*.167,
                '263e48','617f88',ROCK,i*1.673)
        if s.far:continue
        for k in range(3):
            q=p+r*(.738*arm(1.227*i+2.012*k)+.716*UP)
            spray(s,q,.339+.273*cos(a+k)**2,1.173*i+k*1.714,.841,'849c48')
            if k%2:continue
            h=.311+.39*cos(1.173*k+i*2.331)**2
            w=.182*r
            s.vein('Bluestone',p+.521*r*arm(a+k),h*UP+.44*arm(a+k),w,
                   GULL,ROCK,broken=i%2==1,seed=1.311*i+k,prongs=5,jewel=False)
def scene(name,low):
    s=Quarry(low,19557)
    if name=='Wave':
        crests(s)
    elif name=='Support':
        import Hoar
        Hoar.infinity(s)
    elif name=='Fossil':
        import Strands
        Strands.ammonite(s)
    else:raise ValueError(name)

