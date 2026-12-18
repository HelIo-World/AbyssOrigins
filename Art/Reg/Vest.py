"""Collar, body and utility sash. The red straps pass underneath the collar."""
from Dimensions import *
body=spline([(315.,33.,-9.,35.,.98),(354.,44.,-8.,47.,.99),(391.,46.,-8.,47.,.99),
 (415.,45.,-8.,47.,.98),(432.,51.,-7.,52.,.942),(445.,73.,-6.,61.,.898),
 (457.,96.,-5.,68.,.883),(473.,112.,-4.,71.,.89),(492.,115.,-4.,73.,.838),
 (512.,107.,-3.,73.,.853),(536.,97.,-.5,72.,.921),(566.,92.,.7,73.,.945),
 (606.,88.3,.6,71.,.935),(646.,85.9,-1.,70.8,.967),(681.,87.7,-1.,73.8,.977),
 (712.,92.9,-1.,76.,.977),(755.,103.,-1.,79.,.96),(797.,111.,1.,85.,.938)],4)
def point(a,t,h=0.):
    w,z,d,e=interp(body,t)
    x=(w+h)*signed(np.sin(a),e)
    q=z+(d+h)*signed(np.cos(a),e)
    dimple=np.exp(-((x/5.85)**2+((t-682.)/7.3)**2))
    q-=2.21*dimple*soft(23.,58.,q)
    q+=1.85*soft(36.,68.,q)*np.exp(-(((abs(x)-30.)/36.)**2+((t-581.)/53.)**2))
    rib=(t-463.-6.4*np.cos(x/41.))
    span=soft(2.,19.,abs(x))*soft(71.,43.,abs(x))*soft(24.,48.,q)
    q+=(1.47*np.exp(-((rib/7.3)**2))-.776*np.exp(-((rib-8.7)/5.6)**2))*span
    return parallel(x,t,q)
def skin():
    a=np.linspace(-pi,pi,64,endpoint=False)[None,:]
    T=np.unique(np.r_[body[:,0],672.,677.,679.,681.,683.,685.,689.,693.])[:,None]
    p=point(a,T)
    X,T,Z=p.transpose((2,0,1))
    tint=1.-.045*soft(524.,426.,T)-.035*soft(610.,720.,T)
    c=color('d9bd92',tint)
    trunk(grid('Chest • thorax and throat',p,c,2,.80,BODY,True))
    # Two foreshortened, flat body markings on each side, pinned to the shell.
    n=mark()
    # A slight clavicular return is visible inside the wide gorget, especially
    # from above. Use the actual skin curve so the line follows the breath.
    A=np.linspace(.131,.525,12)
    y=473.36-4.73*(A-.131)/.394+.56*np.cos(A*13.)
    twig=point(A,y,.276)
    trunk(stroke('Throat • clavicle',np.c_[twig,.1+.737*np.sin(np.linspace(0,pi,len(A)))],
         'b08762',BODY,k=1,kind=3))
    for i,h in enumerate((553.,605.)):
        v,u=np.mgrid[:1:7j,:1:13j]
        a=.748+.593*u
        y=h+v*17.6-10.4*u-.7*np.sin(u*pi)
        paint=stops('a66055','995549',.393*v)
        p=point(a,y,.81)
        trunk(grid('Chest • mark '+str(i),p,paint,3,0.,BODY))
        arc=np.concatenate((p[0],p[1:,-1],p[-1,-2::-1],p[-2:0:-1,0]))
        trunk(stroke('Mark rim',arc,'74483f',BODY,.798,k=1,closed=True,kind=3))
    pair(n)
    p=point(np.array([-.045,-.025,.012,.042]),np.array([683.2,681.4,681.3,683.2]),.51)
    trunk(stroke('Umbilical arc',np.c_[p,[.24,.93,.838,.18]],'966943',BODY,k=3,kind=3))
    trunk(griddot('Umbilical crest',(0.,685.8,72.4),(2.6,.75,.77),'e7cc9f',BODY,kind=3))
