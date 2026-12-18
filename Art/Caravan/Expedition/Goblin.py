"""Reg • amber glass. Unique facial sculpt over the shared, editable loop layout.
The head plane is Z=854 in studio dimensions. Eyes use millimetres around that
plane. Only the independently authored headgear, base locks and ears are read
from the previous Caravan portrait."""
from Cut import *
import Cage as S
import Play
S.C=854.
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def eyes(M,b):
    f=lambda n,q,m,**kw:S.surface(n,q,M[m],group='02 • Expression',**kw)
    x,y=np.meshgrid(np.linspace(17.6,74,32),np.linspace(-28,25,29))
    base=f('Sclera',cols(x*b,y,S.cornea(x,y)), 'white',subd=1,flip=(b<0))
    whites=mix(rgb('bba09a'),rgb('fffdf6'),smooth(-19.,-5.1,y+.011*(x-44)**2))
    whites=mix(whites,rgb('f4ded1'),smooth(18.,24.,abs(x-44.5))*.39)
    tint(base,whites)
    def patch(n,ctr,radius,key,dep,na=36,nr=6,square=1.):
        t,r=np.meshgrid(np.arange(na)*(2*pi/na),np.linspace(.0001,1,nr))
        u=ctr[0]+radius[0]*cc(t,square)*r
        v=ctr[1]+radius[1]*ss(t,square)*r
        xx=43.64+u*13.65*(1.-.034*v+.018*np.sin(2.97*v))
        yy=-.758+v*17.82
        ob=f(n,cols(xx*b,yy,S.cornea(xx,yy)+.32+dep),key,loop=True,flip=(b>0))
        return ob,u,v,r
    iris,u,v,r=patch('Iris  /  golden inner arc',(0,0),(1,1),'iris',0.,80,48,.94)
    # Fine burnt edge, brown pupil bed, a yellow inner arc and a lower cream ring.
    a=v+.36*u*u
    q=mix(rgb('3d2731'),rgb('9f602a'),smooth(-.84,.21,a))
    q=mix(q,rgb('efb734'),smooth(-.24,.31,a))
    ray=smooth(-.13,.44,v+.71*u*u)*smooth(.26,.58,r)*smooth(1.01,.74,r)
    q=mix(q,rgb('ffe891'),ray*.96)
    arc=smooth(.47,.64,r)*smooth(.88,.75,r)*smooth(.14,.33,a)
    q=mix(q,rgb('fff1b3'),.88*arc)
    q=mix(q,rgb('ffce50'),.76*smooth(.77,.85,r)*smooth(.29,.74,a))
    ink=mix(rgb('271c2b'),rgb('693522'),smooth(-.21,.72,v))
    q=mix(q,ink,smooth(.839,.912,r))
    tint(iris,q)
    pupil,u,v,r=patch('Pupil  /  umber lozenge',(0.,-.088),(.174,.432),'iris',.152,48,16,.95)
    q=mix(rgb('221823'),rgb('52271a'),smooth(-.296,.349,v))
    q*=1.06-.27*smooth(.76,.94,r)[...,None]
    tint(pupil,q)
    for u,v,rx,ry,k in [(-.554,-.365,.167,.143,'window'),(.334,.276,.046,.045,'dew'),(-.49,.407,.063,.039,'dew')]:
        patch('Window light',(u*b,v),(rx,ry),k,.35,32,6)
    def brush(n,xy,widths,key,dep):
        slope=np.gradient(xy,axis=0)
        normals=norm(np.column_stack([slope[:,1],-slope[:,0]]))
        points=[]
        for r,bias in ((-.39,0.),(-.23,.15),(.56,.19),(1.,0.)):
            x,y=(xy+normals*(np.asarray(widths)*r)[:,None]).T
            points.append(cols(x*b,y,np.maximum(S.orbit(x,y),S.cornea(x,y))+dep+bias))
        f(n,np.array(points),key,subd=2,flip=(b>0))
    brush('Brush line / lid',np.vstack((S.eye2[21:],S.eye2[:10])),[.09,.43,1.27,2.2,3.6,4.3,4.67,4.38,3.42,2.96,2.13,1.1,.19],'umber',.84)
    brush('Waterline',S.eye2[9:22],[.22,.67,.69,.46,.33,.23,.21,.26,.35,.36,.37,.25,.07],'sepia',1.)
