"""Blender Pose Mode study. Only existing saved meshes and their armature
are evaluated in memory. No mesh construction, writes to source or rebinds.
Use the project proof rasterizer for the orthographic contact sheet."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Catalog import *
from mathutils import Matrix
import math,ctypes as C,zlib
from math import cos,sin
PROOF=proof.parent
def unit(a):
    return np.asarray(a)/np.linalg.norm(a)
def soft(x,y,t):
    t=np.clip((t-x)/(y-x),0.,1.)
    return t*t*(3.-2.*t)
def store_png(path,im):
    h,w=im.shape[:2]
    def chunk(code,data):return struct.pack('>I',len(data))+code+data+struct.pack('>I',zlib.crc32(code+data))
    body=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
          +chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in im),4))+chunk(b'IEND',b''))
    path.write_bytes(body)

def take(parts,angle=0,depress=0,box=1425,centre=(0,675,0),w=358,h=750,ss=2,clay=False,ink=1.,**kw):
    verts,f=parts
    theta=math.radians(angle);elev=math.radians(depress)
    right=np.array([cos(theta),0,sin(theta)])
    out=np.array([-sin(theta)*cos(elev),-sin(elev),cos(theta)*cos(elev)])
    down=np.cross(out,right)
    rotate=np.stack((right,down,out))
    p=(verts[:,:3]-centre)@rotate.T
    p[:,:2]*=h/box
    p[:,:2]+=[w*.5,h*.5]
    n=verts[:,3:6]@rotate.T
    rgb=verts[:,6:9].copy();parts=verts[:,13].copy();parts[parts==29]=31
    illum=(n@unit([-.46,-.74,.54]))[:,None]
    incidence=np.maximum(0.,n[:,2:3])
    shade=.735+.164*soft(-.164,.154,illum)+.138*illum
    shade=np.maximum(.53,shade)
    ao=np.clip(verts[:,11:13].mean(1,keepdims=True),.18,1.)
    if clay:
        rgb[:]=[218,213,205];parts[:]=0
        shade=.76+.21*illum+.065*soft(-.06,.1,illum)
    else:
        shade[parts==22]=.905+.094*soft(-.44,.32,illum[parts==22])
        shade[parts==2]=.81+.197*soft(-.44,.42,illum[parts==2])
        shade[parts==11]=1;shade[parts==12]=1
    rgb*=shade*(.76+.24*ao)
    if not clay:
        spec=np.maximum(0.,n@unit([-.23,-.37,.87]))[:,None]
        reflective=np.isin(parts,(6,7,10,13))
        rgb[reflective]+=(spec[reflective]**27*35+spec[reflective]**88*51)
        rgb[parts==8]+=(1-incidence[parts==8])**2*8
    a=np.ascontiguousarray(np.column_stack((p,rgb,verts[:,9:12],parts,verts[:,14])),dtype='f')
    target=np.zeros((h,w,3),'u1')
    lib=C.CDLL(str(PROOF/'Raster.dll'))
    lib.render.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_float]
    lib.render.restype=None
    lib.render(w,h,ss,len(f),f.ctypes.data,a.ctypes.data,target.ctypes.data,ink)
    return target

args=sys.argv[sys.argv.index('--')+1:]
mode=args[0] if args else 'Pose'
if '--fit' in args:
    import Direct
    snapshots=Direct.apply(objects,proof,mode)
    if "--audit" in args:
        import NormalTest
        NormalTest.run(proof,mode,objects,snapshots)
        import OffsetTest
        OffsetTest.write(objects,snapshots,root,proof,binding)
order=[rig.pose.bones[b['label']] for b in binding['bones']]
parents=[b['parent'] for b in binding['bones']]
rests=[b.bone.matrix_local.copy() for b in order]
turn=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
tapes={}
def frame(name,sec):
    if name not in tapes:tapes[name]=np.fromfile(proof/(name+'.pose'),'<f4').reshape(-1,12+41*12)
    data=tapes[name]
    return data[int(np.argmin(np.abs(data[:,0]-sec)))]
def pose(f):
    p=f[12:].reshape(-1,3,4)
    m=[turn@Matrix(M.tolist()+[[0.,0.,0.,1.]])@turn for M in p]
    for i,b in enumerate(order):
        local=m[i] if parents[i]<0 else m[parents[i]].inverted()@m[i]
        b.matrix_basis=rests[i].inverted()@local@rests[i]
    for o in keyed:
        for k in o.data.shape_keys.key_blocks:
            if k.name=='Blink':k.value=f[8]
            if k.name=='SmileRest':k.value=f[9]
    bpy.context.view_layer.update()
    # Verify FK against the runtime matrices, after the native constraints.
    # Blender enforces connected joints, so any axial breathing slide
    # from an earlier gameplay solve is intentionally unavailable in a
    # connected native pose. Measure and report it rather than hiding it.
    errors=[(m[i]@b.bone.head_local-b.head).length for i,b in enumerate(order)]
    error=max(errors)
    mismatch=[b.name for i,b in enumerate(order) if errors[i]>.00001 and
        (parents[i]<0 or errors[parents[i]]<.00001)]
    if mismatch:print('Connected differences',mismatch)
    assert set(mismatch)<=set(['Ribs']) and error<=.001925,error
    return error
keyed=[obj for obj in objects if obj.data.shape_keys]
def geometry(o):
    m=o.data;n=len(m.vertices)
    v=np.empty((n,15),dtype='f')
    c=np.empty((n,4),'f')
    m.color_attributes['Palette'].data.foreach_get('color_srgb',c.ravel())
    v[:,6:9]=c[:,:3]*255.
    idx=np.empty(len(m.loops),'i')
    m.loops.foreach_get('vertex_index',idx)
    uv=np.empty((len(idx),2),'f')
    m.uv_layers['Brush'].data.foreach_get('uv',uv.ravel())
    v[idx,9:11]=uv
    paint=np.empty((n,3),'f')
    m.attributes['PaintData'].data.foreach_get('vector',paint.ravel())
    v[:,11:13]=paint[:,:2]
    v[:,13]=o['finish']
    v[:,14]=paint[:,2]
    faces=idx.reshape(len(m.polygons),-1)[:,::-1].copy()
    if faces.shape[1]==4:faces=np.vstack([faces[:,[0,1,2]],faces[:,[2,3,0]]])
    return v,faces
ordered=sorted(objects,key=lambda g: g['finish']==29)
verts=[];tris=[];ranges=[];off=0
for o in ordered:
    v,t=geometry(o)
    verts.append(v)
    tris.append(t+off)
    ranges.append(slice(off,off+len(v)))
    off+=len(v)
packed=np.concatenate(verts)
faces=np.ascontiguousarray(np.concatenate(tris),dtype='<i4')
def readback(name,sec):
    sample=frame(name,sec)
    err=pose(sample)
    deps=bpy.context.evaluated_depsgraph_get()
    for o,j in zip(ordered,ranges):
        live=o.evaluated_get(deps)
        m=live.data
        n=len(m.vertices)
        co=np.empty((n,3),'f')
        m.vertices.foreach_get('co',co.ravel())
        packed[j,:3]=drawing(co)
        if m.has_custom_normals:
            nor=np.empty((len(m.loops),3),'f')
            m.corner_normals.foreach_get('vector',nor.ravel())
            idx=np.empty(len(nor),'i')
            m.loops.foreach_get('vertex_index',idx)
            co[idx]=nor
        else:m.vertices.foreach_get('normal',co.ravel())
        packed[j,3:6]=co[:,[0,2,1]]*[1.,-1.,-1.]
    print(name,round(float(sample[0]),3),'pivot error mm',round(1000.*err,6),flush=True)
    return packed,faces
def save(name,tiles,cols):
    out=np.concatenate([np.concatenate(tiles[i:i+cols],axis=1) for i in range(0,len(tiles),cols)],axis=0)
    store_png(proof/(mode+'-'+name+'.png'),out)
def shoot(name,keys,angles,cols,w=321,h=615,box=1420,centre=(0,670,0),ss=2,**kw):
    photos=[]
    for k,t in keys:
        x=readback(k,t)
        photos.extend([take(x,a,box=box,centre=centre,w=w,h=h,ss=ss,**kw) for a in angles])
    save(name,photos,cols)
if '--profile' in args:
    import MeasureFit
    MeasureFit.run(proof,mode,frame,pose,order,drawing)
    shoot('cap',[('idle',1.42),('greet',1.65)],[0,41,-87],3,404,328,235,(86,390,0))
if '--source' in args or '--paired' in args:
    source='--source' in args
    assert source != ('--fit' in args)
    def proof_pair(label,where):
        images=[]
        for tag,sec,views,f in where:
            x=readback(('old' if source else '')+tag,sec)
            images.extend(take(x,a,ss=2,**f) for a in views)
        row=np.concatenate(images,axis=1)
        file=proof/('original-'+label+'.npy')
        if source:
            np.save(file,row)
        else:
            top=np.load(file)
            assert top.shape==row.shape
            bar=np.full((6,row.shape[1],3),[92,98,88],dtype='u1')
            store_png(proof/(mode+'-'+label+'.png'),np.concatenate((top,bar,row),axis=0))
    proof_pair('standing',[('idle',1.42,[0,-42,-90,154],dict(w=336,h=635,box=1420,centre=(0,670,0)))])
    proof_pair('seams',[('idle',1.42,[0,-39,90],dict(w=451,h=369,box=533,centre=(0,508,0)))])
    proof_pair('salute',[('greet',.569,[22],dict(w=445,h=408,box=533,centre=(100,464,31))),('greet',1.65,[0,40],dict(w=445,h=408,box=533,centre=(106,451,0)))])
    proof_pair('stride',[('walk',1.0,[0,-42],dict(w=335,h=555,box=1430,centre=(0,673,0))),('run',1.18,[0,-42],dict(w=335,h=555,box=1430,centre=(0,673,0)))])
if '--compare' in args:
    shoot('six',[('oldidle',1.42),('idle',1.42)],[0,-37,-90,146],4,w=359,h=690)
    shoot('dress',[('oldidle',1.42),('idle',1.42)],[0,-42,90],3,471,431,570,(0,565,0))
    shoot('cue',[('oldgreet',1.21),('greet',1.21)],[0,41,-69],3,433,455,878,(47,444,0))
if '--body' in args:
    shoot('body',[('idle',1.42)],[0,-42,-90,90,138,180],3,491,453,616,(0,563,0))
    shoot('orbit',[('idle',1.42)],[0,-42,-90,90,138,180],3,335,641)
    shoot('raise',[('greet',.569),('greet',1.65)],[0,36,-103],3,w=443,h=424,box=543,centre=(113,477,12))
if '--range' in args:
    shoot('gesture',[('idle',0),('idle',5.2),('greet',.487),('greet',1.5),('walk',1.0),('walk',1.212),('run',1.184),('run',1.33)],[0,-53],4,w=307,h=535)
if '--clay' in args:
    shoot('clay',[('idle',0),('greet',1.55)],[0,39,101],3,w=435,h=418,box=445,centre=(98,445,0),clay=True,ink=.08)
verify()
