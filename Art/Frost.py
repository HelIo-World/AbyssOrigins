"""A second set of populations for upward, outward and hanging vegetation.
Sort by the actual material ID and sample deformed surfaces by area."""
from Geo import *
from Reach import binary,bvh,Vector
def scatter(writer,seeds):
    a,b=binary()
    tree=bvh(a,b)
    rng=np.random.default_rng(33748)
    vtx=a['position'][b]
    normal=a['normal'][b]
    edges=vtx[:,1:]-vtx[:,:1]
    area=.5*magnitude(np.cross(edges[:,0],edges[:,1]))
    k=a['paint'][b[:,0],2].astype(int)
    center=vtx.mean(1)
    x,y,z=center.T
    Y=normal.mean(1)[:,1]
    mask=(np.abs(x)<22)&(z>-14.)&(z<29.)&(y>-.130)&(y<19.)
    limits=json.loads((D/'Vale-sets.json').read_text())
    aabb=np.r_[0,[r[0] for r in limits]]
    gate=np.repeat([int(row[1][:2])==12 for row in limits],np.diff(aabb))
    # CreekBank hides this complete group in the travelling map. Keep
    # triangle ownership across visibility filtering, including the growth
    # tucked between limbs and clustered around sloping walls.
    outer=np.repeat([row[1]=='10 Distant reaches' for row in limits],np.diff(aabb))
    removed={}
    climber=gate&(k==38)
    main=mask&(k==32)
    ceiling=(y>4.3)&(y<17.6)&(abs(x)<18.)&(z>-10.)
    thick=main&(Y>-.312)
    line=(k==36)
    yellow=mask&(k==33)
    rocks=mask&(k==34)&(Y>-.191)
    # The first mask is intentionally independent of the view camera.
    stain=.372*field(x+z*.46,y,.83,6.54)+.241*field(x-.27*z,y,2.31,2.12)
    stain+=.33*field(x,z,.447,12.)+.23*field(y+z,x,1.42,13.)
    grain=.868+.132*np.sin(.872*x+1.64*z)+.26*field(x,z,.663,127)
    def population(name,weight,low,high,hanging=False,embed=.01):
        total=float(weight.sum())
        n=int(total)
        q=rng.choice(len(center),size=n,p=weight/total)
        t=rng.random((n,2))
        t[t.sum(1)>1]=1.-t[t.sum(1)>1]
        uvw=np.c_[1.-t.sum(1),t]
        p=np.einsum('ij,ijk->ik',uvw,vtx[q])
        N=norm(np.einsum('ij,ijk->ik',uvw,normal[q]))
        size=rng.uniform(low,high,n)*grain[q]
        color=rng.uniform(.698,1.117,n)+.24*stain[q]
        if name=='Cushion':
            cols=yellow[q]
            size[cols]*=.317
            color*=np.where(cols,.78,.843)
            size[rocks[q]]*=.583
            size[np.abs(p[:,0])>9.1]*=1.126
        if name=='Sedge':size[climber[q]]*=.796
        if name=='Withe':
            size[climber[q]]*=.295
            size[line[q]]*=.611
            size[gate[q]&(~climber[q])]*=.638
        if name=='Bract':
            size[p[:,1]>9.1]*=1.21
        # Avoid blades rooted in interpenetrating trunks or directly below ground.
        # A short ray along the outward normal rejects most hidden placements.
        up=norm(-Yup+.27*N) if hanging else norm(N+.23*Yup)
        if name=='Cushion':up=norm(N+.141*Yup)
        if name=='Sedge':up=norm(-Yup+.47*N)
        test=p+.008*N
        cast=tree.ray_cast
        nonessential=(k[q]==32)|(k[q]==34)
        vis=np.ones(n,bool)
        d=(.126 if name=='Cushion' else .322)*size
        idx=np.nonzero(nonessential)[0]
        vis[idx]=np.fromiter((cast(Vector(test[i]),Vector(up[i]),float(d[i]))[0] is None for i in idx),bool,len(idx))
        hue=point(color*.941,.581*color+.34,.473+.562*color)
        if hanging:
            hue[climber[q]]*=np.array([1.187,1.317,1.103])
            hue[~climber[q]]*=np.array([.876,.851,.894])
        p=p-embed*size[:,None]*N
        removed[name]=outer[q[vis]]
        writer(name,seeds(p,up,size,hue,rng.random(n)*2*pi,rng.uniform(.39,.931,n))[vis])
    short=soft(-.274,.356,stain+.283*Y)
    population('Cushion',area*(thick*13.1*short+yellow*(32.7+131.8*soft(.32,.975,Y))+rocks*22.49*short),.616,1.384)
    population('Sedge',area*(climber*59.+line*48.+main*(y>2.)*(Y<.056)*2.4*short+gate*(k==32)*6.),.693,1.482,True,.0016)
    population('Withe',area*(line*7.39+climber*12.32+main*ceiling*(Y<.076)*soft(.046,.344,stain)*2.77+gate*(k==32)*2.21),.593,1.657,True,.0041)
    population('Bract',area*(main*(y>1.7)*(Y>-.733)*(1.364*soft(.074,.33,stain)+.166)+ceiling*mask*(k==35)*.411+
                            (k==32)*gate*2.32),.527,1.213,False,.032)
    population('Osmund',area*((main*(y<6.177)*(Y>-.23)*.316+rocks*.438)*short+yellow*(Y>0)*.831),.44,.911,False,.018)

    return removed

def anchors(removed,check=False):
    import struct
    target=D.parent/'Assets'/'Resources'/'Reach'/'BrookAnchors.bytes'
    packed=bytearray(b'CAN1')
    for name,bits in removed.items():
        print('ANCHOR',name,'kept',len(bits)-bits.sum(),'removed',bits.sum(),flush=True)
        assert bits.ndim==1 and not bits.all()
        tag=name.encode('ascii')
        packed.extend(struct.pack('<B',len(tag))+tag+struct.pack('<ii',len(bits),int(bits.sum())))
        packed.extend(np.packbits(bits,bitorder='little').tobytes())
    if check:
        assert target.read_bytes()==packed, 'Stale anchor mask, run Art/Reach/CreekLeaves.py'
    else:
        target.write_bytes(packed)
    print('ANCHOR mask',len(packed))
