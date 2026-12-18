"""Sculpted fine sections for the two expedition hairstyles.
All new head paths use x, drop from eye line, depth in the rest head (mm).
Tie strands inherit the moving groups of the adjacent ponytail by row.
"""
from Cut import *
import Orbit

def suffix(o):
    return int(o.name[-3:]) if o.name[-4:-3]=='.' and o.name[-3:].isdigit() else 0

def channel(o,strips,kind,seed,front=False):
    # U follows the width of a lock, wrapping back over its underside
    # without a UV seam. V is root-to-tip arc length, not world height.
    width=strips.shape[1]
    c=strips.mean(1)
    z=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    t=z/max(.01,z[-1])
    if front:u=np.array([.005,.064,.209,.413,.626,.776,.934,.995,.844,.50,.136])
    else:u=.5+.486*np.sin((np.arange(width)+.04)*pi*2/width)
    uv=cols(u[None,:]+2*(seed%8),2*kind+t[:,None]).reshape(-1,2)
    mesh=o.data
    attr=mesh.uv_layers.get('Brush') or mesh.uv_layers.new(name='Brush')
    idx=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',idx)
    attr.data.foreach_set('uv',np.ascontiguousarray(uv[idx],'f').ravel())
    o['comb']=kind
    mesh.update()

def reshape(o,j):
    n=o.name
    if n.startswith(('Parting • crown','Woven tie','Part / filament')):return
    front=' / ' in n and not boy
    k=11 if front else 9 if n.startswith('Parted • wisp') else 12 if n.startswith('Nape • flyaway') else 14
    if len(o.data.vertices)%k:raise ValueError(n)
    p=Orbit.read(o.data.vertices).reshape(-1,k,3)
    original=p.copy()
    u=np.linspace(0,1,len(p))[:,None]
    group=int(o.users_collection[0].name[:2])
    number=suffix(o)
    typ=2 if o.get('layer')=='hair' else 1 if group==6 else 3
    if boy and n.startswith('Fringe •'):
        steer=[(-2,1),(-2,-2),(-.3,2),(1.5,.4),(-3.1,-1),(-3.1,-.7),(-14.22,-4.17),(-4.4,2.6),(-1.76,-.82)][number]
        p[:,:,0]+=steer[0]*smooth(.74,1.0,u)
        p[:,:,1]+=steer[1]*smooth(.77,1.0,u)
        if number==6:
            p[:,:,0]+=9.86*smooth(.53,.812,u)*(1.-smooth(.84,1.,u))
            p[:,:,2]+=1.31*smooth(.66,.85,u)-4.39*smooth(.856,1.,u)
        if number==8:p[:,:,1]-=3.75*smooth(.69,1.,u)
    if boy and n=='Parted • wisp':
        p[:,:,0]+=(4.38*smooth(.15,.61,u)-7.28*smooth(.613,1.,u))
        p[:,:,1]-=3.94*smooth(.59,1.,u)
    if n=='Fringe / east':
        p[:,:,1]-=5.7*smooth(.68,1.,u)
        p[:,:,0]+=3.3*smooth(.65,1.,u)
    if boy and n.startswith('Nape • first cut'):
        p[:,:,0]+=(1.81+2.16*math.cos(number*2.76))*smooth(.713,1.,u)
        p[:,:,1]+=3.0*math.sin(number*2.37)*smooth(.7,1.,u)
    if front and n.startswith('Part / flyaway'):
        p[:,:,0]+=(-1.71 if number else 2.8)*smooth(.51,1.,u)
        p[:,:,1]+=(-2.5 if number else 1.2)*smooth(.71,1.,u)
    if typ==2:
        sign=1. if number<5 else -1.
        s=number%5
        p[:,:,0]+=sign*([-5.2,6.1,-.5,-8.3,9.3][s]*smooth(.704,1.,u)+2.06*math.cos(3.54*number)*np.sin(pi*u)**2)
        p[:,:,2]+=[-4.,6.,1.,-7.,3.][s]*smooth(.65,1.,u)
        p[:,:,1]+=[2.,-5.,.5,-.74,-1.4][s]*smooth(.80,1.,u)
    # Existing sections include a free-hair key. A change to the mesh
    # alone is discarded when Blender evaluates its Basis on reload.
    delta=(p-original).reshape(-1,3)
    if o.data.shape_keys:
        for block in o.data.shape_keys.key_blocks:
            Orbit.write(block.data,Orbit.read(block.data)+delta)
    Orbit.write(o.data.vertices,p.reshape(-1,3))
    channel(o,p,typ,5*j+1,front)

