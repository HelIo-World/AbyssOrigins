"""The wearer of the relic. Torso, collar and assembly.
All coordinates describe a clean young silhouette, with the same projected
head scale as the pilot. The arms have a solid pivot under the floating collar.
"""
from Cut import *
from Tailor import fit

def palette():
    A.palette({
        'Amber':'edbe88 skin','Clay':'ae5845 skin','Glaze':'da9464 skin','Cinnamon':'ad6340 skin',
        'Blueing':'34364c iron','Midnight':'292c41 enamel','Star':'636273 iron','Grey':'474556 iron',
        'Oxide':'211f2e nubuck','Chrome':'b4b2b5 iron','Tin':'97989f iron','Tungsten':'4b4e5b iron',
        'Slate':'565966 enamel','Shell':'a2aaa9 iron','Indigo':'424564 enamel',
        'Lead':'717a80 iron','Silver':'b6bdba iron','Fog':'848b8b iron','Suede':'4d4045 leather',
        'Coal':'26232b leather','Seam':'29272d nubuck','Shadow':'5d3026 nubuck',
        'Linen':'ecc88c linen','Dull gold':'b47f50 brass','Burnish':'d7ab73 brass',
        'Copper':'9e6150 brass','Russet':'8a5340 leather','Carmine':'7f3d32 leather',
        'Red':'b74d3c cotton','Umber':'6a312b cotton','Ribbon':'a85e47 nubuck',
        'Bone':'d6a981 linen','Thread':'ffe5b1 linen',
        'Iris':'7577bf glass','Ice':'bcdbff light','Violet':'4f4a80 glass',
        'Field':'849380 cotton','Grey-green':'a0b198 cotton','Moraine':'4b584a cotton',
        'Grape':'99879f cotton','Fennel':'b4c7b4 cotton','Reed':'566150 cotton',
        'Plum':'504767 cotton','Berry':'6c516c enamel','Vetch':'a0879a linen',
        'Peat':'675648 leather','Black tea':'483635 leather','Ash':'827e75 leather',
        'Cream':'aea692 linen','Button':'ac7861 brass','Pewter':'948a82 iron','Verdigris':'6b7269 nubuck',
    })

def ringmap(theta,radius,z):
    # The cut a little off centre continues across both bevels.
    t=np.asarray(theta)
    notch=np.exp(-((np.sin(t-.095))/.148)**4)*smooth(.61,.98,np.cos(t))*smooth(-2,13,z)
    return cols(np.sin(t)*radius,np.cos(t)*radius*.917-5.,
        z+716.+np.sin(t)*2.-np.cos(t)*3.9-3.8*notch)
def gorget():
    A.use('22 • Ridged gorget','ring')
    profile=np.array([(77.,12.,.69),(77.,14.,.78),(77.6,15.31,.96),(79.4,16.45,1.06),(80.,16.48,1.1),
        (86.9,16.,1.04),(88.,15.65,1.15),(89.,15.37,1.03),(98.,7.7,1.),
        (99.4,6.21,1.15),(99.85,4.8,.89),(99.77,2.81,.85),(97.14,-10.85,.85),
        (96.31,-12.7,.92),(95.,-13.52,.92),(91.,-15.75,.84),(88.7,-16.14,.70),
        (81.,-16.,.63),(78.,-15.4,.52),(77.,-13.6,.61),(77.,-9.,.58)])
    def around(a,v):
        r,z,sh=np.moveaxis(fit(profile,v),-1,0)
        return ringmap(a,r,z),sh
    U,V=np.meshgrid(np.arange(104)*2*pi/104,np.arange(len(profile)))
    q,sh=around(U,V)
    # closed hoop with a rectangular hard bevel
    grid('Collar  /  graphite steel',q,'Blueing',1,sh,.61,loop=True,flip=True)
    for angle in [.219,1.94,4.26]:
        def seam(shift,thick,color):
            a=np.r_[0.,1.,np.arange(2,17.,.32),17,18,19,20]
            q,h=around(angle+np.interp(a,[0,7,9.7,20],[.053,.046,0.,-.016])+shift,a)
            cord('Mitre  /  joint',q,thick,color,face=[1,0,0],s=1)
        seam(0,.637,'Oxide');seam(.009,.27,'Star')
    t=.638;d=np.array([sin(t),cos(t),0.]);u=np.array([cos(t),-sin(t),0.]);v=np.array([-.048,-.074,.997])
    centre=ringmap(t,104,-13.)
    ring=rounded(25.6,18.81,3.31,5)
    points=centre+np.outer(ring[:,0],u)+np.outer(ring[:,1],v)
    # custom mitred cross section, with firm edges and a softer worn ridge
    tang=np.roll(points,-1,0)-np.roll(points,1,0);a=norm(np.cross(tang,d))
    corner=rounded(4.62,4.93,1.68,4)
    p=points[:,None]+corner[None,:,0:1]*a[:,None]+corner[None,:,1:]*d
    tone=.87+.18*smooth(-4.,4.,corner[None,:,1])+.13*smooth(1.,4.,corner[None,:,0])
    grid('Floating bail  /  loop',p,'Grey',1,tone,.538,loop=True,hint=True)
    bar=centre+v*18.81-d*1.77
    tablet('Floating bail  /  keeper',bar,(u,v,d),(18.5,5.64,7.51),2.04,'Blueing',.38,1)
    for side in [-1,1]:
        tablet('Floating bail  /  hinge lip',bar+side*u*15,(u,v,d),(1.45,5.85,7.77),.91,'Star',.19)
