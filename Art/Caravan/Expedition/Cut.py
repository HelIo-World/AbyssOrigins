"""Expedition | shared hand-shaped surfaces. Public coordinates in millimetres
(X right in front view, D towards viewer, H from soles). No external assets.
"""
import bpy,math,numpy as np
from math import pi,sin,cos,sqrt,atan2,radians
from mathutils import Matrix,Vector
import bmesh
from pathlib import Path
root=Path(__file__).resolve().parents[3]
proof=root/'Proof/Expedition'
def rgb(c):
    if isinstance(c,str):
        s=np.array([int(c[k:k+2],16)/255 for k in (0,2,4)])
        return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
    return np.array(c)
def smooth(a,b,q):
    k=np.clip((q-a)/(b-a),0,1)
    return k*k*(3-2*k)
def norm(a):
    a=np.asarray(a,float)
    return a/np.maximum(1.e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def cols(*vecs):return np.stack(np.broadcast_arrays(*vecs),axis=-1)
def sp(a,p):return np.sign(a)*(np.abs(a)**p)
def ss(a,p):return sp(np.sin(a),p)
def cc(a,p):return sp(np.cos(a),p)
def tint(ob,arr):
    mesh=ob.data
    col=mesh.color_attributes.get('Palette') or mesh.color_attributes.new(name='Palette',type='FLOAT_COLOR',domain='POINT')
    co=np.array(arr).reshape(-1,3)
    col.data.foreach_set('color',np.ascontiguousarray(np.column_stack((co,np.ones(len(co)))),'f').ravel())
    mesh.color_attributes.active_color_index=mesh.color_attributes.find('Palette')
def cold(p):return np.asarray(p)*[.001,-.001,.001]
def positions(ob):
    p=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    return p*[1.e3,-1.e3,1.e3]
def mat(n,color='ffffff',unlit=.22,ink=.14,shine=0.,picture=None,tone=(1,1,1)):
    m=bpy.data.materials.new(n)
    m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    def N(kind,x,y):
        node=t.nodes.new('ShaderNode'+kind);node.location=(x,y);return node
    link=t.links.new
    surf=N('BsdfPrincipled',150,40)
    surf.inputs['Roughness'].default_value=.37 if shine else .81
    surf.inputs['Specular IOR Level'].default_value=shine
    m.diffuse_color=(*rgb(color or 'dbc394'),1)
    if picture:
        tx=N('TexImage',-880,200)
        tx.image=picture
        uv=N('UVMap',-1100,200);uv.uv_map='Atelier';link(uv.outputs[0],tx.inputs[0]);base=tx.outputs[0]
    elif not color:
        tx=N('VertexColor',-880,200);tx.layer_name='Palette';base=tx.outputs[0]
    else:
        tx=N('RGB',-880,200);tx.outputs[0].default_value=(*rgb(color),1)
        base=tx.outputs[0]
    geo=N('NewGeometry',-1140,-120)
    dot=N('VectorMath',-921,-110);dot.operation='DOT_PRODUCT';link(geo.outputs['Normal'],dot.inputs[0]);link(geo.outputs['Incoming'],dot.inputs[1])
    amp=N('Math',-726,-110);amp.operation='ABSOLUTE';link(dot.outputs['Value'],amp.inputs[0])
    ramp=N('ValToRGB',-545,-105);cr=ramp.color_ramp;cr.interpolation='EASE'
    cr.elements[0].position=.009
    cr.elements[0].color=(.14,.083,.089,1) if ink else (*tone,1)
    cr.elements[-1].position=ink or .01;cr.elements[-1].color=(*tone,1)
    if ink>.03:
        a=cr.elements.new(ink*.67);a.color=(.49,.34,.30,1)
    link(amp.outputs[0],ramp.inputs[0])
    mul=N('MixRGB',-224,205);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.
    link(base,mul.inputs[1]);link(ramp.outputs[0],mul.inputs[2])
    col=mul.outputs[0]
    link(col,surf.inputs['Base Color'])
    emi=N('Emission',150,255);link(col,emi.inputs[0])
    combo=N('MixShader',476,67);combo.inputs[0].default_value=unlit
    link(surf.outputs[0],combo.inputs[1]);link(emi.outputs[0],combo.inputs[2])
    out=N('OutputMaterial',712,67);link(combo.outputs[0],out.inputs[0])
    return m

class Atelier:
    def __init__(self):
        self.colors={};self.groups={};self.root=None;self.col='';self.zone=''
    def use(self,g,z):
        self.col=g;self.zone=z
    def palette(self,items):
        for k,v in items.items():
            c,kind=v.split() if isinstance(v,str) else v
            lit,ink,shine={
                'cotton':(.26,.093,.043),'nubuck':(.25,.10,.068),'leather':(.255,.105,.158),
                'skin':(.44,.083,.045),'iron':(.213,.112,.46),'enamel':(.217,.132,.275),
                'brass':(.192,.106,.404),'linen':(.3,.096,.055),'ink':(.57,.029,.038),
                'hair':(.32,.087,.053),'glass':(.48,.094,.39),'light':(.93,.0,.04)
            }[kind]
            m=mat(k,None,lit,ink,shine);m.diffuse_color=(*rgb(c),1)
            m['surface']=kind
            self.colors[k]=(m,rgb(c))
    def group(self):
        if self.col not in self.groups:
            c=bpy.data.collections.new(self.col)
            self.root.children.link(c);self.groups[self.col]=c
        return self.groups[self.col]
A=Atelier()
def sample(path,s=2,closed=False):
    p=np.array(path,float)
    if s<=1:return p
    q=np.vstack([p[-1] if closed else 2*p[0]-p[1],p,p[:2] if closed else [2*p[-1]-p[-2]]])
    a,b,c,d=q[:-3,None,:],q[1:-2,None,:],q[2:-1,None,:],q[3:,None,:]
    u=(np.arange(s)/s)[None,:,None]
    z=b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
    z=z.reshape(-1,p.shape[1])
    return z if closed else np.vstack([z,p[-1]])
def piece(n,co,fs,color,shade=1.,sub=0,ink=.47,flip=False,zone=None):
    p=np.array(co,float).reshape(-1,3)
    mesh=bpy.data.meshes.new(n)
    mesh.from_pydata(cold(p).tolist(),[],[tuple(reversed(f)) for f in fs] if flip else fs)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
    ob=bpy.data.objects.new(n,mesh)
    A.group().objects.link(ob)
    m,c=A.colors[color]
    mesh.materials.append(m)
    a=np.array(shade)
    if a.size==p.size:cr=a.reshape(-1,3)
    else:cr=c[None,:]*np.broadcast_to(a.reshape(-1,1),(len(p),1))
    tint(ob,np.clip(cr,0,1))
    ob['layer']=zone if zone is not None else A.zone
    ob['line']=float(ink)
    if sub:
        mod=ob.modifiers.new('Tailoring','SUBSURF')
        mod.levels=mod.render_levels=sub
        mod.show_only_control_edges=True
    return ob
def grid(n,p,color,sub=1,shade=1.,ink=.48,closed=True,caps=False,loop=False,hint=None,flip=False,zone=None,th=0,bevel=0):
    p=np.array(p,float)
    m,l,_=p.shape;fs=[]
    for j in range(m if loop else m-1):
        a=j*l;b=((j+1)%m)*l
        for i in range(l if closed else l-1):
            k=(i+1)%l;fs.append((a+i,a+k,b+k,b+i))
    if caps and not loop and closed:
        fs.extend([tuple(range(l-1,-1,-1)),tuple(range((m-1)*l,m*l))])
    # In the modelling frame the D axis is reversed in Blender.
    if hint is not None:
        if closed:
            radial=p-p.mean(1,keepdims=True)
            dp=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
            du=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0) if loop else np.gradient(p,axis=0)
            flip=np.sum(np.cross(dp,du)*radial)>0
        else:
            q=np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0))
            flip=np.sum(q*np.asarray(hint))>0
    sh=np.asarray(shade)
    if sh.size!=p.size and sh.size!=p.shape[0]*p.shape[1]:sh=np.broadcast_to(sh,p.shape[:2])
    o=piece(n,p,fs,color,sh,sub,ink,flip,zone)
    if th:
        mod=o.modifiers.new('Cloth allowance','SOLIDIFY');mod.thickness=th*.001;mod.offset=-1
        mod.use_quality_normals=True
    if bevel:
        mod=o.modifiers.new('Edge roll','BEVEL');mod.width=bevel*.001;mod.segments=2
    return o
