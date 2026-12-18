"""Local expression controls. Act on the lid and the lip opening only.
Dimensions in the head coordinate system, not screen space."""
from Cut import *
def headheight():
    return 874 if A.root.name.startswith('Riko') else 854
def read(ob):
    x,d,z=positions(ob).T
    return cols(x,headheight()-z,d)
def space(p):
    return cols(p[...,0],p[...,2],headheight()-p[...,1])
def key(o,name,p):
    if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name=name,from_mix=False);k.value=0
    k.data.foreach_set('co',np.ascontiguousarray(cold(space(p)),'f').ravel())
    return k
def muscle(o):
    if o.type!='CURVE':return
    deps=bpy.context.evaluated_depsgraph_get()
    orig=o.data
    orig.resolution_u=5;orig.bevel_resolution=1
    me=bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    n=bpy.data.objects.new('New',me);n.matrix_world=o.matrix_world
    for a in o.keys():n[a]=o[a]
    o.users_collection[0].objects.link(n)
    label=o.name;bpy.data.objects.remove(o,do_unlink=True)
    n.name=label
def lid(x):
    d=(x-45.)/22.
    return 8.9-5.1*d*d-.31*d
def blink(ob,loop):
    orig=read(ob)
    p=orig.copy()
    for j,scale in enumerate([.31,.8,1.,1.,1.]):
        sl=slice(loop+24*j,loop+24*(j+1))
        row=p[sl].copy()
        x,y,d=row.T
        u=(x-45.)/22.
        dst=lid(x)
        depth=105.7-.00443*x*x-.0090*(x-46)**2
        over=np.array([i<=9 or i>=22 for i in range(24)])
        y+=scale*(dst-y+np.where(over,.15,-.15))
        d+=scale*(depth-d+[.0,.76,1.42,-.2,-3.35][j])
        p[sl]=row
    key(ob,'Blink',p)
    for o in list(A.root.all_objects):
        if o.type!='MESH' or not o.name.startswith(('Brush line','Outer flick','Waterline','Lid  /','Sclera','Iris','Pupil','Window light','Amber pin','Ray •')):continue
        q=read(o)
        x,y,d=q.T
        r=abs(x)
        if o.name.startswith(('Sclera','Iris','Pupil','Window light','Amber pin','Ray •')):
            # A small recession of the whole eye protects the waterline.
            d-=9.2
        elif o.name.startswith('Lid'):
            y+=14;d+=1.1
        else:
            z=lid(r)
            if o.name.startswith('Brush'):
                old=q.reshape(4,-1,3)
                center=old[:,:,1].mean(0)
                dy=(old[:,:,1]-center).reshape(-1)
                y[:]=z+.77*dy-.43
                d[:]=105.7-.00443*x*x-.0090*(r-46)**2+1.58-.035*dy*dy
            elif o.name.startswith('Outer'):
                y[:]=z-.7+(y-y.mean())*.61
                d[:]=105.7-.00443*x*x-.0090*(r-46)**2+1.72
            else:
                y[:]=z
                d[:]=105.7-.00443*x*x-.0090*(r-46)**2-1
        key(o,'Blink',q)