def expression(M,ob):
    bpy.context.view_layer.update()
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def face(x,y):
        ok,p,n,idx=ev.ray_cast(Vector(S.world((x,y,230))),Vector((0,1,0)))
        return -p.y*1000 if ok else S.orbit(abs(x),y)
    for b in [-1,1]:
        eyes(M,b)
        path=[(22.,-17.3,.09),(25.7,-20.6,.46),(30.5,-22.74,.44),(33.6,-23.1,.08)]
        S.hairline('Lid  /  crease',[(x,y,face(x*b,y)+.57,w) for x,y,w in path],M['sand'],b)
        for trim in [0,1]:
            pts=np.array([(22.8,-31.8,1.8),(24.8,-32.1,4.4),(30.9,-33.8,6.84),(39.2,-35.36,7.55),
                    (46.6,-35.4,6.61),(52,-34.,4.17),(56,-32.7,2.32),(57.7,-31.9,.26)])
            pts[:,1]+=(.064*(pts[:,0]-24.)-.6) if b<0 else 0.
            pts=sample(pts,3)
            x,y,w=pts.T
            x-=trim*.16
            t=np.linspace(-1,1,7)[:,None]
            yy=y+t*(w+.62*(1-trim))
            xx=x-.62*(1-trim)+t*.64
            zz=np.array([[face(u*b,v) for u,v in zip(a,c)] for a,c in zip(xx,yy)])+1.3+trim*.79-.48*t*t
            base=rgb('5a3d39') if not trim else rgb('a7a1a2')
            q=base*(1.-.17*t+.06*np.cos(2.1*t))[:,:,None]
            br=S.surface("Brow  /  "+("smoke" if trim else "line"),cols(xx*b,yy,zz),M['brow'],subd=1,flip=b>0,group='02 • Expression')
            tint(br,np.broadcast_to(q,(*zz.shape,3)))
    path=[(-18.47,58.98,.09),(-16.46,59.51,.495),(-11.,60.32,.59),(-5.,60.97,.63),(2.,61.31,.7),(8.,60.83,.62),(14.,59.9,.57),(18.,58.66,.44),(18.77,58.41,.081)]
    S.hairline('Mouth  /  closed',[(x,y+.38,face(x,y+.38)+.354,w) for x,y,w in path],M['lips'])
    S.hairline('Chin light',[(x,y,face(x,y)+.21,w) for x,y,w in [(-4.2,64.3,.08),(.4,64.45,.27),(4.1,64.,.03)]],M['chin'])
    S.hairline('Nose  /  point',[(x,y,face(x,y)+.4,w) for x,y,w in [(-.46,30.69,.065),(-.14,31.49,.62),(-.41,32.3,.08)]],M['nose'])
    S.hairline('Nose  /  daylight',[(x,y,face(x,y)+.34,w) for x,y,w in [(-1.98,26.95,.11),(-1.29,26.92,.54),(-.88,27.31,.08)]],M['dew'])
def features():
    # The inner corner starts high, and the relatively upright outer corner
    # rolls into a tighter, flatter lower arc than the green-eyed character.
    S.eye2[:]=np.array([
        (26.6,-12.9),(30.5,-16.8),(36.8,-19.97),(44.1,-21.1),(51.5,-20.1),(57.9,-17.25),(62.3,-12.64),
        (65.1,-7.37),(66.65,-1.73),(66.67,4.94),(65.93,10.14),(63.76,14.1),(60.2,16.76),
        (55.3,17.95),(50.1,18.62),(44.45,18.59),(39.,18.07),(34.8,17.5),(31.12,16.03),
        (27.84,13.38),(25.7,10.45),(24.5,6.5),(23.69,.23),(24.12,-6.76)])
    M=dict(skin=mat('Sun • clay','eabd88',.43,.07,.049),white=mat('White',None,.88,0),iris=mat('Sunrise',None,.946,0),
      umber=mat('Ink • iris','322129',.75,0),window=mat('Skylight','fffdf2',1,0),dew=mat('Day','ffefcd',.89,0),
      sepia=mat('Walnut','744131',.73,0),brow=mat('Smoke',None,.6,0),sand=mat('Ochre','a66743',.68,0),
      lips=mat('Half smile','693226',.65,0),chin=mat('Warm light','ffda9c',.59,0),nose=mat('Nose','9d5f33',.55,0))
    ob=S.head(M);ob.name='01   Reg  /  portrait'
    expression(M,ob)
    for o in list(bpy.context.scene.objects):
        if o.type not in ('MESH','CURVE'):continue
        if o.get("layer"):continue
        o['layer']='head';o['line']=.51 if o==ob else 0.;o['outline']='82462e'
        Play.muscle(o)
    bpy.context.view_layer.update()
    for c in list(bpy.context.scene.collection.children):
        if c!=A.root and c.objects and c.name not in A.root.children:A.root.children.link(c)
    Play.smile(ob);Play.oral(True)
    return ob
