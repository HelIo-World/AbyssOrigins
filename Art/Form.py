"""Independent drawing-space meshing tools, Blender 4.5. Units in millimeters.
Horizontal to right, vertical down, depth towards viewer. Right-handed faces
in drawing axes. Blender conversion swaps winding; Unity axes retain it."""
from pathlib import Path
from math import *
import math,os,sys,struct,json,time
import numpy as np
import bpy
D=Path(__file__).resolve().parent
OUT=D.parent/'Assets'/'Moss'/'Models'
OUT.mkdir(parents=True,exist_ok=True)
RNG=np.random.default_rng(870942)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
data=[]
inklines=[]
def norm(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
def unit(a):
    return norm(np.asarray(a,'d'))
def mix(a,b,t):
    return np.asarray(a)*(1.-t)+np.asarray(b)*t
def soft(a,b,t):
    s=np.clip((t-a)/(b-a),0.,1.)
    return s*s*(3.-2.*s)
def col(c):
    if type(c)==str:return np.array(tuple(bytes.fromhex(c.strip('#'))),dtype='d')[:3]
    return np.asarray(c,dtype='d')
def color(c,gain):
    return col(c)*np.asarray(gain)[...,None]
def signed(x,p):
    return np.sign(x)*np.abs(x)**p
def spline(points,k=3,closed=False):
    p=np.array(points,'d')
    if k==1:return p
    if closed:q=np.concatenate((p[-1:],p,p[:2]))
    else:q=np.concatenate((2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]))
    a,b,c,d=(q[i:i+len(q)-3,None,:] for i in range(4))
    t=np.arange(k)[None,:,None]/k
    q=(b+.5*t*((c-a)+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))).reshape(-1,p.shape[1])
    return q if closed else np.concatenate((q,p[-1:]))
def curve(values,k=3):return spline(np.asarray(values)[:,None],k)[:,0]
def quads(h,w,loopx=False,loopy=False):
    v=np.arange(h*w).reshape(h,w)
    j,i=np.mgrid[:h-1+int(loopy),:w-1+int(loopx)]
    return np.stack((v[j,i],v[j,(i+1)%w],v[(j+1)%h,(i+1)%w],v[(j+1)%h,i]),axis=-1).reshape(-1,4)
def patch(name,p,f,c,kind=0,ink=.85,group='01 Volume',uv=None,flip=False,n=None,aux=None):
    p=np.asarray(p,'d').reshape(-1,3)
    f=np.asarray(f,'i')
    if flip:f=f[:,::-1].copy()
    assert np.all(np.isfinite(p)) and np.max(f)<len(p) and np.min(f)>=0,name
    C=col(c).reshape(-1,3)
    if len(C)==1:C=np.tile(C,(len(p),1))
    if uv is None:uv=np.zeros((len(p),2))
    uv=np.array(uv,'d').reshape(-1,2)
    if n is not None:n=np.array(n,'d').reshape(-1,3)
    if aux is None:aux=np.ones((len(p),2))
    assert len(C)==len(p)==len(uv),name
    o=dict(name=name,p=p,f=f,c=C,kind=kind,ink=ink,group=group,uv=uv,n=n,aux=np.asarray(aux).reshape(-1,2))
    data.append(o)
    return o
def grid(name,p,c,kind=0,ink=.85,group='01 Volume',loop=False,closed=False,**kw):
    g=np.array(p,'d');h,w,_=g.shape
    if kw.get('uv') is None:
        j,i=np.mgrid[:h,:w]
        kw['uv']=np.stack([i/(w-1+int(loop)),j/(h-1+int(closed))],axis=-1)
    obj=patch(name,g,quads(h,w,loop,closed),c,kind,ink,group,**kw)
    obj['layout']=(h,w,loop,closed)
    return obj
def mirror(o,name=None):
    peer=patch(name or o['name']+' • L',o['p']*[-1,1,1],o['f'],o['c'],o['kind'],o['ink'],o['group'],
                 uv=o['uv'],flip=True,n=o['n']*[-1,1,1] if o['n'] is not None else None,aux=o['aux'])
    if 'layout' in o:peer['layout']=o['layout']
    return peer
