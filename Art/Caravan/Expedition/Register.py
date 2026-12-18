"""Spatial fit to the front and oblique direction sheets.
All deltas operate in the unposed head system in mm. The same map is
evaluated at each vertex of the Basis, the closed lid, and the mouth keys.
The shell, lining and metal frames keep their independent topologies.
"""
from Cut import *
import Orbit, hashlib
from Cage import orbit
from mathutils.bvhtree import BVHTree
home=root/'Baselines/Caravan05-Proportion/Art/Caravan'
out=proof/'Caliper'

def face(p):
    x,y,z=p.T.copy()
    r=np.abs(x)
    side=np.sign(x)
    # Match the stepped cheek / mandibular turn. Keep the chin tip and
    # the neck contact. Use a separate curve below the ear.
    h=[-84,-39,-11,19,33,43,51,56,60,65,70,75,80,85,90,95]
    offsets=([0,-.63,-2.7,-4.1,-5.62,-6.2,-6.6,-6.7,-5.47,-3.2,-.95,.27,.44,.14,0,0] if boy else
             [0,.04,.02,-.61,-.87,-.44,.94,2.25,4.11,5.03,5.18,4.66,3.17,1.06,-.12,0])
    # Keep a small radius on each change in slope.
    edge=sum(w*np.interp(y+e,h,offsets) for w,e in [(.25,-2),(.5,0),(.25,2)])
    rear=smooth(-78,3,z)
    sidewall=side*smooth(19.,73.,r)
    xx=x+edge*sidewall*rear
    front=smooth(25.,74.,z)
    yy=y+.64*smooth(51,81,y)*smooth(5,33,r)*smooth(84,48,r)*front
    zz=z-(.92 if boy else 1.14)*smooth(13.,40.,y)*smooth(74.,42.,y)*smooth(46,22,r)*front
    # The lower cheek turns forward at the corner of the lips.
    zz+=np.exp(-((r-45)/24.)**2-((y-56)/20.)**2)*front*(1.59 if boy else 1.78)
    # Eye centre from the look sheet. Preserve the round crown rather
    # than scaling the entire face or the eye texture.
    w=smooth(-64.,-28.,y)*smooth(45.,19.,y)*smooth(4,24,r)*smooth(86,64,r)*smooth(19,62,z)
    dx=(r-45.)*(.004 if boy else .137)+(.63 if boy else .22)
    dy=(4.59 if boy else 5.26)-y*(.018 if boy else .039)
    # Restore the curvature of the surface after repositioning the rim.
    d0=orbit(np.clip(r,0,76),np.clip(y,-55,45))
    d1=orbit(np.clip(r+dx,0,76),np.clip(y+dy,-55,45))
    xx+=dx*side*w
    yy+=dy*w
    zz+=w*(d1-d0)*.78
    # Centre of the nose and the corners of the smile. A broad falloff
    # keeps the opening, teeth, tongue and line moving together.
    lip=smooth(33,52,y)*smooth(86,70,y)*smooth(43,23,r)*smooth(43,76,z)
    xx+=x*(-.021 if boy else -.071)*lip
    yy+=(-1.94 if boy else 1.28)*lip
    yy+=lip*(.54 if boy else .84)*np.exp(-(r/11.4)**2)
    lipToChin=smooth(49.,70.,y)*smooth(93.,84.,y)*smooth(39,12,r)*front
    zz+=lipToChin*(.98 if boy else 1.46)
    nose=smooth(5,21,y)*smooth(45,34,y)*smooth(22,7,r)*front
    yy+=(-2.05 if boy else -.49)*nose
    zz-=nose*(.49 if boy else 1.03)
    return cols(xx,yy,zz)

