"""Four understorey species. Dimensions in metres. Each scape, corolla,
pod and blade is independently editable in its Blender master."""
from Calyx import *

def fan(s,p,number,rise,reach,width,pair,stiff=False):
    for j in range(number):
        a=2.39996*j+.248*sin(j*1.23)
        h=(.64+.36*cos(j*2.19))*(1.-.3*j/number)
        d=arm(a)
        q=p+d*reach*(1-.49*h)+UP*rise*h
        w=width*(.82+.2*cos(a*1.6))
        color=pair[1] if j%3 else pair[2]
        bend=UP*rise*(.09 if stiff else .32)-d*reach*.118
        s.blade('Cupped lamina',p,q,w,side(a),pair[0],color,
                bend=bend,roll=.579 if stiff else .32,reach=.61 if stiff else .92,
                steps=s.n(12,6),cols=s.n(7,3),phase=a,weight=.21 if stiff else .54)
        if s.far or j%2:continue
        t=np.linspace(.15,.92,8)
        spine=mix(p,q,t[:,None])+np.sin(t*pi)[:,None]*bend
        s.stroke('Pale midrib',spine+UP*.001,.0031*(1.-.78*t),pair[2],LEAF,4,1)

def bell(s,p,d,a,depth,r,palette,flutes):
    # Rolled, scalloped lip and a return surface on the inside of the bell.
    g=norm(d)
    i=norm(np.cross(g,side(a)))
    j=norm(np.cross(g,i))
    profiles=[(0,.12),(.12,.46),(.31,.76),(.61,.78),(.83,.92),(.94,1.07),(1,1.02),(.925,.89),(.61,.61),(.27,.34)]
    if s.far:profiles=[(0,.13),(.3,.74),(.72,.83),(1,1.03),(.58,.59)]
    t,w=np.asarray(profiles).T
    t=t[:,None];w=w[:,None]
    u=np.arange(flutes*s.n(5,2))[None,:]*TAU/(flutes*s.n(5,2))
    fold=np.cos(flutes*u+.61*t)
    rim=soft(.71,1.,t)
    lat=r*w*(1.+.088*fold)
    axis=depth*(t+.075*rim*fold)
    body=p+axis[...,None]*g+lat[...,None]*(np.cos(u)[...,None]*i+np.sin(u)[...,None]*j)
    c=hue(palette[0],palette[1],.96*t+.14*fold)
    c=hue(c,palette[2],rim*(.756+.244*fold))
    s.mesh('Fluted corolla',body,c,FLOWER,loop=True)
    for k in range(s.n(3,1)):
        head=p+g*depth*(1.09+.09*cos(k*2.17))+r*.249*(i*cos(k*2.09)+j*sin(k*2.09))
        if not s.far:s.stroke('Filament',[p+g*.53*depth,head],.0036,'ffd790',FLOWER,5,1)
        s.orb('Anther',head,[.191*r,.271*r,.191*r],'ffd571',FLOWER,s.n(7,5),s.n(4,3))

def dew(s,p):
    s.group='01 Reed nest'
    fan(s,p,11,.446,.371,.065,('154441','71b998','c2d989'))
    for j in range(3):
        s.group='02 Drooping water lily'
        a=2.4*j+.16
        h=(.84,.62,.48)[j];d=arm(a)
        t=np.linspace(0.,1.,s.n(13,7))[:,None]
        spine=p+UP*h*(t+.24*np.sin(pi*t)-.115*t**6)+d*(.237*t*t+.021*np.sin(9*t))
        s.stroke('Hooked stem',spine,.014-.006*t[:,0],'78a551',LEAF,s.n(8,5),1)
        bell(s,spine[-1],-UP+d*.44,a,.17-j*.014,.094-j*.009,('31978e','b9f4dc','fff6bc'),6)
        q=spine[-3]
        s.blade('Spathe',q,spine[-1]+.086*d,.037,side(a),'468351','bfdf82',bend=UP*.033,steps=s.n(7,4),cols=3)
        if not s.far:s.orb('Dew pendant',spine[-1]+(-UP+d*.44)*(.221-j*.016),[.012,.021,.012],'aff9f7',GLASS,8,5)