def collar():
    n=mark()
    a=np.arange(120)[None,:]*pi/60.
    t=np.array([[-13.,-24.,.50],[-18.,-24.5,.61],[-20.,-22.4,.79],[-20.9,-20.,.97],
       [-21.18,-17.,1.13],[-21.21,-3.,1.02],[-20.7,.14,1.071],[-19.1,2.4,1.181],
       [-16.85,3.7,1.06],[-14.9,4.02,1.04],[10.7,4.25,1.013],[13.,3.8,1.032],
       [15.6,2.61,.943],[17.,.39,.841],[17.01,-17.8,.777],[16.5,-20.7,.64],
       [14.45,-23.48,.572],[11.6,-24.33,.46]])
    r=t[:,1:2]
    h=t[:,:1]
    x=(154.+r)*np.sin(a)
    z=(142.+r)*np.cos(a)-2.21
    y=429.2+h+.098*z-3.6*np.sin(a)
    nick=soft(-4.,-20.,h)*soft(62.,100.,z)*7.3*clamp(1.-abs(x+16.)/25.)**.74
    y+=nick
    c=color('303544',t[:,2:3]*(1.+.028*np.cos(a*5.)))
    grid('Gorget • rolled rim',parallel(x,y,z),c,34,.823,RING,True,True)
    # Narrow lower rebate flips the broad highlight as the camera passes.
    # The inner throat and the turned lip remain visible in a steep view.
    for name,row,dye in (
        ('Inner band',[(130.72,118.8,-12.3,.66),(129.01,117.31,-10.9,1.12),
                     (129.16,117.21,11.,.88),(130.4,118.66,13.3,.64)],'242938'),
        ('Blue return',[(157.96,146.0,7.84,.86),(158.39,146.56,8.34,.69),
                       (158.5,146.61,10.76,.61),(158.55,146.62,11.2,1.34),
                       (158.33,146.24,11.9,1.12),(157.2,145.14,12.46,.921)],'363e50')):
        dims=np.array(row)
        a0=np.arange(78)[None,:]*(2*pi/78)
        X=dims[:,:1]*np.sin(a0)
        Z=dims[:,1:2]*np.cos(a0)-2.21
        Y=429.2+dims[:,2:3]+.098*Z-3.6*np.sin(a0)
        grid('Gorget • '+name,parallel(X,Y,Z),color(dye,dims[:,3:4]+a0*.0),34,.086,RING,True,
             flip=name.startswith('Inner'))
    for u in (1.56,-1.56):
        z0=141*cos(u)-2.21
        ys=np.linspace(413,441,6)+.098*z0-3.6*sin(u)
        pts=np.c_[np.full_like(ys,158.1*sin(u)),ys,np.full_like(ys,z0)]
        stroke('Collar join',pts,'252634',RING,.528,1)
    # Frame is offset toward the viewer's right. The two long braids start
    # from the same station on both sides and are not tied to this buckle.
    seat=mark()
    corners=[(-19.,-25.,0.,6.,4.5),(-4.,-25.,0.,6.,4.5),(17.,-25.,0.,6.,4.5),
      (24.,-23.,0.,6.,4.5),(26.,-16.,0.,6.,4.5),(26.,-3.,0.,6.,4.5),
      (26.,15.,0.,6.,4.5),(24.,23.,0.,6.,4.5),(17.,25.,0.,6.,4.5),
      (-15.,25.,0.,6.,4.5),(-23.,23.,0.,6.,4.5),(-26.,16.,0.,6.,4.5),
      (-26.,0.,0.,6.,4.5),(-26.,-16.,0.,6.,4.5),(-24.,-23.,0.,6.,4.5)]
    seal('Keeper • plate buckle',corners,'444958',34,RING,.84)
    sweep('Keeper • horizontal bar',[(-30.,4.,-1.6,3.5,5.),(-26.,4.,-1.6,5.1,6.),(-16.,4.,-1.,4.52,4.6),
            (16.,4.,-1.,4.52,4.6),(26.,4.,-1.6,5.1,6.),(30.,4.,-1.6,3.5,5.)],
            '515761',34,.54,RING,seg=12,power=.44)
    # Narrow rolled border and the inner step of the buckle, hand-bent
    # around the crossbar. Nothing is tied to or threaded through the keeper.
    line=np.array(corners)
    line[:,:2]*=.857
    line[:,2]=3.81
    line[:,3:]=[.96,.863]
    sweep('Keeper • inner bevel',line,'242a3c',34,.214,RING,seg=7,k=2,closed=True)
    line[:,:2]*=1.295
    line[:,2]=4.19
    line[:,3:]=[.64,.54]
    sweep('Keeper • rim',line,'626874',34,.085,RING,seg=6,k=2,closed=True)
    for s in (-1.,1.):
        q=mark()
        radial('Keeper • ferrule',[(.06,1.21),(3.,1.21),(4.57,.96),(4.9,.26),
               (4.91,-2.),(3.9,-3.36)],'363b4a',34,.23,RING,seg=14)
        place(q,[s*31.5,4.,-1.23],rotY(s*pi*.5))
    for o in items(n):
        if o['kind']==34:o['uv'][:,1]-=4.
    place(seat,[85.3,446.1,130.8],rotY(.562)@rotZ(-.141)@rotX(.031))
    at(n,'Chest')