def smile(ob):
    # Preserve the outer cage and its mirror. Replace just the four central
    # quads of the mouth seam with support loops and an inset inner lip.
    old=ob.data
    verts=list(read(ob));faces=[tuple(poly.vertices) for poly in old.polygons]
    eye=len(verts)-220
    assert eye>350, 'Unexpected portrait topology'
    idx=lambda r,i:r*20-25+i
    assert abs(verts[idx(17,0)][1]-59.8)<2.
    drop=set()
    for i in range(4):
        f=set([idx(r,j) for r in (17,18) for j in (i,i+1)])
        drop.update(j for j,poly in enumerate(faces) if set(poly)==f)
    assert len(drop)==4
    faces=[f for j,f in enumerate(faces) if j not in drop]
    new=[np.array(v) for v in verts]
    # Make room for the smile by shifting only the surrounding lip loops.
    def span(x):
        a=np.abs(x)/20.84
        return smooth(1.08,.04,a)**.57
    powers={14:-2.9,15:-6.94,16:-10.8,17:-12.56,18:7.52,19:5.83,20:2.9}
    for r in range(14,21):
        for j in range(5):
            k=idx(r,j);x,y,z=verts[k]
            new[k][1]+=powers[r]*span(x)
            new[k][2]+=-.32*span(x)
    # Trace a single path from the upper centre, around the corner and back.
    boundary=[idx(17,j) for j in range(5)]+[idx(18,j) for j in reversed(range(5))]
    last=boundary
    for t,off in ((.73,.12),(1.,.01),(1.,-.47),(1.,-2.15),(1.,-9.82),(1.,-19.55)):
        indices=[]
        for j,k in enumerate(boundary):
            top=j<5
            a=j if top else 9-j
            x=[0,6,12,17.4,20.67][a]
            y=61.76-(.00787 if A.root.name.startswith('Reg') else .01283)*x*x
            amt=[1.,.98,.88,.53,.215][a]
            q=verts[k].copy();r=new[k].copy()
            depth=(verts[boundary[a]][2]+verts[boundary[9-a]][2])*.5
            target=np.array([x,y+(.14 if not top else -.14),depth+off])
            q+=(target-q)*t
            target[1]+=(-13.29 if top else 8.19)*amt
            target[2]-=.32*amt
            r+=(target-r)*t
            indices.append(len(verts));verts.append(q);new.append(r)
        for j in range(len(last)-1):
            faces.append((last[j],indices[j],indices[j+1],last[j+1]))
        last=indices
    isReg=A.root.name.startswith('Reg')
    mesh=bpy.data.meshes.new(('Reg' if isReg else 'Riko')+' • lips and orbital controls')
    mesh.from_pydata(cold(space(np.array(verts))).tolist(),[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    mesh.materials.append(mat('Apricot • soft transitions',None,.44,.083,.044))
    ob.data=mesh
    tones=np.tile(rgb('eabd88' if isReg else 'ffcfad'),(len(verts),1))
    tones[-30:]=rgb('672930');tones[-40:-30]=rgb('8c3630');tones[-50:-40]=rgb('b46052')
    tint(ob,tones)
    key(ob,'Speak',np.array(new))
    # Existing smile remains the ink line. Add the depth behind the new rim.
    for o in list(A.root.all_objects):
        if o.type!='MESH' or not o.name.startswith(('Mouth  /','Chin light','Smile  /')):continue
        q=read(o);x,y,d=q.T
        a=np.interp(abs(x),[0,6,12,17.4,20.67],[1,.98,.88,.53,.215])
        if 'Chin' in o.name:y+=a*8.56;d-=1.71
        else:y-=a*12.56;d-=a*.42
        key(o,'Speak',q)
    blink(ob,eye)
def oral(g=False):
    A.use('03 • Oral cavity','head')
    A.palette({'interior':'743636 ink','teeth':'fff5df ink','tongue':'df867b ink','apex':'efa096 ink'})
    h=headheight()
    def front(x):
        return 105.1-.0084*x*x
    z=61
    # Colour band and central rose highlight follow the tongue. Keep the
    # tongue below the tooth line even midway through a smile.
    o=sphere('Buccal • lining',[0,86.9,h-z+2],[30,12.3,20],'interior',k=24,l=14,pow=.76,ink=0)
    a=np.linspace(-22.7,22.7,25)
    row=np.linspace(0,1,6)[:,None]
    high=z-15.65+4.69*(a/21)**2
    low=z-6.9+.67*np.cos(a*.142)-1.01*np.exp(-((abs(a)-15)/1.8)**2)
    y=high*(1-row)+low*row
    depth=front(a)-4.8+np.sin(pi*row)*.82
    p=cols(a,depth,h-y)
    tooth=grid('Buccal • upper teeth',p,'teeth',1,.78+.24*smooth(.15,.85,row),.23,False,hint=[0,1,0],th=1.82,bevel=.27)
    a=np.linspace(-18.,18.,27)
    v=np.linspace(-pi/2,pi/2,12)[:,None]
    high=z+10.52-12.18*np.cos(a/18.4*pi/2)
    low=z+14.1
    y=high+(low-high)*(.5+.5*np.sin(v))
    depth=front(a)-7.6+np.cos(v)*3.46
    p=cols(a,depth,h-y)
    col=rgb('df847b')+np.exp(-((y-z-4)/5.1)**2)[:,:,None]*rgb('884635')
    tongue=grid('Buccal • tongue',p,'tongue',1,col,.11,False,hint=[0,1,0],th=1.6,bevel=.24)
    q=read(tongue);q[:,1]+=1.1;q[:,2]-=1.2
    tongue.data.vertices.foreach_set('co',np.ascontiguousarray(cold(space(q)),'f').ravel())
    key(tongue,'Speak',read(tongue)+[0,-1.1,1.2])
def make():
    for o in list(A.root.all_objects):
        if o.type=='CURVE':muscle(o)
    bpy.context.view_layer.update()
    ob=next(o for o in A.root.all_objects if o.name.startswith('01   Riko'))
    smile(ob);oral()
def pose(blink,say):
    for ob in A.root.all_objects:
        if ob.type!='MESH' or not ob.data.shape_keys:continue
        bl=ob.data.shape_keys.key_blocks
        if 'Blink' in bl:bl['Blink'].value=blink
        if 'Speak' in bl:bl['Speak'].value=say
    bpy.context.view_layer.update()