def loft(n,rows,c,k=24,s=1,sub=1,power=1,fn=None,ink=.48,caps=True,zone=None):
    # z, radius x, depth, centre D, centre X, local tone
    seq=sample([list(t)+[0,0,1][len(t)-3:] for t in rows],s)
    z,w,d,y,x,col=seq.T[:,:,None]
    t=(2*pi*np.arange(k)/k)[None,:]
    p=cols(x+w*ss(t,power),y+d*cc(t,power),z)
    shade=np.broadcast_to(col,p.shape[:2]).copy()
    if fn:fn(p,t,shade)
    return grid(n,p,c,sub,shade,ink,caps=caps,hint=True,zone=zone)
def sphere(n,centre,scale,c,rot=None,sub=1,ink=.36,k=12,l=8,zone=None,shade=1.,pow=1):
    a=np.linspace(-pi*.5+.02,pi*.5-.02,l)[:,None]
    b=np.linspace(0,2*pi,k,endpoint=False)[None,:]
    pts=cols(ss(b,pow)*cc(a,pow),cc(b,pow)*cc(a,pow),ss(a,pow))*scale
    if rot is not None:pts=pts@np.array(rot).T
    return grid(n,pts+centre,c,sub,shade,ink,caps=True,hint=True,zone=zone)
