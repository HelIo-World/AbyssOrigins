"""Riko and Reg: rest eyelids, blink and corneal guides in local head mm.
Input is the frozen Expression revision. Export the active .blend for later edits.
"""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
from Cage import orbit
archive=root/'Baselines/Caravan04-Iris/Art/Caravan'
dest=proof/'Reed'
# Nose-side top, apex, lateral turn, lower return to tear duct.
# Riko: high soft arch with a softer lower nasal turn. Reg: upright inside
# wall, clipped outside lower corner. Keep the two constructions independent.
riko=np.array([
 (29.6,-12.05),(32.15,-16.22),(36.45,-19.57),(41.60,-21.57),(47.1,-21.47),(52.1,-19.8),
 (56.91,-16.34),(60.54,-11.48),(62.93,-4.57),(63.43,3.48),(62.63,9.7),(60.57,14.53),
 (57.44,17.17),(53.85,18.6),(49.19,19.19),(44.18,19.11),(39.94,18.65),(35.97,17.46),
 (32.32,15.21),(29.24,11.83),(27.53,7.22),(27.10,2.48),(27.27,-3.01),(28.02,-7.97)])
reg=np.array([
 (28.48,-12.63),(31.31,-16.68),(35.72,-20.43),(41.11,-22.11),(46.61,-21.74),(52.65,-19.55),
 (57.51,-15.96),(61.52,-10.41),(64.05,-3.53),(64.66,3.74),(63.95,9.62),(62.22,14.32),
 (59.49,17.86),(54.93,19.18),(49.22,19.38),(43.98,19.31),(39.53,18.75),(35.13,17.81),
 (31.46,15.47),(28.51,11.92),(26.99,7.07),(26.62,2.16),(26.68,-3.64),(27.05,-9.4)])
def tracks(o):
    yield 'mesh',o.data.vertices
    if o.data.shape_keys:
        for b in o.data.shape_keys.key_blocks:yield b.name,b.data
def read(block):
    p=np.empty((len(block),3),'f')
    block.foreach_get('co',p.ravel())
    return p[:,[0,2,1]]*[1000.,-1000.,-1000.]+[0,C,0]
def write(block,p):
    q=(p-[0,C,0])[:,[0,2,1]]*[.001,-.001,-.001]
    block.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
def cornea(x,y):
    a=(x-45.38)/(19.93 if boy else 19.68)
    b=(y+1.5)/21.56
    f=a*a+b*b
    return orbit(x,y)-1.29+3.57*(1.-f)-4.22*np.maximum(f-.955,0.)
def open_rim(p,closed):
    assert len(p)==755
    grid=p[-280:-160].reshape(5,24,3)
    # Preserve the seal and its rear support when the blink slider reaches 1.
    if closed:
        for i,a in enumerate((.34,.78,1.,1.,1.)):
            x,y,d=grid[i].T
            x0=x.copy()
            x[:]=x+(45.-x)*(.118 if boy else .146)*a
            d+=orbit(x,y)-orbit(x0,y)
        return
    diff=rim-grid[2,:,:2].copy()
    for i,weight in enumerate((.355,.82,1.,1.,1.)):
        row=grid[i]
        prev=orbit(*row[:,:2].T)
        row[:,:2]+=diff*weight
        row[:,2]+=orbit(*row[:,:2].T)-prev
        if i==1:row[:,2]+=.12
def edge(p,top,side):
    pts=rim[[21,22,23]+list(range(10))] if top else rim[9:22]
    t=np.gradient(pts,axis=0)
    normal=norm(cols(t[:,1],-t[:,0]))
    widths=([.04,.16,.55,1.26,1.91,2.39,2.74,3.39,3.67,3.12,2.15,1.22,.23] if boy else
        [.04,.13,.35,1.11,1.84,2.53,2.96,3.33,3.57,3.12,2.36,1.48,.26]) if top else [
        .29,.48,.46,.29,.16,.09,.058,.04,.05,.076,.088,.104,.05]
    for j,(offset,z) in enumerate(((-.45,.06),(-.24,.18),(.49,.21),(.89,.09))):
        x,y=(pts+offset*normal*np.array(widths)[:,None]).T
        p.reshape(4,13,3)[j]=cols(x*side,y,orbit(x,y)+z+(1.75 if boy else 1.53))
def patch(p,o,closed,side):
    x,y,d=p.T
    x0,y0=(43.38,-2.89) if boy else (43.83,-2.09)
    a=(side*x-x0)/(12.65 if boy else 13.81)
    b=(y-y0)/(16.45 if boy else 15.62)
    if o.name.startswith('Pupil'):
        a*=.738 if boy else .817
        b=b*.838 if boy else b*1.018
    if o.name.startswith('Window light'):
        ix=int(o.name.split('.')[-1])%3 if '.' in o.name else 0
        k=(((-.8,-.31),(.178,.014),(-.42,.57)) if boy else
           ((-.60,-.414),(.158,-.025),(.425,.519)))[ix]
        a=(a-a.mean())*.95+k[0]*side
        b=(b-b.mean())*.88+k[1]
    x[:]=side*((43.85 if boy else 44.23)+(13.21 if boy else 13.41)*a)
    y[:]=(-.52 if boy else .22)+b*(17.53 if boy else 16.82)
    d[:]=cornea(abs(x),y)+(.23 if o.name.startswith('Iris') else .36 if o.name.startswith('Pupil') else .58)-(9.2 if closed else 0.)
def shape(o):
    n=o.name
    face=int(o.users_collection[0].name[:2])==1
    if not (face or o.get('iris_detail') or n.startswith(('Sclera','Brush line','Waterline','Lid  /','Outer flick'))):return
    for key,block in tracks(o):
        p=read(block)
        x,y,d=p.T;side=np.sign(x.mean())
        closed=key=='Blink'
        if face:open_rim(p,closed)
        elif n.startswith('Sclera'):
            d[:]=cornea(abs(x),y)-(9.2 if closed else 0.)
        elif o.get('iris_detail'):patch(p,o,closed,side)
        elif closed:
            if not n.startswith('Lid'):
                prev=abs(x)
                x[:]=side*(45+(prev-45)*(.882 if boy else .854))
                d+=orbit(abs(x),y)-orbit(prev,y)
        elif n.startswith(('Brush line','Waterline')):edge(p,n.startswith('Brush line'),side)
        elif n.startswith('Outer flick'):
            x[:]-=.94*side;y[:]-=2.26
            d[:]=orbit(abs(x),y)+1.51
        elif n.startswith('Lid  /'):
            x[:]+=1.83*side;y[:]-=3.52 if boy else 3.08
            d[:]=orbit(abs(x),y)+2.36
        write(block,p)
    o.data.update()
def load(who):
    global boy,C,rim
    path=archive/(who+'.blend')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text().strip()
    boy=who=='Reg';C=854 if boy else 874
    rim=reg if boy else riko
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.get('layer')=='head' and not o.name.startswith('Outline') and int(o.users_collection[0].name[:2]) in (1,2):
            shape(o)
    bpy.context.scene['revision']='Iris / orbit'
def save(who):
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    f=dest/(who+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
    f.with_suffix('.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'\n')
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:
        load(n);save(n)
