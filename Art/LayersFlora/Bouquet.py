"""Cups and spirals in metres. The petal roots, seed pods and stem junctions
share their anchors at all drawing distances. Each layer is actual geometry."""
from Geo import *
from Calyx import arm,side,rot_y,rot_x,rot_z,space,hue,UP,TAU

PETAL=130
STIGMA=131
RIND=132
LAMINA=133
REED=134
CALYX=135
CURL=136

def colors(c,n=1):
    return color(c,n)
def curves_uv(x,y):
    return np.stack(np.broadcast_arrays(x,y),-1)
def rod(name,points,width,swatch,kind,segs,group,guide=(.554,0,-.785)):
    # Open-ended where stem sections join the branch or calyx.
    pts=np.asarray(points)
    d=norm(np.gradient(pts,axis=0))
    u=norm(np.cross(d,guide))
    w=norm(np.cross(d,u))
    r=np.broadcast_to(width,(len(pts),))[:,None,None]
    if segs==2:
        p=pts[:,None,:]+r*u[:,None,:]*np.array([-1,1])[None,:,None]
        n=np.broadcast_to(UP,p.shape)
    else:
        a=np.arange(segs)*TAU/segs
        tangent=u[:,None,:]*np.cos(a)[None,:,None]+w[:,None,:]*np.sin(a)[None,:,None]
        p=pts[:,None,:]+r*tangent
        n=norm(.71*tangent+.29*UP)
    tint=col(swatch) if type(swatch)==str else np.asarray(swatch).reshape(len(pts),1,3)
    return sheet(name,p,np.broadcast_to(tint,p.shape),kind,group,wrap=segs>2,n=n,weight=1)
def tip(name,o,b,c,swatch,kind,group,k=False):
    p=np.array([o,b,c])
    uv=[(0,0),(-1,1),(1,1)] if k else [(-1,0),(1,0),(0,1)]
    return addmesh(name,p,[(2,1,0)],swatch,kind,group,st=uv,n=np.tile(UP,(3,1)),weight=1.)
def blade(name,o,a,rise,span,width,lod,group,shade='2f7540',sun='8abf4c',
          pitch=.18,tilt=.011,kind=LAMINA,curve=.54):
    t=arm(a);s=side(a)
    end=o+span*t+rise*UP+tilt*s
    if lod==2:
        off=width*(s+pitch*UP)
        tip(name,o-off,o+off,end,[col(shade),col(shade),col(sun)],kind,group)
        return
    h,w=((6,3) if lod==0 else (3,2))
    u=np.linspace(0,1,h)[:,None]
    k=np.linspace(-1,1,w)[None,:]
    m=np.maximum(np.sin((.053+.945*u)*pi),.001)
    across=width*(.024+m**.834)
    if lod==1:across[0]=.337*width
    q=np.sin(pi*u)
    path=mix(o,end,u[...,None])+(q*abs(rise)*curve)[...,None]*UP
    path+=q[...,None]*(tilt*.17*s-.17*span*t)
    p=path+(k*across)[...,None]*(s+(pitch-.152*u[...,None])*UP)
    p+=(np.abs(k)*across*(.35+.12*np.cos(u*8+a)))[...,None]*UP
    p-=(np.abs(k)*across*.267)[...,None]*t
    n=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    n=np.where(n[...,1:2]<0,-n,n)
    n=norm(n*.5+.46*UP+t*.105)
    c=hue(shade,sun,.154+.781*u+.07*k+.055*np.sin(11*u+a))
    sheet(name,p,c,kind,group,n=n,st=curves_uv(k,u),reverse=True,weight=1.)
def basal(lod,g):
    # The eye reads rounded overlapping lozenges under the star flowers.
    for j in range((8,7,5)[lod]):
        a=j*2.401+.134*sin(5.98*j)+.142
        h=.114+.066*cos(j*4.416+.883)
        d=.078+.042*sin(j*.53+.261)**2
        base=arm(a)*.021-UP*.016
        blade('Shield leaf',base,a,h,d,.03+.012*cos(11.1*j),lod,g,
              '285e3d','88c355',.377*sin(a*j+.5),.019*cos(j*.45),curve=.492)
