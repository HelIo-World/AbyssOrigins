"""Field guide | a loft, brush and pose-channel kit for our Blender masters.
Work Y up and +Z nose, then rotate the object into Blender space. Strips are
wound, capped and smoothed in the native mesh. Skinning tags are point
attributes, preserved when an artist edits the outline in the blend file.
"""
import bpy,sys,numpy as np, struct, json,hashlib
from math import pi,sin,cos,sqrt,exp
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
HOME=BASE/'Art/Wildlife'
def v(*xyz):return np.array(xyz,dtype='d')
X,Y,Z=np.eye(3)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def sat(a):return np.clip(a,0,1)
def E(a,b,t):
    x=sat((t-a)/(b-a))
    return x*x*(3-2*x)
def V(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def col(c):
    if not isinstance(c,str):return np.asarray(c)
    return (np.array(list(bytes.fromhex(c)),dtype='d')/255.)**2.2
def wash(a,b,t):
    q=sat(t)[...,None]
    return col(a)*(1.-q)+col(b)*q
def stroke(a,b,t):return wash(a,b,E(.02,.99,t))
def dye(a,b,lo=-1,hi=1):return lambda t,q,p:wash(a,b,E(lo,hi,np.sin(q)))
def grad(a,b):return lambda t,q,p:wash(a,b,t)
def two(a,b):return lambda t,q,p:wash(a,b,.35+.61*t+.071*np.sin(3*q+t*5.))
def curve(path,k):
    path=np.array(path,dtype='d')
    if k<=1:return path
    ghost=np.vstack((path[0]*2-path[1],path,2*path[-1]-path[-2]))
    d=(ghost[2:]-ghost[:-2])*.5
    for i in range(1,len(path)-1):
        pre,nxt=path[i]-path[i-1],path[i+1]-path[i]
        d[i]=np.where(pre*nxt<=0,0,np.sign(d[i])*np.minimum(abs(d[i]),np.minimum(abs(pre)*2,abs(nxt)*2)))
    t=np.linspace(0,1,k,endpoint=False)[None,:,None]
    f=t*t*(3.-2.*t)
    p=(1.-f)*path[:-1,None,:]+f*path[1:,None,:]+(t*(1-t))*((1-t)*d[:-1,None,:]-t*d[1:,None,:])
    return np.vstack((p.reshape(-1,len(path[0])),path[-1]))
def parts(a,n,w):
    if callable(a):a=a()
    return np.broadcast_to(a,(n,w))
def tri(a,b):
    i=(np.arange(a-1)[:,None]*b+np.arange(b)[None,:]).reshape(-1)
    j=i+(1-((i+1)%b==0)*b)
    # direction around the section, then along it
    return np.vstack((np.stack((i,j,i+b),1),np.stack((j,j+b,i+b),1)))
def const(c):return lambda t,q,p:col(c)
FUR,GLASS,HORN,SKIN,DOWN,WET,WING,EYE,FIN,INK,LAMP=range(11)
class Carve:
    def __init__(self,name,lod):
        self.root=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.root)
        self.lod=lod
        self.far=lod>0
        self.label='01 Body'
        self.bits={}
        self.rng=np.random.default_rng(917)
    def n(self,a,b):return (a,b)[self.lod]
    def write(self,p,base,code=0,kind=FUR,pivot=(0,0,0),weight=1.,aux=0.,stroke=1.0,cap=True):
        a,b=p.shape[:2]
        t=np.linspace(0,1,a)[:,None]
        q=(2*pi/b)*np.arange(b)[None,:]
        color=base(t,q,p) if callable(base) else col(base)
        def P(x):return np.broadcast_to(x(t,q,p) if callable(x) else x,(a,b))
        C=np.broadcast_to(color,p.shape)
        ink=np.stack((P(code),P(kind),P(weight),P(aux)),2)
        R=np.broadcast_to(np.asarray(pivot),p.shape)
        T=np.stack((P(t),P(np.cos(q)),P(np.sin(q)),P(stroke)),2)
        vals=np.concatenate((p,C,ink,R,T),2).reshape(-1,17)
        faces=tri(a,b)
        if cap:
            # collapse each cap to a colour- and rig-matched pole
            delta=np.array([0,(a-1)*b])[:,None]+np.arange(b)[None,:]
            tips=vals[delta].mean(1)
            ends=np.stack((delta,np.roll(delta,-1,axis=1),delta*0+len(vals)+np.arange(2)[:,None]),-1)
            ends[0]=ends[0,:,::-1]
            vals=np.vstack((vals,tips))
            faces=np.vstack((faces,ends.reshape(-1,3)))
        if not np.isfinite(vals).all():raise ValueError(self.label)
        self.bits.setdefault(self.label,[]).append((vals,faces))
    def long(self,rows,c,n=18,k=3,power=1.0,bias=0.,move=None,**kw):
        # z, centre y, half-width, half-height, optional offset x.
        a=curve(rows,k if not self.far else 1)
        z,y,w,h=[a[:,i,None] for i in range(4)]
        x=a[:,4,None] if a.shape[1]>4 else 0.
        q=np.arange(self.n(n,max(5,n//2)))[None,:]
        q=q*(2*pi/q.shape[1])
        S=np.sin(q); C=np.cos(q)
        p=V(x+np.sign(C)*abs(C)**power*w*(1.+bias*S),y+np.sign(S)*abs(S)**power*h,z)
        if move:p=move(p,np.linspace(0.,1.,len(a))[:,None],q)
        self.write(p,c,**kw)
    def orb(self,at,size,c,n=12,r=8,basis=None,power=1.,warp=None,**kw):
        t=np.linspace(-pi*.494,pi*.494,self.n(r,max(4,r//2)))[:,None]
        q=np.arange(self.n(n,max(5,n//2)))[None,:]
        q=q*(2*pi/q.shape[1])
        p=V(np.cos(t)*np.cos(q),np.cos(t)*np.sin(q),np.sin(t))
        p=np.sign(p)*abs(p)**power*np.asarray(size)
        if basis is not None:p=p@np.asarray(basis).T
        self.write(p+at if warp is None else warp(p+at),c,**kw)
    def ray(self,rows,c,n=8,k=2,axis=X,twist=0.,**kw):
        # radius in preferred transverse plane, then radius in conjugate plane.
        a=curve(rows,k if not self.far else 1)
        path=a[:,:3];w=a[:,3:4];h=a[:,4:5] if a.shape[1]>4 else w
        f=unit(np.gradient(path,axis=0))
        ax=np.array(axis,dtype='d')
        u=[]
        for tangent in f:
            ray=ax-tangent*np.dot(tangent,ax)
            if np.dot(ray,ray)<1.e-4:ray=np.cross(tangent,np.eye(3)[np.argmin(abs(tangent))])
            ax=unit(ray)
            u.append(ax)
        u=np.array(u);b=np.cross(f,u)
        r=self.n(n,max(4,n//2))
        q=np.arange(r)[None,:]*(2*pi/r)+twist*np.linspace(0,1,len(path))[:,None]
        p=path[:,None]+u[:,None]*(w*np.cos(q))[...,None]+b[:,None]*(h*np.sin(q))[...,None]
        self.write(p,c,**kw)
    def dart(self,base,tip,width,deep,c,arch=(0,0,0),n=7,axis=X,**kw):
        a=np.asarray(base);b=np.asarray(tip);m=np.asarray(arch)
        self.ray([(*a,width*.66,deep*.68),(*(a*.64+b*.36+m*.84),width,deep),
                  (*(a*.29+b*.71+m*.71),width*.56,deep*.48),(*b,width*.014,deep*.014)],c,n,self.n(2,1),axis,**kw)
    def finish(self):
        mat=bpy.data.materials.get('Gouache')
        if not mat:
            mat=bpy.data.materials.new('Gouache')
            mat.use_nodes=True
            tree=mat.node_tree
            bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            attr=tree.nodes.new('ShaderNodeVertexColor')
            attr.layer_name='Pigment'
            attr.location=(-470,180)
            tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
            bs.inputs['Roughness'].default_value=.68
        for label,bits in self.bits.items():
            data=[];faces=[];offset=0
            for a,f in bits:
                faces.append(f+offset);data.append(a);offset+=len(a)
            data=np.vstack(data).astype('f')
            faces=np.vstack(faces).astype('i')
            m=bpy.data.meshes.new(label)
            m.vertices.add(len(data))
            m.vertices.foreach_set('co',np.ascontiguousarray(data[:,[0,2,1]]*[1.,-1.,1.],dtype='f').ravel())
            m.loops.add(faces.size);m.loops.foreach_set('vertex_index',faces.ravel())
            m.polygons.add(len(faces));m.polygons.foreach_set('loop_start',np.arange(len(faces),dtype='i')*3)
            m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
            m.update(calc_edges=True)
            for name,ids in (('Pigment',[3,4,5]),('Gesture',[6,7,8,9]),('Root',[10,11,12]),('Brush',[13,14,15,16])):
                attrib=m.color_attributes.new(name,'FLOAT_COLOR','POINT')
                paint=np.ones((len(data),4),'f')
                paint[:,:len(ids)]=data[:,ids]
                attrib.data.foreach_set('color',paint.ravel())
            m.color_attributes.active_color=m.color_attributes['Pigment']
            o=bpy.data.objects.new(label,m)
            o.data.materials.append(mat)
            self.root.objects.link(o)
        self.bits.clear()
def export(g,fp):
    a=[];face=[];n=0
    for o in g.objects:
        m=o.data
        size=len(m.vertices)
        v=np.empty((size,3),'f')
        m.vertices.foreach_get('co',v.ravel())
        nm=np.empty_like(v)
        m.vertices.foreach_get('normal',nm.ravel())
        if not np.allclose(np.array(o.matrix_local),np.eye(4)):raise ValueError('Apply transforms before exporting '+o.name)
        def load(name):
            x=np.empty((size,4),'f')
            m.color_attributes[name].data.foreach_get('color',x.ravel())
            return x
        def game(v):return v[:,[0,2,1]]*np.array([1,1,-1],dtype='f')
        a.append(np.concatenate((game(v),game(nm),load('Pigment'),load('Gesture'),load('Root'),load('Brush')),1))
        m.calc_loop_triangles()
        tri=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',tri.ravel())
        face.append(tri+n);n+=size
    a=np.vstack(a).astype('<f4');f=np.vstack(face).astype('<i4')
    if not np.isfinite(a).all():raise ValueError('nonfinite vertex')
    fp.write(struct.pack('<II',len(a),f.size))
    fp.write(a.tobytes())
    fp.write(f.tobytes())
    return [len(a),len(f)]