def weights(o,src,rows,k):
    for group in src.vertex_groups:o.vertex_groups.new(name=group.name)
    if len(src.vertex_groups)==1:
        o.vertex_groups[0].add(list(range(len(o.data.vertices))),1.,'REPLACE')
    else:
        co=Orbit.read(src.data.vertices).reshape(-1,14,3)
        blend=np.zeros((len(co)*14,len(src.vertex_groups)))
        for v in src.data.vertices:
            for group in v.groups:blend[v.index,group.group]=group.weight
        blend=blend.reshape(len(co),14,-1).mean(1)
        for j in range(blend.shape[1]):
            for index,w in enumerate(np.interp(rows,co[:,:,1].mean(1),blend[:,j])):
                if w>1.e-6:o.vertex_groups[j].add(list(range(k*index,k*(index+1))),float(w),'REPLACE')
    mod=o.modifiers.new('Performance','ARMATURE')
    mod.object=next(m.object for m in src.modifiers if m.type=='ARMATURE')
def section(src,name,records,shade,seed,face=(0,0,1),tail=False,light=False):
    # A curved lens section with a crown and a short bevel on either edge.
    # New locks sit inside the parent mass at their roots and separate
    # towards the tips. The fine pieces remain individually editable.
    k=8
    curve=sample(records,3 if not tail else 4)
    c=curve[:,:3]
    r=curve[:,3:].clip(.047,14)
    wide,deep,tan=axes(c,face)
    angle=2*pi*np.arange(k)/k
    pos=c[:,None]+r[:,None]*(wide[:,None]*np.sin(angle)[None,:,None]+deep[:,None]*(.37 if not tail else .54)*np.cos(angle)[None,:,None])
    fs=[]
    for j in range(len(pos)-1):
        for i in range(k):
            a=j*k+i;b=j*k+(i+1)%k
            fs.append((a,b,b+k,a+k))
    fs.extend([tuple(range(k-1,-1,-1)),tuple(range((len(pos)-1)*k,len(pos)*k))])
    co=(pos.reshape(-1,3)-[0,Orbit.C,0])[:,[0,2,1]]*[.001,-.001,-.001]
    a,b,c0=[co[np.asarray([f[ix] for f in fs[:-2]])] for ix in range(3)]
    radial=co.reshape(-1,k,3)
    if np.sum(np.cross(b-a,c0-a)*(radial-radial.mean(1,keepdims=True))[:-1].reshape(-1,3))<0:fs=[f[::-1] for f in fs]
    m=bpy.data.meshes.new(name)
    m.from_pydata(co.tolist(),[],fs)
    m.update();m.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
    o=bpy.data.objects.new(name,m)
    src.users_collection[0].objects.link(o)
    o.matrix_world=src.matrix_world.copy()
    o['layer']=src['layer'];o['line']=.086 if light else .21
    o['channel']=46 if boy else 45
    o['reed']=True;o['inset_fiber']=light
    o.data.materials.append(mat)
    v=np.linspace(0,1,len(pos))[:,None]
    tone=(.78+.26*smooth(.018,.47,v)-.09*smooth(.72,1.,v))*(.91+.09*np.cos(angle)[None,:])
    tint(o,np.clip(rgb(shade)*tone[...,None],0,1))
    channel(o,pos,5 if tail else 4,seed)
    weights(o,src,curve[:,1],k)