def loft(name,rows,c,kind=0,ink=.9,group='01 Volume',seg=32,k=3,div=1.,rot=0.,fn=None,paint=None,**kw):
    # Each horizontal slice contains y, half width, center depth, depth radius,
    # optional center x, and optional section exponent. Ends may be tucked inside other pieces.
    r=spline(rows,k)
    a=np.arange(seg)[None,:]*2*pi/seg+rot
    v=np.linspace(0,1,len(r))[:,None]
    power=r[:,5:6] if r.shape[1]>5 else div
    x=r[:,1:2].clip(.016)*signed(np.sin(a),power)
    if r.shape[1]>4:x+=r[:,4:5]
    y=r[:,:1]+np.zeros_like(x)
    z=r[:,2:3]+r[:,3:4].clip(.016)*signed(np.cos(a),power)
    p=np.stack((x,y,z),axis=-1)
    if fn is not None:p=fn(p,a,v)
    if paint is not None:c=paint(col(c),p,a,v)
    return grid(name,p,c,kind,ink,group,loop=True,**kw)
def egg(name,center,size,c,kind=0,ink=.88,group='01 Volume',seg=24,steps=13,power=1.,tilt=0.,pitch=0.,yaw=0.,fn=None,paint=None,**kw):
    a=np.arange(seg)[None,:]*2*pi/seg
    b=np.linspace(-pi/2+.0009,pi/2-.0009,steps)[:,None]
    x=signed(np.sin(a)*np.cos(b),power)*size[0]
    y=signed(np.sin(b),power)*size[1]+0*x
    z=signed(np.cos(a)*np.cos(b),power)*size[2]
    if tilt:x,y=x*cos(tilt)-y*sin(tilt),x*sin(tilt)+y*cos(tilt)
    if pitch:y,z=y*cos(pitch)-z*sin(pitch),y*sin(pitch)+z*cos(pitch)
    if yaw:x,z=x*cos(yaw)-z*sin(yaw),x*sin(yaw)+z*cos(yaw)
    p=np.stack((x,y,z),-1)+np.asarray(center)
    if fn is not None:p=fn(p,a,b)
    if paint is not None:c=paint(col(c),p,a,b)
    return grid(name,p,c,kind,ink,group,loop=True,**kw)
def axes(T,guide):
    us=[];vs=[]
    guide=unit(guide)
    for i,t in enumerate(T):
        v=guide if i==0 else vs[-1]
        temp=np.cross(t,v)
        if np.linalg.norm(temp)<.001:temp=np.cross(t,[1.,0.,0.] if abs(t[0])<.95 else [0.,1.,0.])
        u=norm(temp);v=norm(np.cross(u,t))
        us.append(u);vs.append(v)
    return np.array(us)[:,None,:],np.array(vs)[:,None,:]
def sweep(name,path,c,kind=0,ink=.85,group='01 Volume',seg=12,k=3,guide=(0,0,1),power=1.,closed=False,fn=None,paint=None,**kw):
    path=spline(path,k,closed)
    spine=path[:,:3]
    tangent=norm(np.roll(spine,-1,axis=0)-np.roll(spine,1,axis=0)) if closed else norm(np.gradient(spine,axis=0))
    u,v=axes(tangent,guide)
    a=np.arange(seg)[None,:]*2*pi/seg
    t=np.linspace(0,1,len(path),endpoint=not closed)[:,None]
    w=path[:,3:4].clip(.006)
    d=path[:,4:5].clip(.006) if path.shape[1]>4 else w
    if path.shape[1]>5:
        cs=np.cos(path[:,5:6,None]);sn=np.sin(path[:,5:6,None]);u,v=u*cs+v*sn,v*cs-u*sn
    p=spine[:,None,:]+u*(w*signed(np.sin(a),power))[...,None]+v*(d*signed(np.cos(a),power))[...,None]
    if fn is not None:p=fn(p,a,t)
    if paint is not None:c=paint(col(c),p,a,t)
    return grid(name,p,c,kind,ink,group,loop=True,closed=closed,**kw)
def wire(name,arc,c='483845',r=.65,group='09 Ink',k=2,seg=6,closed=False,kind=12,**kw):
    # True beveled geometry for details that must hold up from oblique angles.
    pts=[[*p,r] if len(p)==3 else p for p in arc]
    return sweep(name,pts,c,kind,0.,group,seg=seg,k=k,closed=closed,**kw)
def triangles(f):
    return np.concatenate((f[:,[0,1,2]],f[:,[2,3,0]])) if f.shape[1]==4 else f
def normalise(o):
    if o['n'] is not None:return norm(o['n'])
    f=o['f'];p=o['p']
    if f.shape[1]==4:vec=np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]])
    else:vec=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    vec=vec/np.sqrt(1.e-16+np.linalg.norm(vec,axis=1,keepdims=True))
    n=np.zeros_like(p)
    for ix in f.T:np.add.at(n,ix,vec)
    short=np.sum(n*n,axis=1)<1.e-15
    n[short]=[0.,-1.,0.]
    return norm(n)