def pod(s,p):
    s.group='01 Ribbon grass'
    fan(s,p,9,.54,.379,.037,('3b4a2d','c79c42','bcd170'))
    for j in range(3):
        s.group='02 Wind-seeded paper lantern'
        a=j*2.4+1.14;d=arm(a)
        h=(.84,.537,.358)[j]
        stalk=np.array([p,p+UP*h*.35+d*.056,p+UP*h*.76+d*.118,p+UP*h+d*.19])
        s.stroke('Branched scape',stalk,[.017,.014,.011,.008],'96613b',BARK,s.n(7,4),s.n(3,1))
        q=stalk[-1]
        k=1.-j*.157;v0=(UP*.332+d*.091)*k
        s.orb('Seed heart',q+v0*.41,[.08*k,.122*k,.08*k],'f98b41',FLOWER,s.n(13,7),s.n(7,4))
        for i in range(5):
            u=i*TAU/5+a
            tip=q+v0*(1.+.12*cos(u*3.31))+arm(u)*k*.064
            bow=arm(u)*.103*k
            s.blade('Vermilion scale',q,tip,.081*k,side(u),'ac3432','ffd66a' if i%2 else 'ff9251',FLOWER,
                    bend=bow,roll=-.33,steps=s.n(12,6),cols=s.n(7,3),weight=.47)
            if not s.far:
                t=np.linspace(0.,1.,11)
                s.stroke('Gold keel',mix(q,tip,t[:,None])+np.sin(t*pi)[:,None]*bow*1.025,.0031,'ffbe53',FLOWER,4,1)
        q=stalk[1]
        s.blade('Sail leaf',q,q+d*.23+UP*.29,.061,side(a),'8b4328','de9d4a',bend=UP*.081,steps=s.n(7,4),cols=3,weight=.56)

def stars(s,p):
    for j in range(3):
        s.group='01 Shale rosette'
        f=1.-j*.26
        q=p+(arm(j*2.37)*.31 if j else UP*.0)
        for k in range(2):
            fan(s,q+UP*(.027*k),8-k,.244*f*(1+.24*k),.429*f*(1-.36*k),.105*f,
                ('1d4851','72b8ae','b5d2b4') if not k else ('246a69','a0d2ae','f2d78f'),True)
        s.group='02 Ochre reef'
        for i in range(3):
            d=arm(i*2.16+j);height=f*(.45-.064*i)
            q1=q+d*.113*f+UP*height
            s.stroke('Raceme',[q,q+UP*.191*f+d*.028,q1],.013*f,'b26945',BARK,s.n(6,4),s.n(3,1))
            for h in range(s.n(5,2)):
                d=arm(2.4*h)
                qp=q1+(-h*UP*.029+.037*d)*f
                s.orb('Coral aril',qp,[.035*f,.047*f,.035*f],'ffb050' if h<2 else 'da663b',FLOWER,s.n(10,5),s.n(6,3))
            if not s.far:
                for k in range(5):
                    a=k*TAU/5
                    s.blade('Salt ray',q1,q1+(.081*arm(a)+.058*UP)*f,.02*f,side(a),'ff994f','fff4ae',FLOWER,steps=5,cols=3)

def night(s,p):
    s.group='01 Velvet shield'
    fan(s,p,8,.371,.437,.111,('232c49','51888e','73b3a0'))
    for j in range(2):
        s.group='02 Shadow raceme'
        a=.62+2.62*j;d=arm(a);f=1-.27*j
        t=np.linspace(0,1,13)[:,None]
        P=p+UP*(1.28*t-.463*t**4)*f+d*(.056*t+.373*t**2)*f
        s.stroke('Arch',P,.016-.011*t[:,0],'606283',BARK,s.n(7,4),1)
        for k in range(6):
            u=a+1.32*(-1 if k%2 else 1)
            r=P[7+k];q=r+arm(u)*.076*f
            s.stroke('Pedicel',[r,q],.007*f,'9784ad',BARK,4,1)
            bell(s,q,-UP+.59*arm(u),u,(.157-.009*k)*f,(.072-.005*k)*f,('4d3b90','9684e1','d5eafa'),5)
            if not s.far:s.blade('Bract',r,q+UP*.094*f,.021*f,side(u),'695b94','a3c6ee',FLOWER,steps=6,cols=3)

def make(name,low):
    s=Sketch(low,133)
    {'Dewbell':dew,'Emberpod':pod,'Saltstar':stars,'Nightspray':night}[name](s,v(0,-.015,0))
