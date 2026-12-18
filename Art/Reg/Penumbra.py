"""Lighting distances of the individual Reg face, stored in mm as raw RGBA8.
Calculated from the saved .blend geometry. No colour values or baked lighting.
"""
from Bench import *
N=512
S=320.
PX=S/N
X=(np.arange(N,dtype='f')+.5)*PX-S*.5
Y=(np.arange(N,dtype='f')+.5)*PX+65.
x=X[None,:];y=Y[:,None]
def soften(v,r=4):
    kernel=np.hanning(r*2+3)[1:-1]
    return np.convolve(np.pad(v,r,mode='edge'),kernel/kernel.sum(),mode='valid')
def distance(u,v,h):
    # Signed Euclidean distance to a monotonic edge. h(v) is its position in u.
    du=(u[:,None]-h[None,:]).astype('f')**2
    dv=(v[:,None]-v[None,:]).astype('f')**2
    field=np.stack([np.sqrt(np.min(du+row,axis=1)) for row in dv])
    return field*np.sign(u[None,:]-h[:,None])
def profile(offsets):
    anchor=[65.,119.,163.,180.,204.,214.,229.,244.,257.,270.,277.,281.,284.,290.,
            299.,309.,317.,327.,336.,344.,352.,361.,369.,385.]
    return .5+distance(X,Y,soften(np.interp(Y,anchor,offsets),7))/288.
def shadow(parts):
    # Project the real cut of the locks into face space. Sideburns hidden by
    # the ear do not cast a stripe across the cheek.
    lim=np.interp(np.abs(X),[0.,46.,78.,106.,125.,156.],[148.,148.,164.,181.,208.,218.])
    for item in parts:
        if item['group']!=HAIR:continue
        points=item['p']
        if points[:,2].max()<56.:continue
        idx=triangles(item['f'])
        line=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]])
        p,q=points[line[:,0]],points[line[:,1]]
        use=((p[:,2]+q[:,2])>112.) & ((p[:,1]+q[:,1])>264.)
        p,q=p[use],q[use]
        # Subdivide a projected edge just enough that all x cells are represented.
        length=np.ceil(abs(p[:,0]-q[:,0])/(.5*PX)).astype(int)+1
        i=np.arange(len(p)).repeat(length)
        t=(np.arange(len(i))-np.repeat(np.cumsum(length)-length,length)+.5)/length[i]
        u=p[i,:2]+t[:,None]*(q[i,:2]-p[i,:2])
        j=np.floor((u[:,0]+S*.5)/PX).astype(int)
        np.maximum.at(lim,np.clip(j,0,N-1),u[:,1])
    lim=soften(lim,4)
    return .5-distance(Y,X,lim).T/52.
def accents():
    # Small occlusion at the nose and under the closed mouth. No blush.
    return .73*np.exp(-np.square(x/5.7)-np.square((y-284.46)/3.1))+ \
           .32*np.exp(-np.square(x/18.7)-np.square((y-332.81)/3.1))
def tint(parts,stage):
    front=profile([-131,-123,-108,-103,-99,-96,-92,-86,-87,-94,-94,-90,
        -86,-88,-94,-92,-88,-79,-71,-64,-48,-26,-13,-13])
    side=profile([-36,-28,-20,-18,-12,-8,-6,-5,-8,-8,-11,-14,
        -14,-7,-5,-8,-11,-9,-7,-4,-2,1,2,3])
    channels=np.stack((front,side,shadow(parts),accents()),axis=-1)
    assert channels.shape==(N,N,4) and np.isfinite(channels).all()
    target=OUT.parent/'Fringe.tint'
    payload=np.rint(np.clip(channels*255.,0.,255.)).astype('u1').tobytes()
    if not target.is_file() or target.read_bytes()!=payload:
        tmp=stage/'Fringe.tint'
        tmp.write_bytes(payload);tmp.replace(target)
    return dict(size=N,pixel_mm=PX,sha256=hashlib.sha256(payload).hexdigest())