def planes(p):
    x,y,d=p.T;r=abs(x);turn=smooth(13.,73.,d)
    upper=smooth(60.,16.,y)
    # Stronger shelf under the brow, wider zygomatic, shorter jaw and
    # a distinctly flatter chin tip. The profile keeps a small real nose.
    x*=1.+.045*smooth(51,89,r)*(.59+.41*upper)
    x+=np.sign(x)*smooth(19,62,r)*np.exp(-((y-63.)/16.)**2)*3.51
    x-=np.sign(x)*1.2*np.exp(-((y-79)/8.6)**2)*smooth(23.,48.,r)*turn
    tip=np.exp(-((y-29.)/7.)**2-(x/11.)**2)
    d-=tip*2.06*turn
    d+=1.61*smooth(-14.,42.,y)*smooth(29.,53.,r)*turn
    d-=1.72*smooth(31,69,y)*smooth(52,23,r)*turn
    d-=1.32*smooth(60,89,r)*smooth(44,3,y)*turn
    # A shorter, more upright mid-face. Mouth motions are wholly local.
    y-=3.56*smooth(22,62,y)
    y-=1.83*smooth(63,93,y)*turn
    y+=1.56*smooth(3,24,r)*smooth(63,95,y)*turn
    return p

def cheek_tags(ob):
    A.use('12 • Inlaid cheek marks','head')
    A.palette({'Vermilion':'b05e50 skin'})
    bpy.context.view_layer.update()
    surface=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    for side in (-1.,1.):
        def samples(n,r):return np.r_[-1.,-1.+r*.48,np.linspace(-1.+r,1.-r,n),1.-.48*r,1.]
        u,v=np.meshgrid(samples(8,.112),samples(12,.08))
        angle=.789+(u*9.55+v*6.4)/90.
        xx=side*np.sin(angle);dd=np.cos(angle)
        y=43.6+v*14.1-u*4.68
        rows=[]
        for a,b,c in zip(xx.flat,dd.flat,y.flat):
            ok,hit,normal,index=surface.ray_cast(Vector(cold((a*230,b*230,854-c))),Vector((-a,b,0)))
            if not ok:raise RuntimeError('Missing cheek')
            rows.append((hit.x*1e3+.455*a,-hit.y*1e3+.455*b,hit.z*1e3))
        q=np.array(rows).reshape(*y.shape,3)
        edge=np.minimum((1.-abs(u))*9.55,(1.-abs(v))*14.1)
        col=mix(rgb('6b3531'),rgb('b36553'),smooth(.38,.85,edge))
        col*=(.98-.085*v+.064*cc(u*1.5,1.))[:,:,None]
        o=grid("Cheek  /  fired clay",q,'Vermilion',1,col,0,closed=False,hint=[side,1,0])
        o['channel']=54

