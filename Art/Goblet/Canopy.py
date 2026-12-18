"""The hideout, exterior studies 03 / 19 / 21. The pale membrane is
suspended from the right balcony with forked spars and knotted cords."""
from Nest import *

def rim(s):
    s.group='05 Threshold'
    for key,theta in [('entry',0.),('wing',SIDE),('rear',REAR)]:
        d=vec(theta)
        a=lat(theta)
        base=C-UP*C[1]+4.04*d
        p=s.edges[key,False]
        m=s.edges[key,True]
        axis=norm(p-base-d*((p-base)@d)[:,None]-UP*1.061)
        wood='595139' if key=='entry' else '49422d'
        path=p+.084*d
        if key=='entry':
            # Inner arch and the chipped dark notched band outside the curtain.
            edge=np.array([(-.028,-.024),(.006,.065),(.032,.077),(.046,.076),(.074,.033),(.144,.027),(.192,-.022)])
            if s.far:edge=edge[[0,3,5,6]]
            xyz=path[None,:]+edge[:,0,None,None]*axis[None,:]+edge[:,1,None,None]*d
            tint=hue('43382b','89704e',np.array([.11,.285,.44,.57,.36,.49,.237] if not s.far else [.11,.57,.49,.237]))[:,None,:]
            s.mesh('Deep weather collar',xyz,tint,WOOD,loop=True)
            for k in (1,-1):
                for i,(h,x) in enumerate([(0.264,.921),(.98,.944),(1.72,.922),(2.278,.688)]):
                    rot=rot_z(-.81*k if i==3 else .044*cos(k*1.7+5*i))
                    y=h
                    b=asin(x*k/sqrt(R*R-(h-C[1])**2))
                    q,normal,_=skin(y,b,offset=.083)
                    # Local tangent to the curved wall.
                    upright=norm(np.cross(RIGHT,normal))
                    frame=np.column_stack((norm(np.cross(normal,upright)),upright,-normal))
                    from Moor import lug
                    lug(s,q+.011*normal,frame@rot,i,k)
            q,normal,_=skin(2.603,0.,offset=.087)
            s.pipe('Head stone',[(x,2.688-.492*x*x,q[2]+.016*x**2,.156,.081) for x in np.linspace(-.338,.338,s.n(9,5))],
                   '5d5139',WOOD,s.n(9,6),1,axis=UP,rough=.064,power=.49)
        else:
            s.stroke('Live edge',path+.024*axis,.071,wood,BARK,s.n(9,5),1,True,d)
        n=(m[None,:]+UP*.071+axis*.03)
        n[...,1]-=.135*soft(.185,-.01,m[...,1])
        s.stroke('Inner wicker stem',n[0]-d*.019,.066,'684934',WOOD,s.n(11,6),1,True,d)
        if key!='entry':continue
        # The narrow slit of the drawing opens at head height just enough to
        # admit the whole player. Both curtain panels are separate sheets.
        for sign in (-1.,1.):
            u=np.linspace(.0,1.,s.n(16,9))[None,:]
            t=np.linspace(.0,1.,s.n(23,11))[:,None]
            y=.012+2.33*t
            peak=np.sqrt(1.-soft(1.59,2.50,y)**2)
            x0=(.733+.018*np.sin(8*t)-.013*t)*(1.-.77*soft(1.86,2.39,y))
            x1=(.943+.021*np.cos(8*t)-.112*np.exp(-((t-.35)/.126)**2))*np.maximum(.46,peak)
            x=mix(x0,x1,u)*sign
            y=y-.092*u*u*soft(.75,1.,t)+.009*np.cos(u*TAU*3)*soft(.287,0.,t)
            depth=C[2]-np.sqrt(IN*IN-(y-C[1])**2-x*x)+.087
            pleat=.037*np.cos(23*u-.49*np.sin(6*t))+.024*np.sin(19*u+.33)
            shade=.57+.21*np.cos(22*u)+.23*np.sin(17*u+7.*t)-.19*t
            xyz=point(x,y,depth+pleat)
            fall=.414-.449*soft(.052,1.819,y)
            shift=sign*(fall-x0)*(1.-u)
            s.mesh('Split blue linen',xyz,hue('192628','37433a',shade),FABRIC,
                    weight=-3.,st=curve_uv(shift,t))
            if not s.far:
                hem=s.stroke('Folded hem',xyz[:,0],.009,'384438',FABRIC,5,1)
                hem['ink']=-3.;hem['uv'][:,0]=np.repeat(shift[:,0],5)
                tie=s.stroke('Sash',xyz[8,10:]+FRONT*.017,.017,'70523d',FABRIC,7,1)
                tie['ink']=-3.;tie['uv'][:,0]=np.repeat(shift[8,10:],7)
            s.stroke('Firm sill',[[sign*.807,-.016,-.1],[sign*.805,.021,.225]],.05,'66432c',WOOD,6,1)
    s.group='06 Dark apertures'
    for name,theta,y,r in [('large',-.412,4.15,.67),('top',.432,4.8,.36),('visor',.897,3.626,.569)]:
        p=s.edges[name,False]
        d=vec(theta);a=lat(theta)
        n=norm(p-C)
        for i in range(s.n(3,1)):
            path=p+n*(.018+.038*i)+norm(p-p.mean(0))*(.04+.038*i)
            s.stroke('Overgrown edge',path,.081-i*.021,('28412e','496633','5d7e42')[i],BARK,s.n(7,5),1,True,d)
        # Deep eaves hide the pale upper side of the bedroom ceiling without
        # closing the windows. The opening itself remains clear.
        inner=s.edges[name,True]
        m=inner.mean(0)
        t=np.array([.0,.22,.76,1.])[:,None,None]
        shape=(inner-m)[None,:]*(1.+.131*t-.047*np.sin(pi*t))
        eave=m+shape-t*.419*d-.046*t*UP
        c=hue('1e2f24','112120',t[...,0])
        s.mesh('Unglazed aperture',eave,c,MOSS,loop=True)
        if not s.far:
            for i in range(0,len(p),4):
                if p[i,1]-y<-r*.12:continue
                u=norm(p[i]-p.mean(0))
                o=p[i]+u*.129+n[i]*.061
                q=p[i]+n[i]*.148-.064*u-.092*UP
                s.blade('Fuzzy knuckle',o,q,.057,norm(np.cross(n[i],u)),
                       '295338','54783b',LEAF,bend=n[i]*.057,roll=.362,steps=4,cols=3)
        from Moor import fringe
        fringe(s,p,n,d,name)
        if name=='large':
            lo=p[p[:,1].argmin()];hi=p[p[:,1].argmax()]
            path=[lo-.143*d-UP*.081,mix(lo,hi,.43)-d*.157-a*.026,hi-d*.041+UP*.116]
            s.stroke('Window post',path,[.043,.035,.055],'55543a',BARK,6,2)
        if name=='visor':
            base=p.mean(0)
            s.stroke('Brace',[base-.456*a-UP*.376,base+UP*.014,base+.499*a+.391*UP],
                         .057,'4a5734',BARK,7,1)
            u=np.linspace(-1.,1.,s.n(21,10))[None,:];t=np.linspace(0.,1.,s.n(8,5))[:,None]
            x=.78*u
            b=.87+np.arcsin(x/4.73)
            height=4.105+.089*np.cos(pi*u*.5)-.21*u-.064*np.sin(u*4)
            q,n,_=skin(height,b)
            xyz=q+(t*.614-.095)[...,None]*n+UP*(.073*np.sin(t*pi)-.162*t)[...,None]
            xyz+=.032*np.sin(4*u+2*t)[...,None]*n
            s.mesh('Rainvisor',xyz,hue('3b512b','648d41',t+.19*u),MOSS)
            s.stroke('Rain lip',xyz[-1],.065,'456f38',BARK,s.n(9,5),1)
    # The drawing has a fine stem curling outward from the left window over
    # the two smaller openings.
    for i in range(3):
        t=np.linspace(0.,1.,s.n(24,12))
        y=4.606+.671*np.sin(t*pi*.865)+.17*t+.048*i
        b=-.309+.846*t
        p,n,_=skin(y,b,offset=.015)
        s.stroke('Crest line',p,(.028+.041*np.sin(t*pi))*(1.-.196*i),
                 ['4b6535','5e8643','3d6832'][i],BARK,s.n(7,5),1)

