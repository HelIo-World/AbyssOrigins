from Form import *
FG='01 • Face';EYES='12 • Eyes';MOUTH='11 • Smile'
# The two halves of the face share a ring at y=497 except in the mouth.
# Map the corner vertices to the same index to remove the cut outside the lip.
def profile(u):
    a=np.minimum(1.,np.abs(u))
    up=497.-7.75*(1.-a)**1.52+.78*np.sin(pi*a)
    low=497.+20.15*np.maximum(0,1.-a*a)**.56
    return up,low
def sculpt(fine,depth,skin,paint):
    seam=497.
    def sample(y):
        return [np.interp(y,fine[:,0],fine[:,i]) for i in (1,2,3,5)]
    w,_,_,e=sample(seam)
    ts=np.arcsin((26.18/w)**(1./e))
    # 32 edges along upper and lower lip, eased at the corners.
    U=np.sin(np.linspace(-.5*pi,.5*pi,33))
    front=np.arcsin(signed(U*26.18/w,1/e))
    outside=np.linspace(ts,2*pi-ts,82)[1:-1]
    angles=np.concatenate((front,outside))[None,:]
    y=np.unique(np.r_[fine[:,0],477.,485.,493.,495.,497.,499.,501.,503.,523.])
    yh=y[y<=seam];yl=y[y>=seam]
    height=np.concatenate((yh,yl))[:,None]
    wid,zc,zd,pp=sample(height)
    xx=wid*signed(np.sin(angles),pp)
    yy=height+np.zeros_like(xx)
    zz=zc+zd*signed(np.cos(angles),pp)
    exposed=(np.cos(angles)>.12).ravel()
    top,low=profile(U)
    yy[:len(yh),:len(U)]+=(top-seam)*soft(474.,497.,height[:len(yh)])
    s=(height[len(yh):]-seam)/(y[-1]-seam)
    yy[len(yh):,:len(U)]+=(low-seam)*(1-s)
    # Hold the X stations under each mouth corner until the lip is complete,
    # then map them onto the *new* jaw section. Collapsing a column with the
    # previous section's width would invert quads below an open mouth.
    xc,_,_,anglePower=sample(yy)
    inner=np.minimum(.685*xc,26.18)
    xx[:,:len(U)]=U*inner[:,:len(U)]
    outer=np.cos(angles[0])>0;outer[:len(U)]=False
    v=np.abs(np.sin(angles))**anglePower
    tmin=np.sin(ts)**anglePower
    side=np.sign(np.sin(angles))*(inner+(xc-inner)*np.maximum(0.,v-tmin)/(1.-tmin))
    xx[:,outer]=side[:,outer]
    zz[:,exposed]=depth(xx[:,exposed],yy[:,exposed])
    # Keep the cheek curved into a subtle, convex lip, strongest at the lower center.
    yy0,yy1=profile(xx/26.18)
    zz+=.58*np.exp(-(np.minimum(abs(yy-yy0),abs(yy-yy1))/2.6)**2)*soft(29,22,abs(xx))*soft(65,96,zz)
    pos=np.stack([xx,yy,zz],-1)
    colors=paint(col(skin),pos,angles,height)
    colors*=1.-.023*np.exp(-((xx/22)**2+((yy-462.)/7.)**2))[...,None]
    rows,cols=xx.shape
    faces=quads(rows,cols,True)
    step=(len(yh)-1)*cols
    faces=faces[(faces[:,0]<step)|(faces[:,0]>=step+cols)]
    faces=np.where((faces>=step+cols)&(faces<=step+cols*2-1)&((faces==step+cols)|(faces>=step+cols+len(U)-1)),faces-cols,faces)
    indices,tri=np.unique(faces.ravel(),return_inverse=True)
    head=patch('Face • split lip topology',pos.reshape(-1,3)[indices],tri.reshape(-1,4),colors.reshape(-1,3)[indices],1,.92,FG)
    faceN=normalise(head)
    # Average normals across the dense radial vertices near the chin tip.
    jaw=soft(522,526.8,head['p'][:,1])
    head['n']=norm(mix(faceN,[0,1.,.081],jaw[:,None]))
    return pos[len(yh)-1,:len(U)],pos[len(yh),:len(U)],U
