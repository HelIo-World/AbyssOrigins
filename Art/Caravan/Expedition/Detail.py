"""Small details sit on their own host surface. No projections from reference meshes."""
from Cut import *
from mathutils.bvhtree import BVHTree
def patch(a):
    return np.r_[a[0],a[1],a[2]]
def wrap(b,gs):
    A.use('28 • Gloved hands','hand'+str(b))
    recv=[]
    for o in list(A.root.all_objects):
        if o.type!='MESH':continue
        if o.name.startswith(('Glove • palm','Glove • cuff guard')) and o['layer'].endswith(str(b)):
            recv.append(BVHTree.FromObject(o,gs))
    N=norm([b*.821,.56,.23])
    X=norm([b*.56,-.821,0])
    Y=norm([-b*.244,-.268,1])
    base=np.array([b*149,41.,461])
    def surf(x,y,t):
        p=base+x*X+y*Y
        trace=[tree.ray_cast(Vector(cold(p+N*100)),Vector(cold(-N)*1000),.18) for tree in recv]
        hit=[v[3] for v in trace if v[0] is not None]
        if not hit:return p+N*(t+17)
        return p+N*(100-1000*min(hit)+t)
    for i in [0,1]:
        A.zone=('hand' if not i else 'glove')+str(b)
        W,H,Y0=(17.2,15.2,-19.1) if i==0 else (14.65,19.05,23.25)
        def frame(z,pad,r,dr=0):
            w=W+pad;h=H+pad
            corners=rounded(w,h,min(6.,h*.55),5)
            more=[]
            for k,(u,v) in enumerate(corners):
                more.append([u,v])
                if k%5==4:
                    nxt=corners[(k+1)%len(corners)]
                    more.extend(np.linspace((u,v),nxt,6)[1:-1])
            more=np.array(more)*r
            u=more[:,0]*(1.+(.089 if i else -.073)*more[:,1]/H)
            v=more[:,1]
            return np.array([surf(x,y+Y0,z+dr*(1-(x/w)**2)) for x,y in zip(u,v)])
        for name,offset,shape,c in [
          ('binding',.3,[(-2.6,.97),(-.32,1),(1.8,1.01),(3.2,.93),(3.4,.78),(3.5,.58),(3.6,.39),(3.7,.2),(3.6,.04)],'cuff'),
          ('insert',-2.8,[(2.25,.99),(3.28,1),(4.18,.978),(4.93,.88),(5.,.69),(5,.52),(5,.35),(5.,.18),(5.,.03)],'oxblood')]:
            q=np.array([frame(z,offset,r,.29 if r<1 else 0) for z,r in shape])
            grid('Glove • '+name,q,c,1,1.,.245,caps=True,hint=True)
        stitch('Glove • panel stitch',frame(3.48,-1.32,1),'tea dark',step=4.2,ratio=.51,r=.305,loop=True,face=N,s=1)
        if i:
            path=np.array([surf(-9.8,t,5.39) for t in np.linspace(12,37,15)])
            stitch('Glove • inset',path,'piping',step=4.1,r=.34,s=1,face=N)
def shape_body():
    for ob in list(A.root.all_objects):
        if ob.type!='MESH' or not ob.get('layer'):continue
        n=ob.name;p=positions(ob)
        x,d,z=p.T
        g=ob.users_collection[0].name[:2]
        if g=='20':
            s=smooth(723,753,z)*smooth(786,751,z)
            x*=1.0-.063*s;d-=1.41*s
        if g=='24' and 'Linen' in n:
            # pale linen panel between the two guard bands
            ob.data.materials[0]=A.colors['bone'][0]
            tint(ob,(np.ones(len(p))[:,None]*rgb('edd2ad'))*(.73+.23*np.cos((z-387)*.09))[:,None])
        if g=='24' and 'Gaiter' in n:
            s=np.sign(x.mean())
            # Stretch the stocking smoothly above the ankle roll.
            x+=s*.84*smooth(350,285,z);d+=1.4*smooth(353,290,z)
        if n.startswith('Coat • shoulder stay'):
            d-=7.3;z-=9.6
        if n.startswith('Hem •'):
            d+=5.77
            x+=np.sign(x)*9.48
            z+=1.24
        if n.startswith('Belt • fob') or n.startswith('Belt • hanging') or n.startswith('Belt • eyelet') or n.startswith('Belt • grommet'):
            d+=1.15*smooth(477,486,z)
        if n.startswith('Pouch'):
            d+=1.28*smooth(459,493,z)
            z+=3.8
        if n.startswith('Pocket'):
            d-=1.3;z+=1.56
        if n.startswith('Boot • rubber toe'):
            tint(ob,np.tile(rgb('3e3431'),(len(p),1))*(.84+.17*smooth(34,70,z))[:,None])
        if n.startswith('Bib •'):
            z-=(4.*smooth(660.,685,z));d-=3.0
        if g=='32':
            d-=5.15
        if n.startswith('Braces'):
            # Align the storm straps to both pins, without crossing the placket.
            d+=1.7*smooth(593,543,z)
        if g not in ('20','24','25','30','31','32','33','34','35'):continue
        ob.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel());ob.data.update()