def awning(s):
    s.group='07 Kitchen service deck'
    for i in range(7):
        s.timber('Salvage',v(5.327+.308*i,-.118,3.49),(.296,.157,1.732+.129*cos(i*1.82)),
                 WOODROW[(i+4)%7],WOOD,rot_y(.021*sin(3.47*i)),bevel=.018)
    for k in (-1,1):
        z=3.52+k*.756
        q0=v(4.183,-.079,z)
        q1=v(7.23,.02,z)
        s.stroke('Stay',[q0-.44*UP,q1-.44*UP,q1+.29*UP],.107,'644531',WOOD,s.n(9,5),1)
        s.stroke('Below-deck corbel',[v(3.02,-.81,z),v(4.21,-.66,z),q1-.116*UP],.083,'46392b',WOOD,6,2)
        for n in range(5):
            a=mix(q0,q1,n/4)
            b=a+(1.512+.091*sin(n*3.32))*UP-.066*RIGHT
            s.stroke('Pier post',[a-.37*UP,b],.061,'53412d',WOOD,s.n(8,5),1)
            s.orb('Planed spar end',b,(.056,.026,.056),'72563c',WOOD,7,4)
            if n:
                s.stroke('Edge pole',[b0,b],.044,'746248',WOOD,6,1)
                s.stroke('Railing bias',[a0+UP*.24,b],.036,'80623f',WOOD,5,1)
                s.stroke('Railing bias',[a+UP*.18,b0],.041,'654937',WOOD,5,1)
            b0=b;a0=a
        for n in range(s.n(11,5)):
            w=s.n(.305,.678)
            p=mix(q0,q1,(n+.5)/s.n(11,5))+v(.0,-.173,k*.058)
            s.timber('Rough kick plank',p,(w,.612+.057*cos(n),.051),WOODROW[(n+5)%7],WOOD,rot_z(.052*cos(n)),.007)
    s.stroke('End rail',[(7.20,1.467,2.73),(7.229,1.453,4.32)],.058,'72563c',WOOD,7,1)
    s.group='08 Membrane shelter'
    wing=len(data)
    hub=v(6.94,4.05,3.28)
    anchors=np.array([(4.29,3.23,2.66),(5.276,4.417,3.036),(6.948,6.965,3.813),
        (8.02,6.524,3.475),(9.245,5.982,3.10),(10.034,4.364,3.12),
        (9.314,2.618,2.88),(7.811,1.87,2.67),(6.037,2.427,2.569),(4.674,2.552,2.512)])
    # A distinct sail gore between each pair of spars. Taut inward scallops
    # are sharp at the knuckles and become shallower towards the centre.
    for i,p in enumerate(anchors):
        q=anchors[(i+1)%len(anchors)]
        a=np.linspace(.00017,1.,s.n(9,4))[:,None]
        b=np.linspace(.0,1.,s.n(13,6))[None,:]
        depth=.21+.147*cos(1.93*i)
        pull=depth*np.sin(pi*b)*a*a
        uv=a-pull
        xyz=hub+(mix(p,q,b[...,None])-hub)*uv[...,None]
        xyz+=FRONT*(.35*np.sin(a*pi)+.067*a*np.sin(b*pi))[...,None]
        xyz+=UP*(.112*np.sin(pi*a))[...,None]
        c=hue('58735f','98aa7b',.63+.089*np.cos(12*b+i)+.046*np.sin(a*26)+.119*sin(i*4.23))
        s.mesh('Membrane gore %d'%i,xyz,c,FABRIC)
        s.stroke('Bound seam',xyz[:,0],.015,'826c46',THREAD,5,1)
        s.stroke('Grommet edge',xyz[-1],.019,'897854',THREAD,5,1)
        if i in (0,1,8,9):continue
        outward=unit(p-hub)
        pin=p+outward*.247
        s.stroke('Forked spar',[mix(p,hub,.141),p,pin],[.043,.039,.019],'725a3a',WOOD,6,2)
        s.orb('Wooden bead',p,(.067,.063,.061),'655136',WOOD,7,5)
        if not s.far:s.stroke('Strained sinew',[p,hub+.18*BACK],.008,'967a52',THREAD,4,1)
        if i==7:
            s.stroke('Pendant',[p,p-.373*UP],.014,'927b57',THREAD,5,1)
            s.orb('Stone counterweight',p-.392*UP,(.105,.119,.119),'61523b',BARK,8,6)
    for q in ((7.14,1.309,2.72),(6.426,.045,4.36),(4.329,3.37,3.91)):
        s.stroke('Mast',[q,hub+.077*BACK],.047,'725739',WOOD,s.n(8,5),1)
    s.stroke('Broad spar',[v(4.5,2.835,2.805),hub+BACK*.176,anchors[4]],[.093,.061,.021],
             '846741',WOOD,7,2)

    # The membrane tucks over the posts and catches behind the upper rail.
    for part in data[wing:]:
        xyz=space(part)
        xyz[:,0]=4.76+1.012*(xyz[:,0]-5.01)+.195*(xyz[:,1]-3.21)
        xyz[:,1]=1.817+1.082*(xyz[:,1]-2.06)+.203*(xyz[:,0]-6.82)
        part['p']=native(xyz)
    for a in (-1,1):
        z=3.5+.738*a
        s.stroke('Roof post',[(6.253,.03,z),(6.341,2.276,z+.04),(6.361,2.739,z-.04)],
                 [.069,.061,.05],'483422',WOOD,6,2)
        s.stroke('Truss',[(4.03,2.08,z),(5.746,2.29,z),(6.443,2.577,z)],
                 [.061,.057,.039],'483422',WOOD,6,2)
        for n in range(2):
            q=v(4.531+.776*n,1.404,z)
            s.stroke('Corbel',[q-.121*UP,q+.883*RIGHT+UP*.86],.042,'59402f',WOOD,6,1)
    for part in data:
        if part['group']=='07 Kitchen service deck':
            xyz=space(part)
            xyz[:,0]=4.038+.752*(xyz[:,0]-4.038)
            part['p']=native(xyz)