def skin(o):
    bpy.context.view_layer.update()
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return BVHTree.FromPolygons([tuple(v.co) for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
def stroke(o,p,key):
    # Conform the brow to the actual forehead surface. Keep a thin crowned
    # section so that the brush remains visible at grazing angles.
    x,y,z=p.T.copy()
    r=abs(x)
    t=(r-r.min())/max(1.,np.ptp(r))
    def deviation(a):
        return a-np.polyval(np.polyfit(t,a,3),t)
    name=o.name
    if name.startswith('Curious brow'):
        xx=np.sign(x)*(16.65+47.*t)
        yy=-43.-7.3*np.sin(t*np.pi)+8.*t+deviation(y)*.458+(x>0)*1.32
        depth=.66+.27*deviation(z)
        color='44302a'
    elif name.startswith('Brow'):
        fill='smoke' in name
        # A soft bevel on a short, tilted slab, with an inset plane.
        # The upper edge disappears behind the fringe and cap.
        s,h=np.meshgrid(np.linspace(0.,1.,22),np.linspace(-1.,1.,7))
        s,h=s.ravel(),h.ravel()
        along=(s-.5)*(39.38 if fill else 41.1)*(1.-.143*h**4)
        cross=h*(7.87 if fill else 8.64)*(1.-.221*abs(2*s-1)**4)
        xx=np.sign(x)*(29.14+.439*along+.898*cross+2.03*np.sin(np.pi*s)+4.62*(x<0))
        yy=-37.67-.898*along+.439*cross+.81*(2*s-1)**2+3.77*(x<0)
        depth=(1.21 if fill else .72)+.18*(1.-h*h)
        color='878590' if fill else '3d3032'
    else:
        xx=np.sign(x)*((24.2 if boy else 23.3)+t*(6.43 if boy else 6.13))
        yy=(-13.4 if boy else -12.6)-6.26*t+.82*t*t+.83*deviation(y)
        depth=.68+.24*deviation(z)
        color='493334' if boy else '5a3831'
    zz=[]
    for a,b in zip(xx,yy):
        co=forehead.ray_cast((abs(a)*.001,-.24,(Orbit.C-b)*.001),(0.,1.,0.),.32)[0]
        assert co is not None,(name,a,b)
        zz.append(-co.y*1000.)
    if key=='mesh':
        a=np.tile(rgb(color),(len(x),1))
        if name.startswith('Brow  /  smoke'):a*=(.86+.26*smooth(-.42,.06,h-.48*s+.22))[:,None]
        tint(o,a)
    return cols(xx,yy,np.asarray(zz)+depth)

def fit(o,group,key,p):
    x,y,z=p.T.copy()
    n=o.name
    if group in (1,2,3,12):
        q=face(p)
        if n.startswith(('Curious brow','Brow  /','Lid  /  crease')):
            return stroke(o,p,key)
        if n.startswith(('Brush line','Waterline')):
            if key!='Blink':
                up=n.startswith('Brush')
                qv=q.reshape(4,13,3)
                c=qv.mean(0,keepdims=True)
                f=([.23,.33,.49,.67,.83,1.01,1.,.91,.87,.84,.99,1.16,2.74] if up else
                   [2.5,2.16,1.9,1.,.72,.58,.53,.43,.4,.38,.36,.31,.32])
                q=(c+(qv-c)*np.array(f)[None,:,None]).reshape(-1,3)
            if key=='mesh':tint(o,np.tile(rgb('231b21' if boy else '20191c'),(len(q),1)))
        if boy and n.startswith('Lid  /  crease'):
            q[:,1]+=.47
        if n.startswith('Nose  /  daylight'):
            q[:,0]*=.75
        if n.startswith('Sclera') or o.get('iris_detail'):
            q[:,2]+=.27
        return q
    if group==4:
        # The ear tip is below the eye line on the sheet. The canal
        # remains seated inside the cranium as the helix moves.
        x*=.943 if boy else .996
        if boy:
            y=15.75+(y-15.75)*.967+17.03
            z+=3.81
        else:
            y=29.+(y-29.)*.971+4.28
            z+=1.69
    if group==11 or n.startswith('Hinge • rivet'):
        # Follow the pad and the earpiece together, leaving the clear
        # centre of the glass at the new pupil height.
        x*=1.+.017*smooth(8,55,abs(x))*smooth(94,78,abs(x))
        y+=4.18-.85*smooth(11,29,y)
        z+=.97*smooth(64,111,z)
    if group in (9,10) and not n.startswith('Hinge • rivet'):
        if boy:
            # Slightly widen only the cap, not the asymmetric horns.
            x+=np.sign(x)*4.64*smooth(57,113,abs(x))*smooth(147,116,abs(x))
            y-=2.15*smooth(85,129,z)*smooth(111,76,abs(x))
        else:
            y-=1.42*smooth(75,123,z)*smooth(115,62,abs(x))
    if group in (6,7,8):
        if boy:
            y+=smooth(42,85,abs(x))*smooth(-74,-12,y)*smooth(69,12,y)*smooth(-54,47,z)*7.31
            x*=1.-.034*smooth(-46.,5.,y)*smooth(73.,23.,y)*smooth(54.,79.,abs(x))
        else:
            # Thin the central forks and let them open above the brow.
            t=smooth(-67.,-21.,y)*smooth(103.,116.,z)
            if 'crossing' in n or n.startswith('Wheat  /  part'):
                x-=6.1*t
                y-=4.07*t
            if 'vein' in n:
                y-=4.04*t
            if n.startswith('Part / flyaway'):
                x-=np.sign(x)*3.2*t
                y-=3.75*t
            y+=2.48*smooth(-32,17,y)*smooth(66,87,abs(x))*smooth(-63,42,z)
    return cols(x,y,z)

def go(name):
    global boy,forehead
    boy=name=='Reg'
    Orbit.C=854 if boy else 874
    path=home/(name+'.blend')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text().strip()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    for o in sorted(scene.objects,key=lambda a:0 if a.name.startswith('01   ') else 1):
        if o.type!='MESH' or o.get('layer')!='head' or o.name.startswith('Outline'):continue
        if o.name.startswith(('Outer flick','Wheat  /  crossing')):
            o.hide_render=True
            o.hide_set(True)
            continue
        g=int(o.users_collection[0].name[:2])
        for key,block in Orbit.tracks(o):
            p=Orbit.read(block)
            q=fit(o,g,key,p)
            assert np.isfinite(q).all(),o.name
            Orbit.write(block,q)
        o.data.update()
        if g==1:forehead=skin(o)
    scene['revision']='Proportions / Direction sheets / fixed rest pose'
    Orbit.dest=out
    Orbit.save(name)