def sash():
    n=mark()
    a=np.arange(70)[None,:]*pi/35.
    # Swept ribbon with a raised outer fold and the leather fastening girdle.
    def band(name,color,rows,kind,ink=.68):
        p=spline(rows,2)
        y,w,d,g=[q[:,None] for q in p.T]
        x=w*np.sin(a);z=d*np.cos(a)
        h=y+16.3*np.cos(a)+10.8*np.maximum(0.,np.cos(a))**8.-2.1*np.sin(a)
        grid(name,parallel(x,h,z),col(color)*g[...,None]*(1.+0.*x[...,None]),kind,ink,BELT,True)
    band('Sash • lavender binding','a38aab',[(690.,88.,76.,.672),(685.,102.,84.,.81),
        (688.,112.,92.,1.056),(695.,117.,96.,.976),(713.,119.,96.,.923),
        (724.,114.,92.,.843),(733.,104.,83.,.58)],35)
    band('Sash • chestnut leather','6f4838',[(714.,109.,85.,.71),(712.,117.,96.,1.02),
        (713.35,121.,101.,1.11),(715.,123.,102.,1.03),(728.,126.,104.,1.),
        (733.,125.,103.,.936),(735.3,120.,92.,.763),(733.,111.,86.,.66)],37)
    for radius,h,d,colr,thick in ((124.1,717.66,102.92,'996146',.735),(125.8,731.,103.76,'513334',.925)):
        t=np.linspace(-pi,pi,68,endpoint=False)
        Y=h+16.3*np.cos(t)+10.8*np.maximum(0.,np.cos(t))**8.-2.1*np.sin(t)
        stroke('Sash • rolled edge',parallel(radius*np.sin(t),Y,d*np.cos(t)),colr,BELT,r=thick,k=1,closed=True,kind=37)
    # Cut and turn both ends of the lilac binding. Each leaf is wide at its
    # base, pressed inward at the seam, and folds back behind a rolled edge.
    t=np.linspace(0.,1.,16)[:,None]
    u=np.array([-1.,-.937,-.802,-.491,-.25,-.099,.041,.187,.454,.796,.95,1.])[None,:]
    for s in (-1.,1.):
        g=mark()
        b=1. if s>0 else .972
        x0=.92+45.5*t-2.34*np.sin(t*pi)
        y0=741.6-43.7*t*b-7.79*np.sin(t*pi)
        z0=101.1+5.36*np.sin(t*pi)-4.8*t*t
        w=(4.4*(1.-t)+11.1*np.sin(t*pi)**.767+.31*t)
        x=s*(x0+.711*w*u)
        y=y0+.732*w*u
        d=clamp(1.-u*u)**.44
        peak=2.96+4.17*np.sin(t*pi)**.88-2.6*t
        turn=np.sin(t*pi)*np.exp(-((u+.20*t-.18)/.198)**2)
        front=z0+d*peak-2.8*turn
        back=z0-d*peak
        p=parallel(x,y,front);q=parallel(x,y,back)
        g=1.+.067*np.sin(t*pi)-.038*u-.19*turn-.052*soft(.811,1.,abs(u))
        grid('Sash • silk fold',p,color('ab91b2',g),35,.327,BELT,flip=(s>0))
        grid('Sash • silk return',q,'896d91',35,.279,BELT,flip=(s<0))
        grid('Sash • silk tip',np.stack([p[-1],q[-1]]),'997e9e',35,.07,BELT,flip=(s<0))
        stroke('Sash • rolled accent',np.c_[p[2:-1,5],.15+.44*np.sin(pi*t[2:-1])],
               '725675',BELT,k=1,kind=35)
    # Lenticular clasp, thin waist slit and bevelled rim.
    g=mark()
    def lens(p,a,r):
        p[:,:,1]*=1.-.411*abs(np.sin(a))**1.53
        return p
    radial('Waist • eye buckle',[(22.1,.314,3.1),(24.5,6.7,3.75),(26.91,8.1,4.82),
        (29.,8.94,6.55),(34.,8.84,10.81),(39.,6.05,15.12),(40.81,4.96,16.63),
        (41.36,2.,16.83),(40.,-2.35,15.91),(34.61,-9.19,13.42)],
        '9b8e87',34,.671,BELT,seg=40,fn=lens)
    radial('Waist • eye slit',[(.1,3.84,.02),(19.,3.36,2.96),(27.,3.21,5.34)],
           '463236',37,.06,BELT,seg=30,fn=lens)
    radial('Waist • bezel',[(30.,8.91,7.3),(31.29,9.431,8.3),(32.13,9.64,9.18),(33.84,8.26,10.57)],
           'baa899',34,.011,BELT,seg=34,fn=lens)
    place(g,[.8,748.57,104.9],rotZ(-.026))
    at(n,'Basin')
def make():
    skin();collar();sash()
