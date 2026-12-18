"""Violet water fungus. Body plan: five lobes and a dark keyhole-shaped
under-layer with an almond highlight at the apex (Flora 036, 038)."""
from Calyx import *

def crown(a,u,seed):
    al=periodic(a-pi+.071*sin(seed))
    size=.766+.073*np.cos(seed*2.477)
    # Read as an oculus above three smaller hollows in the open lobes.
    eye=np.exp(-((al/size)**2+((u-.564)/.266)**2))
    spot=.5+.5*np.cos(5.*al-.143*np.sin(seed*.44)+.287*u)
    dimples=spot**1.435*np.exp(-((u-.182)/.184)**2)
    stain=np.maximum(eye,.719*dimples)
    dark=soft(.112,.381,stain)
    violet=.317+.133*np.sin(a*3.+seed)+.07*np.cos(a*8.+.321*seed)+.338*u
    base=hue('4c245e','9256a8',violet)
    base=hue(base,'452148',dark)
    base=hue(base,'351633',soft(.371,.93,eye)*.629)
    edge=.374*soft(.0,.143,.143-abs(stain-.137))
    base=hue(base,'b769c2',edge*(.54+.45*np.cos(a*2.721)))
    base=hue(base,'bc89c5',.358*soft(.681,1.,u)+.167*soft(.117,.0,u))
    return base

def throat(s,foot,shell,r,h,seed,large):
    # Fawn ridges at the bottom turn upward and support the pointed lobes.
    # The dark seam joins both shells so that it can be viewed from below.
    rim=shell[0]
    A=np.arange(len(foot))[None]*TAU/len(foot)
    t=np.array([0.,.304,.652,.914,1.])[:,None]
    if s.far:t=t[[0,-1]]
    curve=(.914+.086*t)*t
    position=mix(foot[None],rim[None],curve[...,None])
    hue1=.44+.237*np.sin(18.*A+.267*seed)+.144*np.cos(A*9.)
    C=hue('5b3932','a17353',hue1)
    C=hue(C,'4f213d',.798*soft(.251,1.,t))
    s.mesh('Fawn band',position,C,ENAMEL,loop=True,st=curve_uv(A/TAU,t),weight=-6.)
    if s.far:return
    for j in range(0,len(foot),2 if large else 4):
        edge=position[:,j]
        line=mix(edge,position[:,(j+1)%len(foot)],.187)
        path=line+np.sin(pi*t)*UP*(-.017*r)
        s.stroke('Sienna pleat',path,r*np.array([.006,.026,.022,.015,.004]),
           '9d6f54' if j%3==0 else '735033',BARK,4,1)
    if not large:return
    # Two satellites either side of a single large dew bead, set into the
    # exact surface. Most of their brightness comes from the URP rim term.
    from Swale import at
    a=.406+.057*sin(seed*1.123)
    for k,(size,up,side) in enumerate([(.055,.805,0.),(.026,.843,-.033),(.017,.771,.025)]):
        y=up+.026*cos(seed)
        q=at(shell,y+.046*sin(TAU*y),a+side)
        s.orb('Cold dew',q,v(1.,.896,.971)*r*size,'cbb0df',GLASS,8,5,weight=-6.)