def mouth(depth,edge):
    top,bottom,u=edge
    x=u*26.18
    intro=top[:,1];end=bottom[:,1]
    def point(X,Y):
        a=np.minimum(1.,np.abs(X/26.18))
        return depth(X,Y)-.9-3.8*np.maximum(.0,1.-a*a)**.72
    t=np.linspace(0.,1.,19)[:,None]
    z=mix(top[:,2],bottom[:,2],t)
    dip=np.maximum(0.,np.sin(t*pi)*(1-u*u))**.51
    back=np.stack((x+t*0,mix(intro,end,t),z-dip*14.68),axis=-1)
    pigment=mix([78,46,51],[151,78,74],t[...,None])
    colormap=pigment*(.84+.16*(1.-dip)[...,None])
    grid('Recess and inner lip',back,colormap,12,0,MOUTH)
    # Fixed broad smile for the color comparison. Separate edges, enamel and tongue.
    T=np.linspace(0.,1.,6)[:,None]
    corners=np.exp(-((abs(u)-.746)/.121)**2)
    tooth=(.23+4.77*(1.-np.abs(u))**1.47+2.37*corners)*soft(1.,.87,np.abs(u))
    tooth=np.minimum(tooth,(end-intro)*.65)
    xs=(x+0*T);ys=intro+T*tooth
    dz=depth(xs,ys)-.21-T*2.7*(.74+.26*np.abs(u))
    c=mix([224,215,210],[255,249,245],T[...,None])+np.zeros_like(xs)[...,None]
    grid('Enamel • two corner teeth',np.stack((xs,ys,dz),-1),c,11,0,MOUTH)
    def toothline():
        return [(xi,y,z+.085,.08+.26*min(1.,abs(y-497.))) for xi,y,z in zip(x,ys[-1],dz[-1])]
    wire('Enamel edge',toothline(),'6c4847',group=MOUTH,k=1)
    # A curved, recessed tongue, rising towards the viewer at its lower rim.
    a=np.linspace(-1,1,29)[None,:];v=np.linspace(0,1,11)[:,None]
    X=a*(19.15+1.35*np.sin(pi*v))
    topY=500.2+7.69*(1.-np.maximum(0,1-a*a)**.61)+.48*np.exp(-a*a*44.)
    Y=mix(topY,profile(X/26.18)[1]+1.2,v)
    Z=point(X,Y)-1.9+2.16*np.sin(pi*v)+.92*(1-a*a)
    Z=mix(Z,depth(X,Y)-.56,soft(.55,1.,v))
    g=soft(.02,.64,v)*(.74+.26*(1-a*a))
    tone=mix([178,97,89],[238,160,140],g[...,None])
    grid('Tongue • convex',np.stack((X,Y,Z),-1),tone,11,0,MOUTH)
    wire('Tongue turn',[(a,b,c+.23,.27) for a,b,c in zip(X[0],Y[0],Z[0])],'91504c',group=MOUTH,k=1,seg=5)
    for j,ring in enumerate([top,bottom]):
        wire('Lip fold '+str(j),[(a,b,c+.11,.51+.29*(1-abs(a)/26)) for a,b,c in ring],('593e38','734846')[j],group=MOUTH,k=1,seg=7)
    for side in (-1,1):
        x=side*26.18
        wire('Raised corner',[(x,497.,depth(x,497)+.6,1.),(x+side*2.,497.,depth(x+side*2,497.)+.53,.75),
            (x+side*5.,495.5,depth(x+side*5.,495.5)+.46,.064)],'5d3e34',group=MOUTH,k=4)
def oval(depth,x,y,w,h,color,name,d,kind=11,rot=0.,outline=None):
    a=np.linspace(-pi*.5+.002,pi*.5-.002,15)[:,None]
    b=np.linspace(-1,1,17)[None,:]
    xx=w*np.cos(a)*b
    yy=h*np.sin(a)+b*0
    X=x+xx*cos(rot)-yy*sin(rot)
    Y=y+xx*sin(rot)+yy*cos(rot)
    z=depth(X,Y)+d+.42*(1-b*b)*np.cos(a)
    grid(name,np.stack((X,Y,z),axis=-1),color,kind,0,EYES)
    if outline:
        a=np.linspace(0,2*pi,44,endpoint=False)
        X=x+w*np.cos(a)*cos(rot)-h*np.sin(a)*sin(rot)
        Y=y+w*np.cos(a)*sin(rot)+h*np.sin(a)*cos(rot)
        arc=np.stack((X,Y,depth(X,Y)+d),axis=-1)
        wire(name+' rim',arc,outline,.37,EYES,k=1,closed=True)