def pod(lod,g):
    center=v(-.015,.246,.007)
    cap=rot_z(.235)@rot_x(.194)
    rod("Pod stem",[v(0,-.018,0),.43*center+.012*arm(.381),center],
        [.0036,.0029,.0026],'548338',LAMINA,5 if lod==0 else 2,g)
    r=(1 if lod==0 else .84)
    segments=(11,6,4)[lod]
    a=np.arange(segments)[None,:]/segments*TAU
    profile=(np.array([.0,.063,.23,.416,.68,.893,1.]) if lod==0 else np.array([.0,.232,.603,1.]))[:,None]
    w=(.019*np.maximum(np.sin(pi*(.11+.889*profile)),0.)**.78*(1.24-.677*profile))*(1.+.112*np.cos(a*3+.923))
    p=point(np.sin(a)*w,.074*profile,np.cos(a)*w)
    c=hue('9d6f38','f6dd8e',.3+profile*.7+.143*np.sin(a*3))
    sheet('Fluted seed vessel',center+p@cap.T,c,RIND,g,wrap=True,weight=1)
    for i in range(4):
        a=i*1.571
        blade('Root of crown',center-.006*UP,a,.025,.023,.013,min(lod+1,2),g,'386935','96ba57',pitch=.024,tilt=0,curve=.18)
    for j in range(4):
        a=j*2.366+1.01
        blade('Seed guard',mix(v(0,0,0),center,.094+j*.161),a,.062,.083,.018,
              lod,g,'325b34','93ac4b',curve=.553)