def axes(p,face,closed=False):
    t=norm(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0) if closed else np.gradient(p,axis=0))
    a=np.array(face,float)
    if np.linalg.norm(np.cross(a,t),axis=1).min()<.04 and a.ndim==1:
        a=np.identity(3)[np.argmin(np.max(np.abs(t),axis=0))]
    u=norm(np.cross(t,a));v=norm(np.cross(u,t))
    return u,v,t
def tube(n,rows,c,face=(0,1,0),k=12,s=2,sub=1,ink=.36,power=1,loop=False,w=None,fn=None,zone=None,caps=True):
    # spine + lateral radius + sagittal radius + pigment value
    r=sample([list(row[:3])+([w,w,1] if w is not None else [row[3],row[3] if len(row)<5 else row[4],1. if len(row)<6 else row[5]]) for row in rows],s,loop)
    p=r[:,:3]
    u,v,t=axes(p,face,loop)
    a=(np.arange(k)*2*pi/k)[None,:,None]
    q=p[:,None,:]+ss(a,power)*(u*r[:,3,None])[:,None,:]+cc(a,power)*(v*r[:,4,None])[:,None,:]
    shade=np.broadcast_to(r[:,5,None],q.shape[:2]).copy()
    if fn:fn(q,a[...,0],shade)
    return grid(n,q,c,sub,shade,ink,loop=loop,caps=caps,hint=True,zone=zone)
def cord(n,points,w,c,face=(0,1,0),loop=False,s=2,k=6,sub=0,**kw):
    return tube(n,points,c,face,k,s,sub,0,loop=loop,w=w,**kw)
def rounded(w,h,r,steps=4):
    r=min(w,h,r)
    result=[]
    for i in range(4):
        a=(i*np.pi/2)+np.linspace(0,np.pi/2,steps)
        result.extend(cols([1,-1,-1,1][i]*(w-r)+r*np.cos(a),[1,1,-1,-1][i]*(h-r)+r*np.sin(a)))
    return np.array(result)
def button(n,pos,normal,r,c,height=None,ink=.26,k=14):
    d=norm(normal);u=norm(np.cross(d,[0,0,1] if abs(d[2])<.97 else [0,1,0]))
    h=np.cross(u,d)
    return sphere(n,pos,(r,height or r*.37,r),c,cols(u,d,h),ink=ink,k=k,l=7,pow=.81)
def tablet(n,center,basis,dim,rad,c,ink=.4,sub=1,fn=None):
    w,h,dep=dim
    u,v,d=basis
    r=rounded(w,h,rad)
    p=[];sh=[]
    for sc,t,val in ((.89,-1,.73),(.991,-.8,.85),(1,-.56,.91),(1,.48,.99),(.97,.85,1.04),(.87,1.,1.),(.64,1.025,1)):
        a=center+np.outer(r[:,0]*sc,u)+np.outer(r[:,1]*sc,v)+dep*t*np.array(d)
        p.append(a);sh.append(val)
    p=np.array(p)
    if fn:fn(p)
    return grid(n,p,c,sub,np.array(sh)[:,None],ink,caps=True,hint=True)
def seat(n,center,normal,width,height,depth,r,c,ang=0,**kw):
    d=norm(normal);ux=norm(np.cross(d,[0,0,1]));uy=np.cross(ux,d)
    a=radians(ang)
    return tablet(n,center,(ux*cos(a)+uy*sin(a),uy*cos(a)-ux*sin(a),d),(width,height,depth),r,c,**kw)
def stitch(n,path,co,step=5,ratio=.57,r=.34,loop=False,s=3,face=(0,1,0)):
    path=sample(path,s,loop)
    if loop:path=np.vstack([path,path[0]])
    # A single mesh for every run of short thread segments.
    cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    num=max(1,round(cum[-1]/step));step=cum[-1]/num
    offset=(np.arange(num)+.5)*step
    def loc(x):return cols(*[np.interp(x,cum,a) for a in path.T])
    p=loc(offset);v=norm(loc(offset+.34)-loc(offset-.34))
    side=norm(np.cross(v,face));u=norm(np.cross(v,side))
    ring=cols(np.sin(np.arange(5)*2*pi/5),np.cos(np.arange(5)*2*pi/5))
    sec=r*(u[:,None,:]*ring[None,:,0:1]+side[:,None,:]*ring[None,:,1:])
    q=np.stack([p[:,None,:]+v[:,None,:]*k*ratio*step+sec*amp for k,amp in [(-.5,.25),(-.35,1),(.35,1),(.5,.25)]],axis=1)
    fs=[]
    for j in range(num):
        for i in range(3):
            for f in range(5):
                a=j*20+5*i+f;b=j*20+5*i+(f+1)%5
                fs.append((a,b,b+5,a+5))
    piece(n,q,fs,co,ink=0)
def centerof(o):
    return np.mean(positions(o),axis=0)