def ribbons():
    A.use('25 • Field jacket','coat')
    from Field import shell
    def line(u,v,pad,b):
        p=shell(np.array(u),np.array(v),pad);p[...,0]*=b
        return p
    vp=np.linspace(1.,6.97,33)
    for b in (-1,1):
        # Extra seams at the back yoke and side waist panels.
        for u in [.29,.805]:
            p=line(u,vp,.64,b)
            cord('Coat • side seam',p,.73,'fold',face=(0,b,0),s=1)
            stitch('Coat • top thread',line(u+.018,vp,.56,b),'khaki',s=1,face=[b*.46,.66 if u<.5 else -.78,0])
        left=line(.064,vp,.70,b)
        cord('Coat • foredart',left,.56,'fold',s=1)
        p=line(.093,vp,.92,b)
        stitch('Coat • foredart stitch',p,'khaki',s=1)
    cord('Coat • back seam',shell(np.full(len(vp),1.),vp,1.),.86,'fold',s=1)
def trim():
    # The collar top wraps over rather than through the seam of the shoulder.
    for ob in list(A.root.all_objects):
        if ob.type!='MESH':continue
        name=ob.name
        if name.startswith('Collar •'):
            p=positions(ob);x,d,z=p.T
            a=smooth(754,720,z)*smooth(685,720,z)*smooth(25,54,abs(x))
            x*=1.0+.054*a;z+=a*6.4;d+=a*1.65
            ob.data.vertices.foreach_set('co',np.ascontiguousarray(cold(p),'f').ravel());ob.data.update()
def threads():
    for o in list(A.root.all_objects):
        n=o.name
        if o.type!='MESH' or not n.startswith(('Knee • rolled bell','Thigh • narrow stay','Glove • turned edge','Boot • counter','Glove • digit')):continue
        p=positions(o);b=1 if p[:,0].mean()>0 else -1
        A.use(o.users_collection[0].name,o['layer'])
        if n.startswith(('Knee • rolled bell','Thigh • narrow stay')):
            q=p.reshape(-1,48,3)
            for k in ([3,4] if n.startswith('Knee') else [2]):
                p1=q[k].copy()
                p1[:,:2]=(p1[:,:2]-p1[:,:2].mean(0))*1.002+p1[:,:2].mean(0)
                stitch('Gaiter • eye thread',p1,'tea dark',step=5.,s=1,r=.49,face=(0,0,1),loop=True)
        elif n.startswith('Glove • turned edge'):
            q=p.reshape(-1,22,3)
            stitch('Glove • cuff running stitch',q[3],'tea dark',s=1,r=.38,face=(0,0,1),loop=True)
        elif 'digit' in n:
            q=p.reshape(-1,10,3)
            line=.48*q[2]+.52*q[3]
            line=line.mean(0)+.956*(line-line.mean(0))
            cord('Glove • crease',line,.38,'earth',s=1,k=5,loop=True,face=(0,0,1))
def finish():
    shape_body()
    trim();threads()
    bpy.context.view_layer.update()
    gs=bpy.context.evaluated_depsgraph_get()
    for b in (-1,1):wrap(b,gs)