def gold():
    fringe=bpy.data.objects['Fringe / east']
    def add(label,path,color,idx,axis=(0,0,1),fine=False):
        section(fringe,'Wheat  /  '+label,path,color,idx,axis,light=fine)
    # One central lock bows away from the forehead, with a narrow countercurve
    # above the inner end of each brow. Leave the lenses and the pupils clear.
    add('part',[(1,-84,96,5.8),(-3,-65,111,4.82),(-5,-48,118.2,3.05),(-4.3,-34,118,1.51),(-1.6,-23,115,.055)],'f8df85',2)
    add('crossing',[(-9,-70,110,2.8),(-10,-55,117,2.61),(-12.4,-42,119,1.87),(-16,-31,117,.82),(-17.6,-21,114,.055)],'f5d06f',1,fine=True)
    add('left vein',[(-21,-72,111,3.56),(-25,-58,122,3.31),(-32.6,-45,123,2.39),(-35,-35,119,1.26),(-35,-27,114,.063)],'ffe68c',3)
    add('right vein',[(14,-70,104,2.8),(18,-58,117,2.64),(25,-48,121.6,1.73),(30,-38,120,.98),(33.8,-25,115,.064)],'fbe287',6,fine=True)
    add('cross sweep',[(23,-73,103,3.32),(33,-59,117,5.9),(45,-49,118,3.73),(61,-42,111,2.01),(75,-39,102,.06)],'ffe58d',1)
    add('flare',[(44,-63,94,4.7),(58,-53,106,6.14),(72,-44,101,4.23),(87,-40,90,2.93),(102,-43,77,.056)],'f9db7c',4,(.45,0,.89))
    add('edge',[(55,-61,91,4.19),(68,-45,101,4.46),(81,-34,91,2.54),(90,-31,83,1.24),(98,-32,73,.058)],'ffea96',3,(.5,0,.85),True)
    for s in (-1,1):
        def mirrored(path):return [(s*x,y,d,w) for x,y,d,w in path]
        add('temple',mirrored([(42,-77,74,3.2),(61,-46,110,4.25),(69,-33,104,3.5),(74,-20,98,2.11),(74,-8+(s*2),93,.05)]),'f9da7c',4+s,(s*.42,0,.90))
        add('temple split',mirrored([(53,-67,82,2.08),(72,-37,98,3.46),(78,-26,91,2.32),(80,-19,86,1.13),(81,-9,81,.05)]),'ffeb9f',2+s,(s*.49,0,.866),True)
        add('soft loop',mirrored([(77,-41,60,3),(89,-27,62,3.3),(95,-9,57,2.48),(93,9,56,1.25),(91,21,55,.064)]),'f3d67b',6+s,(s*.8,0,.51))
    # Spare, slightly bowed drops interwoven with the five main bunches.
    for i,(no,shift,radius,pigment) in enumerate([(2,1.,2.34,'ffe284'),(0,-1.1,1.46,'edcb69'),(4,1.36,1.12,'ffeaa6'),(7,1.,2.23,'ffe387'),(5,-.94,1.27,'efcd72'),(9,1.27,1.04,'fff0aa')]):
        src=bpy.data.objects['Silk • long fall'+('.%03d'%no if no else '')]
        c=Orbit.read(src.data.vertices).reshape(-1,14,3).mean(1)
        side=1 if no<5 else -1
        rows=c[np.arange(0,37,4)]
        u=np.linspace(0,1,len(rows));f=smooth(.029,.36,u)
        rows[:,0]+=side*shift*f*(6.51+5.75*np.sin(1.41*pi*u+i*.43)+2.5*smooth(.86,1.,u))
        rows[:,1]+=(-8.6+2.3*i)*smooth(.78,1.,u)
        rows[:,2]+=f*(5.11*np.sin(pi*u+i)-2.31)
        w=np.array([.45,.76,.95,1.,.91,.78,.65,.47,.24,.018])*radius
        section(src,'Wheat  /  loose end',np.c_[rows,w],pigment,3*i+1,(0,0,-1),True,radius<1.5)