def star(lod,g):
    origin=v(0,-.014,0)
    stalk=v(.011,.126,.009)
    crown=v(.003,.268,-.012)
    axis=rot_z(-.143)@rot_x(-.262)@rot_y(.662)
    R=.0676
    if lod<2:
        rod('Curved scape',[origin,stalk,crown],[.0029,.00246,.0022],
            [col('327145'),col('4a973e'),col('79ac51')],LAMINA,5 if not lod else 2,g)
        for j in range(4 if not lod else 3):
            a=j*2.47+.407
            base=mix(origin,stalk,.38+j*.249) if j<3 else mix(stalk,crown,.174)
            blade('Leaf pair',base,a,.074-j*.005,.072-.004*j,.0229,lod,g,
                  '246538','7ac244',pitch=.27*cos(j+.487),tilt=.014*cos(a))
    for i in range(5):
        angle=i*(TAU/5)+.031*sin(i*7.421)
        out=arm(angle);across=side(angle)
        length=1.+.049*sin(4.17*i+.319)
        def warp(u,k):
            q=np.maximum(.0001,np.sin(pi*u))
            # Broad pearly shoulder, rolled edge and a shallow trough down
            # the midrib. Sample exactly the same surface at every distance.
            width=(.012+.343*q**.729*(.847+.353*u))*(1.-.372*soft(.691,.967,u))
            y=.036+.104*u+.113*q+.166*k*k*q-.056*k*q
            y+=u*u*(.103*sin(6.884*i)-.074)+.065*np.sin(7.9*u+1.724*i)*u
            y-=.034*q*np.exp(-k*k*19.)
            x=k*width+.079*u*u*sin(4.71*i)-.021*q
            z=u*length+.021*width*k*k
            return crown+R*((x[...,None]*across+y[...,None]*UP+z[...,None]*out)@axis.T)
        if lod==0:
            u=np.array([.022,.142,.273,.432,.558,.689,.773,.863,.943,1])[:,None]
            k=np.array([-1,-.52,0,.54,1.])[None,:]
            p=warp(u,k)
            n=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
            n=norm(n*.769+.231*(axis@UP))
            c=hue('fffcff','e2ddea',soft(.558,.105,u+.233*k*k))
            c+=((.712-u)*k*4.83-3.42*soft(.182,.0,np.abs(k)))[...,None]
            sheet('Ivory • blade %d'%(i+1),p,c,PETAL,g,n=n,st=curves_uv(k,u),reverse=True,weight=1.)
        elif lod==1:
            uv=np.array([[0,0],[-1,.295],[-1,.525],[-1,.727],[0,1],[1,.727],[1,.525],[1,.295],[0,.49]])
            stop=uv[:,1];edge=uv[:,0]
            p=warp(stop,edge)
            c=hue('fffcff','e1dceb',soft(.552,.094,stop+.178*edge*edge))
            n=norm(np.cross(warp(stop+.023,edge)-warp(stop-.023,edge),
                            warp(stop,edge+.155)-warp(stop,edge-.155)))
            n=norm(n*.64+.36*(axis@UP))
            fan=[(8,(j+1)%8,j) for j in range(8)]
            addmesh('Ivory • cupped shoulder',p,fan,c,PETAL,g,st=uv,n=n,weight=1.)
        else:
            mid=warp(np.array([.545]),np.array([0]))[0]
            end=warp(np.array([1.]),np.array([0]))[0]
            b=(axis@across)*R*.471
            p=np.array([crown,mid-b+.039*R*(axis@UP),mid+b+.045*R*(axis@UP),end])
            n=norm((axis@UP)+np.array([-.13*(axis@out),.18*(axis@across),-.16*(axis@across),.18*(axis@out)]))
            addmesh('Ivory • distant lance',p,[(0,1,2),(2,1,3)],
                    [col('dcd5e5'),col('fffaff'),col('fbf5fe'),col('fffaff')],PETAL,g,
                    st=[(0,0),(-1,.545),(1,.545),(0,1)],n=n,weight=1.)
        if lod==0:
            blade('Sepal',crown-.016*UP,angle,.001,.028,.009,1,g,
                  '407f38','97ba53',pitch=.15,tilt=.006,curve=.151)
    if lod<2:
        # Two tiny contiguous turns form the white centre in the reference.
        n=10 if lod==0 else 7
        p=np.arange(n)/n*TAU
        ridge=point(np.sin(p),np.zeros_like(p),np.cos(p))
        hi=.0101*UP+.0005*UP*np.cos(2*p)[:,None]
        if lod==0:
            bands=np.array([.003,.0105,.0116,.0103,.0087,.0031])[:,None,None]
            lift=np.array([.0001,.0046,.0101,.0118,.0108,.0053])[:,None,None]
            points=crown+(bands*ridge[None,:,:]+lift*UP)@axis.T
            c=hue('a79fb2','fffaff',np.array([.13,.24,.62,.97,.59,.323])[:,None]+.024*np.cos(p))
            sheet('Ivory • outer cup',points,c,STIGMA,g,wrap=True,weight=1)
            fill=crown+(.0161*ridge+.0048*UP)@axis.T
            addmesh('Ivory • cup floor',fill,[(0,j,j+1) for j in range(1,n-1)],'d8cedd',STIGMA,g,
                    n=np.tile(axis@UP,(n,1)),weight=1)
            v0=np.linspace(0,TAU*1.35,19)
            turns=point(np.sin(v0),0,np.cos(v0))
            pts=(.00739-.000641*v0)[:,None]*turns+(.0091+.00034*v0)[:,None]*UP
            rod('Ivory • white spiral',crown+pts@axis.T,.00189,'fffafd',STIGMA,4,g)
        else:
            # The shallow rose has a dark central well and a rolled rim, even
            # on the second mesh where the whole flower is a few pixels wide.
            p=crown+np.vstack((.006*UP,.0116*ridge+hi))@axis.T
            q=crown+np.vstack((.001*UP,.0116*ridge+hi))@axis.T
            addmesh('Ivory • throat',q,[(0,1+j,1+(j+1)%n) for j in range(n)],
                    np.vstack((col('a294af'),hue('c3b7ce','efe7f3',.7+.24*np.sin(q[1:,0]*231.)))),
                    STIGMA,g,n=norm(np.vstack((-UP,-UP+.73*ridge))@axis.T),weight=1)
            c=np.vstack((col('b9adc6'),hue('e4ddec','fffaff',.71+.29*np.sin(p[1:,0]*231.))))
            addmesh('Ivory • shallow well',p,[(0,1+j,1+(j+1)%n) for j in range(n)],c,STIGMA,g,
                    n=norm(np.vstack((UP,UP-.21*ridge))@axis.T),weight=1)
    else:
        tip('Distant stem',crown,origin-v(.007,0,0),origin+v(.007,0,0),'337844',LAMINA,g,k=True)
        for j in (0,1):
            a=j*2.4+.37
            blade('Crown leaves',.1*UP,a,.088,.081,.031,2,g,'286c43','65a846')