def keep(o,g,mats):
    part=int(o.get('finish',0));i=int(o.get('index',-1))
    name=o.get('source_name',o.name)
    o['layer']='head'
    o['line']=.49 if g!=10 and len(o.data.vertices)>262 else .16
    if g==10:o['line']=0.
    o['outline']='1b1825' if g>=9 else ('392221' if g>=6 else '935535')
    p=positions(o);x,d,z=p.T
    if g==4:
        x-=np.sign(x)*smooth(103.,86.,abs(x))*4.81
        z+=1.5
        d+=2.85
        x-=np.sign(x)*smooth(103.,115.,abs(x))*1.36
    if g==6:
        d-=smooth(909,850,z)*smooth(106,47,abs(x))*6.07
        # Stagger the quiet inner tufts, freeing the eyebrow without baring the forehead.
        if i in (50,51,52,53,54):
            a=smooth(909,848,z)
            x+=a*{50:1.45,51:-1.95,52:3.5,53:4.46,54:-2.75}[i]
            z+=a*{50:4.3,51:3.4,52:3.3,53:-1.36,54:1.34}[i]
        x+=np.sign(x)*smooth(60,89,abs(x))*smooth(909,845,z)*2.32
    if g==7:
        z-=smooth(851.,781.,z)*4.31*smooth(-12.,-88.,d)
        d+=smooth(897.,801.,z)*smooth(-42.,-117.,d)*7.55
    o.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel());o.data.update()
    cat=(g,part)
    if cat not in mats:
        blend=.22;ink=.129;gloss=.395;tone=(1.,1.,1.04);pic=None
        if g in (6,7):blend=.33;ink=.095;gloss=.119;tone=(1.22,1.15,1.125)
        if g==4:blend=.42;ink=.065;gloss=.049;tone=(1.23,1.22,1.16)
        if g==10:
            pic=[node.image for node in o.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE'][0]
            blend=.94;ink=.05
        mats[cat]=mat('Expedition  /  '+str(g)+' '+str(part),None,blend,ink,gloss,pic,tone)
    o.data.materials[0]=mats[cat]
def temple():
    A.use('08 • Side locks','head')
    A.palette({'Chestnut':'50372c hair','Cacao':'402b25 hair'})
    for b in [-1,1]:
        paths=[[(76.,54.,913.,5.,3.),(86.,62.,896.,8.3,6.6),(92.,58.,878.,9.2,5.6),(97.4,54.,866.,6.7,4.52),
                (105.71,47.,858.3,3.69,2.71),(114.3,40.,856.9,.19,.19)],
               [(72.,59.,898.,5.,5.),(79.,67.,875.,7.11,5.73),(80.,67.,859.,6.77,4.1),
                (83.,62.,843.,3.79,3.11),(88.7,57.,836.,.21,.21)],
               [(84.,-30.,887.,7.,5.),(98.,-29.,860.,7.7,6.71),(98.,-33.,838.,8.77,6.1),
                (101.,-41.,825.,6.322,4.76),(107.,-47.5,819.,1.96,1.94),(110.7,-50.,818.,.154,.154)]]
        for i,path in enumerate(paths):
            rows=np.array(path)
            rows[:,0]*=b
            rows[:,2]+=smooth(898,854,rows[:,2])*(2.41 if b<0 else -1.82)
            def groove(p,t,k):
                w=np.cos(4*t+.63)
                k*=1.+np.sin(3*t)*.093+np.cos(5*t)*.083
                k*=1.-.217*smooth(.92,.985,w)
                k*=1.-.276*smooth(874.,907.,p[...,2])
            o=tube('Temple  /  small separated lock',rows,'Chestnut' if i<2 else 'Cacao',
                face=(.72*b,.84 if i<2 else -.81,0.),s=3,k=14,sub=1,ink=.23,fn=groove)
            o['outline']='372224'
            me=o.data;uv=me.uv_layers.new(name='Brush')
            for loop in me.loops:
                j=loop.vertex_index
                uv.data[loop.index].uv=(float(j%14)/14.,float(j//14)/((len(rows)-1)*3))
def make(args):
    prev=root/'Baselines/Caravan02-Heads/Reg/Reg.blend'
    if not prev.is_file():prev=root/'Art/Caravan/Reg.blend'
    bpy.ops.wm.open_mainfile(filepath=str(prev),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;mats={}
    A.root=bpy.data.collections.new("Reg    /    Expedition")
    for o in list(scene.objects):
        g=o.users_collection[0].name[:2] if o.users_collection else ''
        if o.type!='MESH' or g not in ('04','06','07','09','10'):
            bpy.data.objects.remove(o,do_unlink=True)
        else:keep(o,int(g),mats)
    ob=features()
    for o in list(A.root.all_objects):
        if o.type=='MESH' and o.users_collection[0].name[:2] in ('01','02','03'):S.update(o,planes)
    for c in list(scene.collection.children):scene.collection.children.unlink(c)
    scene.collection.children.link(A.root)
    cheek_tags(ob)
    temple()
    if 'bust' not in args:
        import Traveller
        Traveller.make(args)
    return scene