def torso():
    A.use('20 • Body','torso')
    raw=np.array([
        (469,54,45,-6,0,.73),(509,55,46.5,-3,0,.78),(528,53,46.8,-2,0,.89),
        (545,51.4,46,-2.5,0,1.),(566.,51.6,45.5,-3,0,1.026),(587,52.8,45,-3.5,0,1.),
        (609,54.3,44.5,-3.8,0,1.),(629,56.8,45.7,-4.3,0,1.),
        (650,60.,46.7,-4.6,0,1.),(677,64.7,46.875,-5.2,0,.973),
        (687,65.68,44.2,-6.,0,.932),(696,56.2,41.,-6.,0,.876),
        (702,43.,35.58,-5.,0,.893),(707,33.6,31.7,-4.,0,.85),(714,28.1,29.91,-4.,0,.803),
        (728,26.4,27.7,-3.,0,.921),(747,25.7,27.23,0.,0,.987),
        (762,26.8,29.39,3.58,0,.883),(781,31.1,32.3,4.95,0,.724),(806,35.,36.,6.6,0,.81)])
    dense=sample(raw,4)
    def section(a,h,extra=0):
        a,z=np.broadcast_arrays(a,h)
        ri=np.interp(z,dense[:,0],np.arange(len(dense)))
        _,w,d,cy,cx,col=np.moveaxis(fit(dense,ri),-1,0)
        x=(w+extra)*np.sin(a)+cx
        y=(d+extra)*np.cos(a)+cy
        front=smooth(0.,.64,np.cos(a))
        side=np.abs(x)
        # gentle clavicle & rib transition, no adult abdominal definition
        stern=np.exp(-((z-678.-.39*side)/4.)**2-(side/32.)**3)
        stomach=np.exp(-((z-564.)/31.)**2-(x/33.)**2)
        point=np.exp(-((z-548.)/5.75)**2-(x/4.62)**2)
        y+=front*(stomach*1.12-1.28*stern-2.31*point)
        light=col*(.959+.048*np.cos(a)-.088*front*stern-.118*front*point)
        return cols(x,y,z),light
    a=np.r_[np.arange(-24,0)*pi/24.,-.055,0.,.055,np.arange(1,24)*pi/24.]
    z=np.unique(np.r_[dense[::2,0],541.,545.,548.,551.,555.])
    p,h=section(*np.meshgrid(a,z))
    o=grid('Neck to waist  /  summer',p,'Amber',1,h,.51,caps=True,hint=True)
    # a shallow amber depression and short lower light
    for h in [0.,1.]:
        path=[(-2.73,-1.53,.13),(-1.36,-2.65,.46),(.38,-2.91,.64),(2.3,-2.22,.38),(2.83,-1.22,.08)] if h else [
            (-3,-.45,.063),(-2.73,2.1,.441),(-1.83,3.26,.57),(.89,3.68,.59),(2.34,2.74,.65),(2.78,.81,.13)]
        q=[(*section(x/51.5,548+v,.68)[0],w) for x,v,w in path]
        tube('Umbilicus  /  short curve',q,'Cinnamon' if not h else 'Bone',ink=0)
    for side in [-1,1]:
        for j in range(2):
            u,v=np.meshgrid([-1,-.925,-.87,-.58,0.,.56,.87,.925,1.],[-1,-.91,-.82,-.46,0,.46,.82,.91,1])
            q,h=section(side*(.917+.246*u+.008*j+.004*v),
                633.-37.66*j+7.27*v+2.09*u+.8*(abs(u)+abs(v)-1.8).clip(0)*-v,.567)
            rim=1-smooth(.838,1.,np.maximum(abs(v),abs(u)))*.63
            grid("Rib  /  ochre panels",q,'Clay',1,rim*(.977+.088*v),0.,closed=False,hint=[side,1,0])
def make(args):
    palette()
    torso()
    gorget()
    if 'top' in args:return
    import Bellows
    Bellows.make()
    if 'shorts' in args:return
    import Foundry
    Foundry.make()
    if 'open' in args:return
    import Mantle
    Mantle.make()
