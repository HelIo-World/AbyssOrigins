"""Feather fern fans. The pinnae on both meshes share an actual, bent
rachis. Each fan remains an independent editable part of the Blender file."""
from Calyx import *

def pinna(s,org,dir,run,h,half,pairs,phase,sun):
    d=arm(dir);w=side(dir)
    pitch=sin(phase*2.726)
    yaw=.126*cos(phase*2.143)
    def axis(t):
        a=np.sin(pi*t)
        drift=run*(yaw*t*t+.081*np.sin(phase+t*5.1)*t)
        return org+point(0.,h*(t+.863*a-.173*t*t),0.)+d*(run*t)[...,None]+w*drift[...,None]
    # Use the same socket on each side at both levels of detail. End the shaft
    # inside the long, recurved point instead of leaving a clipped-off end.
    u=np.linspace(0.,1.,s.n(17,10))
    P=axis(u)
    width=.047*half*(1.44-u*1.27)
    low=hue('173e35','34533b',sun)
    bright=hue('68a15c','bdc65f',sun)
    if s.far:
        shape=P[:,None]+w*(width[:,None]*np.array([-1.,1.]))[...,None]
        s.mesh('Fine rib',shape,hue(low,bright,.18+.67*u[:,None]),LEAF)
    else:
        s.pipe('Satin rachis',np.column_stack((P,width)),low,LEAF,5,1,axis=w,
            paint=lambda p,t,a:hue(low,'d6c988',.063+.467*t+.174*np.cos(a)))
    blade=[];lengths=[];starts=[];across=[];up=[];tone=[];drop=[]
    for k in range(pairs+1):
        for sign in ((-1.,1.) if k<pairs else (0.,)):
            # Asymmetric rows, progressively closer and recurving downward.
            noise=phase+k*2.17+sign
            t=(k+1+.197*sign+.073*sin(noise))/(pairs+1)
            b=axis(np.asarray(t))
            fall=(.33-.461*t+.128*cos(noise)-.211*t*t)
            span=half*(.43+.691*sin(pi*t)**.731+.067*sin(noise*.679)) if sign else half*.841
            edge=norm(w*sign*(1.-.306*t)+d*(.281+.689*t)+UP*fall)
            cross=norm(np.cross(edge,UP))
            n=norm(np.cross(cross,edge)+w*(.117*pitch+.238*sign*t))
            off=norm(np.cross(edge,n))
            bend=.228+.113*sin(noise+.51)+.062*pitch
            warp=n*bend-d*(.156+.082*sin(noise*1.23))
            if not sign:warp*=.439
            starts.append(b);blade.append(edge*span)
            across.append(off*half*(.153+.076*sin(pi*t)+.019*sin(.776*noise)))
            up.append(n);lengths.append(span)
            drop.append(warp*span)
            tone.append(.03+.53*sun+.253*t+.093*cos(noise))
    if s.far:
        # Preserve both curved edges. Six points per lobe, no alpha cards.
        t=np.array([0,.31,.68,1.,.71,.297])[None,:,None]
        k=np.array([0,.961,.741,0,-.87,-.92])[None,:,None]
        tri=[(0,1,5),(1,4,5),(1,2,4),(2,3,4)]
    else:
        # Lobes carved out along two margins, with a gently raised central vein.
        stations=np.array([0.,.132,.268,.336,.463,.539,.658,.727,.841,1.])
        widths=np.array([0.,.718,.99,.716,1.,.639,.823,.486,.569,0.])
        left=np.stack((stations[1:-1],widths[1:-1]),axis=-1)
        right=np.stack((stations[1:-1]+.036,-widths[1:-1]),axis=-1)
        mid=np.stack(([0.,.197,.424,.638,.832,1.],np.zeros(6)),axis=-1)
        x=np.vstack([mid,left,right])
        t=x[None,:,0:1];k=x[None,:,1:]
        tri=[]
        for b in (6,14):
            strip=[(0,b,1),(1,b,b+1),(1,b+1,b+2),(1,b+2,2),(2,b+2,b+3),
                   (2,b+3,b+4),(2,b+4,3),(3,b+4,b+5),(3,b+5,b+6),(3,b+6,4),
                   (4,b+6,b+7),(4,b+7,5)]
            tri.extend(strip if b==6 else [(i,n,j) for i,j,n in strip])
    blade=np.array(blade)[:,None];across=np.array(across)[:,None]
    up=np.array(up)[:,None]
    outline=np.array(starts)[:,None]+t*blade+np.sin(pi*t)*np.array(drop)[:,None]
    tilt=k*.071*np.sin(7.87*t+phase)
    xyz=outline+across*k+up*magnitude(across)[...,None]*(.244*k*k+tilt)
    normals=norm(up+norm(blade)*(.621*t-.237)-norm(across)*(.429*k+.117*tilt))
    sunlit=np.array(tone)[:,None,None]
    wash=hue(low,bright,(.163+.183*sunlit+.578*t+.103*k)[...,0])
    wash=mix(wash,col('d4b770'),soft(.69,1.,sunlit)*soft(.71,.972,t)*.514)
    uv=curve_uv(np.broadcast_to(k[...,0],xyz.shape[:-1]),np.broadcast_to(t[...,0],xyz.shape[:-1]))
    tris=np.array(tri)[None,:,:]+np.arange(len(starts))[:,None,None]*xyz.shape[1]
    addmesh('Serrated leaflets',xyz,tris.reshape(-1,3),wash,LEAF,s.group,n=normals,st=uv,weight=.306)

def feather(s,large=False):
    s.group='72 Unfolded fronds' if large else '02 Feather fans'
    count=8 if large else 7
    for j in range(count):
        a=j*2.399+.147*sin(3.45*j)+(.48 if large else .0)
        seed=j*1.738+1.997*large
        reach=(1.113 if large else .675)*(1.+.284*sin(seed*2.116+.149))
        high=(.727 if large else .324)*(1.+.371*cos(3.713*seed+.871))
        w=(.279 if large else .156)*(1.+.18*sin(j*5.65))
        sun=.499+.352*cos(a*3.417-.76)
        org=arm(a)*(.059 if large else .044)-UP*(.091 if large else .043)
        pinna(s,org,a,reach,high,w,12 if large else 9,seed,sun)

def buds(s,pts,stem,thick,side0,seed,lush):
    # Small pale developing scales taper along the outer roll. Both rows
    # unfurl on the outside of the stem, away from the neighbouring turn.
    from Foliage import sprays
    spans=[]
    count=13 if lush else 10
    for j in range(count):
        if s.far and j%2:continue
        t=.018+.591*j/(count-1)
        u=stem+t*(len(pts)-1-stem)
        i=int(u)
        p=mix(pts[i],pts[i+1],u-i)
        axis=norm(pts[i+1]-pts[i-1])
        out=norm(np.cross(side0,axis))
        if np.dot(out,p-pts[-1])<0:out=-out
        sign=(-1 if j%2==1 else 1)
        span=thick[i]*(1.34+.36*sin(seed+j*2.39))
        base=p+(.716*out+.31*side0*sign)*thick[i]
        end=base+span*(.841*out+.34*side0*sign+.98*axis)
        source=hue('325137','77853d',.61*t+.21*sin(seed))
        colour=hue('8ba554','dcc582',.37+.23*sin(seed*3.1+j)+.461*t)
        spans.append((base,end,span*.358,side0,.224*span*out,source,colour))
    sprays(s,'Amber scales',spans,s.far,.101)