def spines(s):
    s.group='09 Forest crest'
    rng=np.random.default_rng(1231)
    # Brush clumps follow a swept parting across the top of the sphere.
    for i in range(s.n(173,71)):
        t=i*2.39
        w=sqrt(i/s.n(173,71))
        x=3.933*w*sin(t)-.169
        z=3.426+2.99*w*cos(t)
        y=C[1]+sqrt(max(.03,R*R-x*x-(z-C[2])**2))
        th=atan2(x,C[2]-z)
        p,n,c=skin(y,th)
        p-=n*.161
        height=rng.uniform(.237,.842)*(.91-.49*w+.36*cos(1.87*x)**2)
        if i%9==0:height*=1.082
        d=norm(UP*.87+RIGHT*(.512+.314*sin(i*3.64))+FRONT*.124+n*.521)
        k0=col('224e2e')*(.82+.36*rng.random())
        k1=col('659346')*(.81+.34*rng.random())
        for k in range(s.n(3,2)):
            a=i*1.462+2.14*k
            length=height*(1.-.173*k)
            reach=arm(a)
            q=p+(d+.19*reach)*length
            s.blade('Brush',p,q,length*(.124-.011*k),side(a),k0,k1,LEAF,
                    bend=(n*.132-.138*RIGHT)*length,roll=.542,reach=.562,
                    steps=s.n(6,4),cols=s.n(4,3),phase=a,weight=.375)
    s.group='10 Moss tufts'
    rng=np.random.default_rng(6351)
    for i in range(s.n(545,124)):
        b=2.399963*i
        y=rng.uniform(-1.893,7.25)
        bn=periodic(b)
        if -1.4<bn<1.92 and -1.12<y<5.86:
            if -.34<bn<.34 and y<3.3:continue
            if -.728<bn<.137 and 3.1<y<5.45:continue
            if .111<bn<1.125 and y>2.356:continue
            if 1.115<bn and -.84<y<3.25:continue
        if 1.988<bn<2.808 and y<3.13:continue
        p,n,c=skin(y,b)
        a=lat(b);b1=norm(np.cross(n,a));frame=np.column_stack((a,b1,n))
        d=rng.uniform(.089,.249)
        c0=c*rng.uniform(.824,1.147)
        if i%3!=2:
            s.orb('Micro hummock',p-n*.038,(d*.83,d*1.076,d*.445),c0,MOSS,
                    s.n(7,5),s.n(4,3),frame,.81,.16)
        if s.far or i%4==1:continue
        for j in range(3):
            x=(j-1.)*d*.372
            m=p+x*a-n*.068
            q=p+n*d*.526+.113*a+b1*d*(1.0+.23*sin(i+j))
            s.blade('Fibres',m,q,.093,a,c*.833,c0*1.183,LEAF,bend=n*.064,steps=4,cols=3,
                      phase=.082*i,roll=.67)
    # Small former mushroom cultivation chamber at the rear, partly hidden by the main body.
    s.group='11 Mycelium bell'
    root=v(-4.67,3.91,6.97)
    s.orb('Nursery shell',root,(1.42,1.68,1.39),'5c873d',MOSS,s.n(23,14),s.n(12,7),
          power=.964,ruffle=.113,paint=lambda p,t,a:hue('48643a','789d48',t+.17*np.sin(7*a)))
    s.pipe('Tree graft',[(-3.55,2.64,6.21,.627),(-4.18,2.69,6.72,.929),(-4.05,4.74,6.73,.523),
        (-4.081,5.46,6.64,.272),(-4.422,6.83,6.53,.156)],'476938',BARK,s.n(14,8),2,rough=.12)
    for k in range(s.n(16,8)):
        a=2.41*k
        p=root+arm(a)*.897+UP*1.013
        h=.441+.232*cos(a)**2
        s.blade('Sprouts',p,p+arm(a)*.232+h*UP,.16,side(a),'365a39','88a652',
                bend=.147*UP,steps=5,cols=3)