def chestnut():
    fringe=bpy.data.objects['Fringe • burnished.006']
    def add(label,path,pigment,idx,axis=(0,0,1),fine=False):
        section(fringe,'Walnut  /  '+label,path,pigment,idx,axis,light=fine)
    # The centre falls diagonally between the brows. The clustered tips are
    # separated at unequal heights, with the roots disappearing under the rim.
    add('swept fringe',[(10,-72,109,4.9),(11,-49,123,8.8),(6,-31,131,7.66),(-2.1,-16,127,4.32),(-12.1,-5.2,114.31,.061)],'604139',3)
    add('fine part',[(9,-59,120,3.0),(4,-38,134,3.4),(-4,-24,132,2.43),(-9,-14,126,1.51),(-12,-8.3,118,.07)],'684941',2,fine=True)
    add('inner return',[(-13,-61,111,2.7),(-16,-42,121,6.6),(-21,-28,123,4.74),(-24,-19,116,1.56),(-25,-15.1,108,.04)],'543931',1)
    add('short division',[(26,-61,108,2.46),(23,-42,123,4.2),(20,-30,126,3.81),(15,-19,125,1.83),(8,-10,120,.061)],'5e4138',4)
    add('underside',[(29,-52,98,4.3),(24,-40,110,4.7),(19,-28,112,2.29),(16,-14,110,.05)],'48312e',7)
    for s in (-1,1):
        def mirror(p):return [(x*s,y,d,r) for x,y,d,r in p]
        add('in front of ear',mirror([(53,-62,81,4.9),(60,-43,99,6.61),(69,-29,98,5.6),(71,-17,95,4.5),(70,-4-1.2*s,90,.061)]),'604339',4+s,(s*.48,0,.88))
        add('at the ear',mirror([(72,-45,70,2.24),(78,-28,87,4.1),(82,-13,85,2.41),(86,-6,78,1.61),(89,1,72,.051)]),'60443a',3+s,(s*.57,0,.82),True)
        add('flipped tip',mirror([(78,-30,52,4.7),(91,-21,66,6.11),(97,-10,59,4.9),(105,-5,50,2.65),(112,-6,43,.051)]),'503531',2+s,(s*.87,0,.48))
        add('temple return',mirror([(88,-21,36,3.92),(96,-3,47,5.3),(96,11,43,4.1),(91,21,45,1.57),(91,27,42,.062)]),'553a32',6+s,(s*.86,0,.5))
        add('nape tips',mirror([(81,5,-55,4.45),(90,21,-62,5.3),(91,41,-57,3.1),(96,51,-52,1.67),(104,54,-48,.06)]),'51362e',4+s,(s*.92,0,-.39))
    for i,(no,flip) in enumerate([(1,1),(3,-1),(5,1),(7,-1),(9,1)]):
        base=bpy.data.objects['Nape • first cut.%03d'%no]
        a=Orbit.read(base.data.vertices).reshape(-1,14,3).mean(1)
        ids=np.rint(np.linspace(.57,1.,6)*(len(a)-1)).astype(int)
        rows=a[ids].copy()
        rows[:,0]+=flip*np.array([0.,.9,2.8,4.49,6.71,8.92])
        rows[:,2]-=[0.,4.,5.31,6.8,5.3,4.12]
        rows[:,1]-=np.array([0,0,0,1.41,4.,7.2])+1.7*math.sin(i*1.3)
        w=np.array([1.95,4.9,5.64,3.71,1.93,.06])
        section(base,'Walnut  /  short feather',np.c_[rows,w],'5c4138' if i%2 else '503831',i,(0,0,-1),light=True)

def comb(name):
    global boy,mat
    boy=name=='Reg'
    things=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.name.startswith('Outline') and
         o.get('layer') and int(o.users_collection[0].name[:2]) in (6,7,8)]
    start=len(bpy.data.objects)
    for j,o in enumerate(sorted(things,key=lambda ob:ob.name)):reshape(o,j)
    mat=next(o.active_material for o in things if o.name.startswith('Fringe • burnished' if boy else 'Parting • at hinge'))
    if boy:chestnut()
    else:gold()
    bpy.context.scene['revision']='Iris / cut and colour'
    print('locks',name,len(things),len(bpy.data.objects)-start,flush=True)