def eye_patch(depth,side):
    u=np.linspace(0,1,39)[None,:];t=np.linspace(.0,1.,32)[:,None]
    u=.5-.5*np.cos(pi*u)
    x0=36.4+48.7*u
    y0=423.82+3.7*u-6.75*np.sin(pi*u)**.83
    y1=451.78+4.24*u+3.02*np.sin(pi*u)**.71
    X=(x0+1.44*(1.-u)*(soft(.77,.998,t)+soft(.23,.01,t))-1.55*u*soft(.81,1.,t)-1.44*t*u-1.22*(1-u)*np.sin(pi*t)+2.12*u*np.sin(t*pi))*side
    Y=mix(y0,y1,t)+.7*side
    # Slight bulge with soft corners. The inside rim remains flush to the muzzle.
    Z=depth(X,Y)+.81+2.37*np.sin(pi*t)*np.sin(pi*(u*.9+.05))
    dx=(X-side*57.23)/17.78;dy=(Y-437.18-.72*side)/17.42
    uv=np.stack((dx,dy),-1)
    uv_t=np.stack((u+0*t,t+u*0),-1)
    dist=np.hypot(dx,dy)
    base=mix([197,189,190],[255,254,248],soft(.038,.36,t)[...,None])+0.*uv_t[...,:1]
    iris=mix([33,41,28],[192,185,66],soft(-.59,.81,dy)[...,None])
    iris=mix(iris,[250,246,145],soft(.664,.9,dist)[...,None])
    iris=mix(iris,[55,54,32],soft(.92,.995,dist)[...,None])
    iris=mix(iris,[99,48,31],soft(.218,.163,np.hypot(dx*.48,dy))[...,None])
    iris=mix(iris,[246,245,228],soft(.325,.265,np.hypot(dx+.74,dy+.399))[...,None])
    base=mix(iris,base,soft(.998,1.011,dist)[...,None])
    name='Eye '+str(side)
    eye=grid(name,np.stack((X,Y,Z),-1),base,20,0,EYES,uv=uv,flip=side<0,aux=uv_t)
    def stroke(label,x,y,z,r,c):
        r=np.broadcast_to(r,x.shape)
        wire(label+' '+str(side),np.stack((x,y,z,r),-1),c,group=EYES,k=1,seg=7)
    for k,a in [(0,1),(-1,0)]:
        stroke('Upper lid' if a else 'Lower lid',X[k],Y[k],Z[k]+.36,1.1+.55*u.ravel() if a else .39+.072*u.ravel(),'43383a' if a else '776453')
        line=Y[k]-(2.75+1.25*np.sin(pi*u[0]))
        if a:stroke('Lid turnover',X[k],line,depth(X[k],line)+.69,.55*np.sin(pi*u[0])+.14,'866e57')
    for j in [0,-1]:
        stroke('Corner',X[:,j],Y[:,j],Z[:,j]+.06,.36+(.51 if j else .18)*(1.-t[:,0])**2,'55463a')
    for back,off,c in [(False,0,'352e34'),(True,-2.2,'796a62')]:
        arc=[(80,422,1.32),(85,426,1.02),(88,431,.24)] if not back else [(79,421,.66),(84,423,.64),(88,426,.14)]
        wire('Corner curl',[(x*side,y+off,depth(x*side,y+off)+1.52,r) for x,y,r in arc],c,group=EYES,k=4)
    arch=[(32,409,.11),(46,404,.93),(60,402.6,1.31),(71,404,.62),(76,406,.11)]
    wire('Ash brow',[(x*side,y,depth(x*side,y)+1.32,r) for x,y,r in arch],'706052',group=EYES,k=4)
    oval(depth,80.1*side,469.3+side,12.95,7.6,'f4eeee','Cheek milk',1.11,11,.186*side,'8b7365')
    for i in range(3):
        start=86.+i*.67;y=466.4+i*4.2
        base=depth(side*start,y)
        arc=[(start,y,base+2.42,.32),(94,y-2.3+i*2.52,89.,.51),(107+i*1.9,y-4.9+i*5.,98.,.48),(121+i*2.,y-5.+i*6.3,102.,.043)]
        wire('Vibrissa '+str(i),[(s*side,b,c,d) for s,b,c,d in arc],('6e5b4a','715e4d','806858')[i],group=EYES,k=4)
def make(fine,depth,skin,paint):
    edge=sculpt(fine,depth,skin,paint)
    mouth(depth,edge)
    for s in [-1,1]:eye_patch(depth,s)
    oval(depth,.6,460.61,2.13,1.22,'856854','Nose dot',.26,12)
    oval(depth,.5,459.78,1.02,.38,'d1b799','Nose fleck',.79,11)

