"""Editor-exported, authored reductions of the Basin, Fan, and Bud crowns.
Keep the vessel profile, peripheral fluting, falls and rind silhouette."""
from Highlands import *
from Canopy import grouped

def disk(s,p,c,kind):
    n=p.shape[1]
    ring=p[1:].reshape(-1,3)
    colors=c[1:].reshape(-1,3)
    centre=p[0].mean(axis=0)
    pts=np.vstack((centre,ring))
    hue=np.vstack((c[0].mean(axis=0),colors))
    cap=[(0,j+1,(j+1)%n+1) for j in range(n)]
    for i in range(len(p)-2):
        for j in range(n):
            x=n*i+j+1;y=n*i+((j+1)%n)+1
            cap.extend([(x,x+n,y+n),(x,y+n,y)])
    addmesh('Still water',pts,cap,hue,kind,s.group,
            st=pts[:,[0,2]]*.13,n=np.tile(UP,(len(pts),1)))
def crown_shape(index,lod):
    s=bodies[index]
    s.far=True
    s.well()
    old=data.pop()
    name=species[index]+('Middle' if lod==1 else 'Ridge')
    s.group=name
    # Retain the bottom ring and its immediate neighbour unconditionally.
    m=lod==1
    sides=((28,20,14) if m else (16,12,9))[index]
    low=[0,1,2,3,4,6,7,9,11,12,14,16,18,20,22] if m else [0,2,4,7,9,12,15,19,22]
    lip=([23,25,27,29,31,33] if m else [25,29,33]) if s.pool else (
        [24,26,28,29] if s.fan else [24,26,28,30,31])
    bands=low+lip
    rows=s.profile[bands]
    y=rows[:,0:1];r=rows[:,1:2]
    a=(np.arange(sides)/sides*TAU)[None,:]
    xy=s.shape(a,r,y)
    # Carry through the authored pigment and broad bands, keeping small
    # details on the near mesh rather than baking a photograph into the LOD.
    roll=old['c'].reshape((len(s.profile),-1,3))[bands]
    count=roll.shape[1]
    taps=np.rint(np.arange(sides)/sides*count).astype(int)%count
    dye=roll[:,taps]
    s.mesh('Flaring basin',xy,dye,SHELL,loop=True,st=curve_uv(a/TAU,np.array(bands)[:,None]/len(s.profile)))
    if s.pool:
        sub=np.asarray([.0,5.98,8.993,10.36] if m else [.0,7.52,10.4])[:,None]
        p=s.shape(a,sub,0.)
        p[:,:,1]=-.004
        dye=hue('509887','99ccb0',.117+.496*soft(2.,9.7,sub)+.197*np.cos(a*2.1+sub))
        disk(s,p,dye,POND)
        # Sample the exact original curves at both ends. The source stream
        # has 14 x 4 control points per outlet. At distance two rails suffice.
        s.falls()
        streams=data[-4:]
        del data[-4:]
        for j,w in enumerate(streams):
            pp=space(w).reshape((14,4,3))
            pigment=w['c'].reshape((14,4,3))
            uv=w['uv'].reshape((14,4,2))
            sel=[0,1,2,4,6,8,10,11,12,13] if m else [0,1,5,9,12,13]
            pp=pp[sel][:,[0,-1]]
            pp=mix(pp.mean(axis=1,keepdims=True),pp,1.10 if m else 1.35)
            s.group=name
            s.mesh('Falls',pp,pigment[sel][:,[0,-1]],FALL,st=uv[sel][:,[0,-1]],weight=.46)
    if s.bud:
        # The high leaf blades are visible above the rim.
        s.group=name
        for j in range(7):
            a0=j*2.39998
            t=np.linspace(0.,1.,6 if m else 4)[:,None]
            u=np.linspace(-1.,1.,4 if m else 3)[None,:]
            q=a0+1.56*t+u*(.673*np.sin(pi*t)**.42+.041)
            d=9.3-7.*t**1.78
            h=2.+4.78*t+1.97*np.sin(pi*t)+.41*np.cos(q+j)
            s.mesh('Infolded bud',point(d*np.sin(q),h,d*np.cos(q)),
                hue('365330','a6b553',.21+.56*t+.11*np.cos(a0)),SHELL)
    rng=np.random.default_rng(697+index)
    if not s.bud:
        for i in range(41 if m else 21):
            a0=i*2.399+.228
            d=rng.uniform(7.44,10.571)
            h=np.interp(d,s.stemprofile[11:,1],s.stemprofile[11:,0])
            anchor=s.shape(a0,d,h+.32)
            reach=rng.uniform(.621,3.382)*(1. if not i%3 else .746)
            width=rng.uniform(.142,.436)
            basis=side(a0)*width
            foot=anchor+arm(a0)*width
            tip=foot+v(0,-reach,0)-arm(a0)*width*.634
            pts=np.array([foot-basis,foot+basis,foot+arm(a0)*width*2.,tip])
            addmesh('Serrated lip',pts,[(0,1,3),(1,2,3),(2,0,3)],
                np.array([col('41523d')]*3+[col('263933')]),BARK,name)
    transform(data,scale=np.full(3,s.scale))
    for o in data:o['group']=name
    return name