def world(p):return ((p-[0.,1218.,0.])*[.001,-.001,-.001]).astype('f')
vertex=np.dtype([('position','<f4',3),('normal','<f4',3),('rgba','u1',4),('paint','<f2',4),('data','<f2',2)])
def export(file,parts):
    vs=[];ts=[];count=0
    for o in parts:
        v=np.empty(len(o['p']),vertex)
        v['position']=world(o['p'])
        v['normal']=normalise(o)*[1,-1,-1]
        v['rgba'][:,:3]=np.rint(np.clip(o['c'],0,255));v['rgba'][:,3]=255
        v['paint'][:,:2]=o['uv']
        v['paint'][:,2]=o['kind'];v['paint'][:,3]=o['ink']
        v['data']=o['aux']
        t=triangles(o['f'])
        if not np.isfinite(v['position']).all() or not np.isfinite(v['normal']).all():raise ValueError(file)
        vs.append(v);ts.append(t+count);count+=len(v)
    vs=np.concatenate(vs);ts=np.concatenate(ts).astype('<i4')
    with open(OUT/(file+'.meshbin'),'wb') as stream:
        stream.write(struct.pack('<4sIII',b'MSH1',len(vs),len(ts),vertex.itemsize))
        vs.tofile(stream);ts.tofile(stream)
    low=vs['position'].min(0);high=vs['position'].max(0)
    print('ORIGIN',file,len(parts),'parts;',len(vs),'points;',len(ts),'triangles;',low.round(4),high.round(4),flush=True)
    return dict(name=file,pieces=len(parts),vertices=len(vs),triangles=len(ts),low=low.tolist(),high=high.tolist())
mats={}
groups={}
def source(o):
    pos=world(o['p'])[:,[0,2,1]]
    m=bpy.data.meshes.new(o['name'])
    f=o['f'][:,::-1].copy()
    m.vertices.add(len(pos));m.vertices.foreach_set('co',np.ascontiguousarray(pos).ravel())
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
    m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i'))
    m.update(calc_edges=True)
    m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    paint=m.color_attributes.new(name="Palette",type="BYTE_COLOR",domain='POINT')
    colors=np.ones((len(pos),4),'f')
    colors[:,:3]=np.clip(o['c']/255.,0,1)
    paint.data.foreach_set('color_srgb',colors.ravel())
    st=m.uv_layers.new(name="Brush")
    st.data.foreach_set('uv',o['uv'][f.ravel()].astype('f').ravel())
    aux=m.attributes.new(name="PaintData",type='FLOAT_VECTOR',domain='POINT')
    aux.data.foreach_set("vector",np.column_stack([o['aux'],np.broadcast_to(o['ink'],(len(pos),))]).astype('f').ravel())
    if o['n'] is not None:
        V=norm(o['n'])*[1.,-1.,-1.]
        m.normals_split_custom_set_from_vertices(V[:,[0,2,1]].tolist())
    ob=bpy.data.objects.new(o['name'],m)
    ob['finish']=o['kind'];ob['contour']=float(np.mean(o['ink']))
    if o['group'] not in groups:
        g=bpy.data.collections.new(o['group'])
        bpy.context.scene.collection.children.link(g);groups[o['group']]=g
    groups[o['group']].objects.link(ob)
    key=o['kind']
    if key not in mats:
        mat=bpy.data.materials.new('Finish %02d'%key)
        mat.diffuse_color=(*np.mean(colors[:,:3],0)**2.2,1)
        mat.use_nodes=True
        tree=mat.node_tree
        attrib=tree.nodes.new('ShaderNodeVertexColor');attrib.layer_name="Palette";attrib.location=(-530,275)
        bs=tree.nodes.get('Principled BSDF')
        tree.links.new(attrib.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.43 if key in [6,7,10] else .77
        mats[key]=mat
    m.materials.append(mats[key])
    return ob
def save(file,parts):
    for o in parts:source(o)
    for ws in bpy.data.screens:
        for area in ws.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.shading.color_type='VERTEX';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.overlay.show_overlays=False
                sp.region_3d.view_distance=2.66;sp.region_3d.view_location=(0,0,.606)
                sp.region_3d.view_rotation=(.707107,.707107,0.,0.)
                if file=='Waterway':
                    sp.region_3d.view_distance=12.1;sp.region_3d.view_location=(.3,7.31,1.875)
                    sp.region_3d.view_rotation=(.7768,.62976,0.,0.)
                    sp.clip_end=290.
                if file=='Herbarium':
                    sp.region_3d.view_distance=1.93;sp.region_3d.view_location=(0,0,.394)
    bpy.ops.wm.save_as_mainfile(filepath=str(D/(file+'.blend')),compress=True)