def needlefield(s):
    """Bathed in shaft light, the silhouette reads as individual fibre tips.
    One editable colony per stratum keeps the Blender outliner and export compact.
    """
    s.group='10 Moss tufts'
    rng=np.random.default_rng(1756)
    for crown in (False,True):
        n=(s.n(1640,309) if crown else s.n(9820,982))
        a=np.arange(n)*2.39996323
        y=rng.uniform((5.49 if crown else -1.99),7.716,n)
        mask=np.ones(n,bool)
        if not crown:
            # Apertures and the arch are unencumbered by blades. The sweep over
            # the face follows the azimuth of the actual room, not the camera.
            for b,h,w,k in [(0.,1.31,.295,1.675),(SIDE,1.22,.21,1.61),(REAR,1.19,.256,1.62),
                  (-.412,4.15,.181,.75),(.432,4.80,.124,.459),(.897,3.626,.156,.644)]:
                mask&=~((np.abs(periodic(a-b))<w)&(np.abs(y-h)<k))
        a=a[mask];y=y[mask]
        n=len(a);j=np.arange(n)
        p,normals,col0=skin(y,a)
        lateral=point(np.cos(a),np.zeros(n),np.sin(a))
        upright=norm(np.cross(lateral,normals))
        if crown:
            length=rng.uniform(.211,1.076,n)*(1.+.209*np.sin(p[:,0]*3.2)+.136*np.cos(p[:,2]*2.15))
            length*=.69+.44*soft(5.51,6.72,y)
            width=rng.uniform(.028,.108,n)
            axis=norm(UP*(.685+.33*np.sin(j*.948))[:,None]+RIGHT*(.285+.485*np.sin(j*3.11))[:,None]+.293*normals)
            drift=normals*.21-.232*RIGHT
            widthAxis=norm(RIGHT+np.cos(a*4.1)[:,None]*BACK-.32*UP)
            col0=hue('1d4d35','477439',.56+.31*np.cos(j*.9382)+.22*field(p[:,0],p[:,2],1.56))
        else:
            length=rng.uniform(.058,.217,n)
            width=rng.uniform(.016,.057,n)
            axis=norm(normals*.543+upright*(.672+.36*np.sin(j*2.28))[:,None]+lateral*(.452*np.cos(4.32*j))[:,None])
            drift=normals*.15
            widthAxis=lateral
        p=p-.024*normals
        levels=s.n(5 if crown else 3,3)
        t=np.linspace(0,1,levels)[None,:,None]
        scale=(1.1-.98*t**1.53) if crown else (.782+.22*np.sin(pi*t)-.686*t*t)
        m=p[:,None,:]+(t*axis[:,None,:]+np.sin(t*pi)*drift[:,None,:])*length[:,None,None]
        w=scale*width[:,None,None]*widthAxis[:,None,:]
        pos=np.stack((m-w,m+w),axis=2)
        c=col0[:,None,:]*(.787+.411*t+.118*np.sin(j*.851)[:,None,None])
        c=np.stack((c*.953,c*1.036),axis=2)
        nr=norm(np.cross(widthAxis,axis))
        nr=norm(nr+.34*normals*np.sign((nr*normals).sum(axis=-1,keepdims=True)))
        nr=np.broadcast_to(nr[:,None,None,:],pos.shape)
        st=np.stack([np.broadcast_to(np.array([-.95,.95]),pos.shape[:3]),np.broadcast_to(t,pos.shape[:3])],axis=-1)
        faces=quads(levels,2)[None,:,:]+j[:,None,None]*levels*2
        addmesh('Raked crest' if crown else 'Velvet',pos,faces.reshape(-1,4),c,
                LEAF if crown else MOSS,s.group,st=st,n=nr,weight=.164 if crown else .0)

def make(s):
    rim(s)
    awning(s)
    spines(s)
    needlefield(s)