def otter(lod,g):
    # Paired leaves terminate in gently rolled points.
    for i in range((3,3,2)[lod]):
        a=i*TAU/3+.284
        u=np.linspace(0,1,[9,7,5][lod])
        t=arm(a);s=side(a)
        h=.367-i*.054
        p=.019*t+(.221*u*u)[:,None]*t+(u*h-.022+.057*np.sin(u*pi))[:,None]*UP
        rod('Bent rachis',p,.0041-.0018*u,'54833d',LAMINA,(4,2,2)[lod],g)
        for j in range(1,len(p)-1):
            for sign in (-1,+1):
                b=a+1.15*sign
                blade('Ouba • curled tip',p[j],b,.035,.092-.049*u[j],.019-.006*u[j],
                      lod,g,'315c3f','9bbc59',pitch=.42*sign,tilt=.008*sign,curve=.584)
def plume(lod,g):
    for i in range(3 if lod<2 else 2):
        a=i*2.24+.37
        h=.372-.069*i
        v0=arm(a)
        neck=h*UP+v0*.103
        base=v0*.035-UP*.021
        root=mix(base,neck,.72)
        rod('Violet stem',[base,root,neck],.004,'3b793f',REED,4 if lod==0 else 2,g)
        for j in range((6,4,3)[lod]):
            blade('Violet leaf',base,j*2.399+a,h*.537,.079+.039*sin(.79*j),.014,lod,
                  g,'15543d','75b548',tilt=.011,curve=.044)
        for j in range([9,5,3][lod]):
            b=j*2.399
            u=j/[8,4,2][lod]
            start=mix(root,neck,u)
            blade('Violet • bud',start,b,.027-u*.008,.017-.009*u,.011,
                   min(lod+1,2),g,'523777','a28acc',kind=CALYX,pitch=.2,curve=.102,tilt=0.)
def gleam(lod,g):
    # A hanging bank of minute curling blades. Negative Y is intentional.
    for i in range((9,7,5)[lod]):
        a=i*2.399+.291
        h=.113+.036*sin(8.51*i)
        t=arm(a);r=side(a)
        v0=t*(.123*sqrt(i))+.037*UP
        u=np.linspace(0,1,(25,14,8)[lod])
        phase=(1.51+.17*sin(3.71*i))*u*TAU
        span=h*.421*(1.-.887*u)
        c=v0+(h*.407-span*np.cos(phase))[:,None]*t
        c-= (h+span*np.sin(phase))[:,None]*UP
        c+=(.007*np.sin(2.167*phase))[:,None]*r
        p=np.vstack((v0,c))
        rod('Gold thread',p,np.r_[.008,.0063-.0027*u],
            hue('716c28','f8e987',np.r_[.13,.611+.389*u]),CURL,4 if lod==0 else 2,g,guide=r)
species=[('Ivory',star),('Shield',basal),('Husk',pod),('Plume',plume),('Ouba',otter),('Glowcurl',gleam)]
