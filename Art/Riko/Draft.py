"""Local offline orthographic inspection of the actual model vertices and faces."""
from Kit import *
import ctypes as C,zlib
def store_png(path,im):
    h,w=im.shape[:2]
    def chunk(code,data):return struct.pack('>I',len(data))+code+data+struct.pack('>I',zlib.crc32(code+data))
    body=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
          +chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in im),4))+chunk(b'IEND',b''))
    path.write_bytes(body)
def source_arrays(src,blink=0,mouth=1,palette=None,gaze=(0,0)):
    vertices=[];tris=[];start=0
    for o in sorted(src,key=lambda g: g['kind']==29):
        p=o['p'];n=normalise(o)
        u=o['uv']
        if o.get('channel',0):
            c=blink if o['channel']==1 else mouth
            moved=mix(p,o['shape'],c)
            if o['kind']==21:u=u+(moved-p)[:,:2]/[28,32]-gaze
            p=moved
        if palette is not None:
            skin=o['packed']
            m=np.einsum('nijk,ni->njk',palette[skin[:,:4]],skin[:,4:]/255.)
            p=np.einsum('nij,nj->ni',m[:,:,:3],p)+m[:,:,3]
            n=norm(np.einsum('nij,nj->ni',m[:,:,:3],n))
        num=len(p)
        vertices.append(np.column_stack((p,n,o['c'],u,o['aux'],np.full(num,o['kind']),np.broadcast_to(o['ink'],(num,)))))
        tris.append(triangles(o['f'])+start)
        start+=num
    return np.concatenate(vertices),np.ascontiguousarray(np.concatenate(tris),dtype='<i4')

def take(parts,angle=0,depress=0,box=1425,centre=(0,675,0),w=358,h=750,ss=2,clay=False,ink=1.,**kw):
    if type(parts)==tuple:verts,f=parts
    else:verts,f=source_arrays(parts,**kw)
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
def sheet(name,items,cols=3):
    out=np.concatenate([np.concatenate(items[i:i+cols],axis=1) for i in range(0,len(items),cols)],axis=0)
    store_png(PROOF/(name+'.png'),out)
    print('Image',name,out.shape,flush=True)
def orthos(src,name,angles=(0,-35,-90,90,143,180),cols=3,**kw):
    b=source_arrays(src,kw.pop('blink',0),kw.pop('mouth',1))
    sheet(name,[take(b,a,**kw) for a in angles],cols)
