"""Local Blender revision of the accepted expedition masters.
Run in batch on the two *archived* pre-edit files, never on another revision.
All facial coordinates are in mm in the unposed head. Positive y points down.
"""
import sys, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
import Cage

source=root/'Baselines/Caravan03-Expression/Art/Caravan'
work=proof/'Gaze'
# Landmarks start above the tear duct and progress toward the outer corner.
# The upper and lower sweeps have different axes. The corners do not share
# a tangent; keep a little changes-of-direction in the upper third.
green=np.array([
(26.5,-10.3),(30.1,-14.8),(35.1,-17.45),(41.9,-18.46),(49.,-18.18),(55.76,-16.3),
(61.2,-13.05),(64.9,-8.35),(66.75,-2.56),(66.9,2.84),(65.77,7.28),(63.88,10.48),
(60.88,12.96),(56.74,14.95),(51.1,15.97),(45.4,16.28),(39.9,15.97),(34.96,14.94),
(30.72,13.25),(27.5,10.98),(25.42,8.18),(24.31,4.26),(24.25,-.36),(24.53,-5.52)])
amber=np.array([
(27.05,-10.55),(30.7,-14.92),(36.4,-17.98),(42.3,-19.03),(49.9,-18.12),(56.76,-15.31),
(61.18,-11.73),(64.51,-7.1),(66.07,-1.34),(65.91,4.52),(64.32,9.21),(62.2,12.37),
(58.72,14.1),(54.63,14.83),(49.9,15.47),(44.29,15.47),(39.32,15.27),(34.62,14.59),
(30.73,13.2),(28.14,11.06),(26.46,8.41),(25.53,5.09),(25.29,.3),(25.27,-6.36)])

def write(block,q):
    block.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
def points(block):
    v=np.empty((len(block),3),'f')
    block.foreach_get('co',v.ravel())
    return v.astype(float)
def tracks(o):
    yield 'rest',o.data.vertices
    if o.data.shape_keys:
        for key in o.data.shape_keys.key_blocks:
            yield key.name,key.data
def orbit(x,y):
    return Cage.orbit(x,y)
def dome(x,y):
    dx=(x-(45 if reg else 45.45))/(21.4 if reg else 22)
    dy=(y+1.8)/18.32
    v=dx*dx+dy*dy
    return orbit(x,y)-1.61+3.85*(1-v)-3.61*np.maximum(0,v-.966)

def planes(p):
    x,y,d=p.T.copy()
    r=abs(x)
    u=smooth(-27.,38.,d)
    s=np.sign(x)
    # Raise the underside closer to the throat. The front of the chin
    # stays forward of its underside, even in a near-profile view.
    jaw=smooth(10.,47.,d)*smooth(6.,25.,r)
    z=y+(3.8 if reg else 0)*smooth(18.,60.,y)
    height=np.interp(z,[0,20,35,46,54,59,64,70,78,85,91,96],
       [0,-.20,-.12,.16,.05,-.24,-.46,-.51,-.53,-.38,-.26,-.12])
    y+=height*jaw
    y-=smooth(15,81,d)*smooth(53.,94.,z)*(1.27 if reg else 1.86)
    y-=smooth(28,73,z)*smooth(51,17,d)*smooth(-71,-16,d)*(2.56 if reg else 3.02)
    y-=smooth(60,89,z)*smooth(12,43,r)*smooth(110,70,d)*.39
    # Two angled panels, a higher fold below the zygoma and a small
    # bevel on each side of the chin. Keep the actual tip rounded.
    stroke=np.interp(z,[0,15,31,41,50,55,59,65,71,78,86,94],
       [0,-.31,-.4,.37,1.19,1.09,.53,-.35,-1.62,-2.44,-2.33,-.51] if reg else
       [0,-.27,-.11,.47,1.56,1.44,.81,-.29,-1.12,-1.97,-1.66,-.14])
    x+=s*stroke*smooth(8.,50.,r)*smooth(-30.,28.,d)
    # The three-quarter silhouette passes from a relatively flat cheek
    # through a defined mandible, then into the much smaller submental plane.
    d+=u*(1.15*smooth(12,35,z)*smooth(83,45,z)*smooth(20,46,r)*smooth(84,60,r)
          -.91*smooth(25,53,z)*smooth(86,65,z)*smooth(36,65,r))
    chin=smooth(40.,82.,d)*smooth(46,20,r)
    d+=chin*np.interp(z,[0,24,30,38,49,56,63,67.5,75,83,91,96],
                 [0,.29,.51,-.5,-1.31,-.68,-.86,-1.53,-.65,1.43,3.06,4.81])
    # Slight central lift in the closed lip, less of a printed arc.
    y+=smooth(37.,54.,z)*smooth(73.,65.,z)*smooth(62.,95.,d)*smooth(27.,18.,r)*(
         (-.67 if reg else -.53)*np.exp(-(r/5.4)**2)+(.26 if reg else .44)*np.exp(-((r-13.4)/5.8)**2))
    return cols(x,y,d)

def aperture(p,blink):
    assert len(p)==755
    if blink:
        return p
    loops=p[-280:-160].reshape(5,24,3)
    diff=rim-loops[2,:,:2].copy()
    for j,weight in enumerate((.32,.79,1.,1.,1.)):
        row=loops[j]
        dep=orbit(*row[:,:2].T)
        row[:,:2]+=weight*diff
        row[:,2]+=orbit(*row[:,:2].T)-dep
        if j in (1,2):row[:,2]+=.26
    return p
def edge(p,top,blink,side):
    if blink:return p
    xy=rim[[21,22,23]+list(range(10))] if top else rim[9:22]
    tangent=np.gradient(xy,axis=0)
    ortho=norm(cols(tangent[:,1],-tangent[:,0]))
    widths=([.05,.26,.95,1.73,2.21,2.34,2.91,3.62,4.09,3.57,2.31,.92,.22] if not reg else
            [.06,.26,.89,1.52,2.14,2.59,2.85,3.54,3.96,3.47,2.18,.95,.13]) if top else [
            .24,.58,.68,.48,.3,.178,.09,.08,.13,.21,.3,.22,.06]
    arr=p.reshape(4,13,3)
    for line,(offset,relief) in enumerate(((-.45,.06),(-.26,.16),(.48,.21),(.85,.06))):
        x,y=(xy+ortho*offset*np.array(widths)[:,None]).T
        d=orbit(x,y)+relief+(1.77 if reg else 1.35)
        arr[line]=cols(x*side,y,d)
    return p
def glint(p,o,blink):
    # The master keeps its authored cornea and colour patches visible in
    # Blender. In Unity the same coordinate field paints a mobile iris.
    x,y,d=p.T
    side=np.sign(np.mean(x))
    cx,cy=(43.64,-.758) if reg else (43.35,-.64)
    u=(x*side-cx)/(13.65 if reg else 13.26)
    v=(y-cy)/(17.82 if reg else 16.87)
    if o.name.startswith('Pupil'):
        u*=1.42 if reg else 1.38
        v=(v+.088)*1.16-.12 if reg else (v+.1)*1.2-.075
    x[:]=side*((43.38 if reg else 43.83)+u*(12.65 if reg else 13.81))
    y[:]=(-2.89 if reg else -2.09)+v*(16.45 if reg else 15.62)
    d[:]=dome(abs(x),y)+(.21 if o.name.startswith('Iris') else .33 if o.name.startswith('Pupil') else .52)-(9.2 if blink else 0)
    return p
def portrait(o,g):
    n=o.name
    if g not in (1,2,3,12):return
    if g==12 and not n.startswith('Cheek'):return
    surface=n.startswith('Sclera')
    patch=n.startswith(('Iris ','Pupil ','Window light','Amber pin','Ray •'))
    for key,block in tracks(o):
        p=points(block)[:,[0,2,1]]*[1000,-1000,-1000]+[0,C,0]
        side=np.sign(p[:,0].mean())
        blink=key=='Blink'
        if g==1:
            p=aperture(p,blink)
        if surface:
            p[:,2]=dome(abs(p[:,0]),p[:,1])-(9.2 if blink else 0.)
            if key=='rest':
                v=o.data.uv_layers.get('Brush') or o.data.uv_layers.new(name='Brush')
                for loop in o.data.loops:v.data[loop.index].uv=p[loop.vertex_index,:2]
                o['channel']=43 if reg else 42
        elif patch:
            o['iris_detail']=True
            p=glint(p,o,blink)
        elif n.startswith(('Brush line','Waterline')):
            p=edge(p,n.startswith('Brush line'),blink,side)
        elif n.startswith('Outer flick') and not blink:
            p+=np.array([-.67*side,1.88,1.18])
        elif n.startswith('Lid  /') and not blink:
            p+=np.array([1.06*side,1.29,.25])
        elif n.startswith(('Brow','Curious brow')):
            k=smooth(25,56,abs(p[:,0]))
            p[:,1]+=(-.58+.58*k if reg else 4.96-2.37*k)+side*(.74 if reg else -.86)
            if not reg:p[:,2]+=.57
        if not surface and not patch:
            p=planes(p)
        write(block,((p-[0,C,0])*[.001,-.001,-.001])[:,[0,2,1]])
    o.data.update()
def body(p,zone):
    # In world rig space use height, width and depth consistently at joins.
    x,d,z=p.T.copy()
    spine=np.interp(z, [0,100,190,283,370,460,518,583,643,693,724,749,780,821],
            [0,0,4,10,14,13,12,16,21,25,26,23,16,12] if reg else
            [0,0,9,18,25,26,23,21,17,16,16,11,0,-1])
    centre=(12.-9*smooth(510,722,z))*smooth(210,441,z)
    waist=smooth(325,499,z)*(1.-smooth(503,638,z))
    neck=smooth(674.,748.,z)
    width=1.+(.005 if reg else .012)-(.018 if reg else .055)*waist
    width+=(.012 if reg else .029)*smooth(563,690,z)
    if zone in ('torso','spine','Neck'):
        width=width*(1-.079*neck)
        d*=1-.073*neck
    # Boots face slightly outwards. Preserve foot contact and the inside
    # clearance of the walking tracks through the knee.
    sign=-1 if zone.endswith(('-1','.R')) else 1
    arm=zone.startswith(('arm','forearm','sleeve','glove','hand','shoulder','UpperArm','Humerus','Forearm','Hand','Clavicle','Elbow'))
    if arm:
        reach=smooth(698,458,z)
        width=1.+.021*smooth(528,664,z)
        spine=spine*(1.-reach)+(11. if reg else 6.7)*reach
        d+=reach*(5.6 if reg else 9.8)*sign
        x+=sign*((1.83 if reg else 4.34)*reach+1.66*smooth(495,371,z))
    if zone.startswith(('leg','shin','boot','foot','Thigh','Shin','Foot','Toe')):
        blend=smooth(276.,121.,z)
        pivot=sign*(78 if reg else 63)
        a=np.radians(9.8 if sign<0 else 5.21)*sign*blend
        dx=x-pivot;dd=d-sign*(-28 if reg else -14)
        x+=dx*(np.cos(a)-1)+dd*np.sin(a)
        d+=dd*(np.cos(a)-1)-dx*np.sin(a)
        if not reg:
            x-=.052*(x-pivot)*smooth(390,254,z)
    x=centre+(x-centre)*width
    q=cols(x,d,z+spine)
    if zone.startswith(('hair','Ribbon','Head')):
        f=smooth(526.,769.,z)[:,None] if zone!='Head' else 1.
        h=(cold(p)@H[:3,:3].T+H[:3,3])*[1000.,-1000.,1000.]
        q+=(h-q)*f
    return q

def figure(ob):
    m=np.array(ob.matrix_world)
    inv=np.linalg.inv(m[:3,:3])
    for _,data in tracks(ob):
        p=(points(data)@m[:3,:3].T+m[:3,3])*[1000.,-1000.,1000.]
        q=body(p,ob['layer'])
        write(data,(cold(q)-m[:3,3])@inv.T)
    ob.data.update()
def rig(actor):
    actor.hide_set(False)
    bpy.context.view_layer.objects.active=actor
    actor.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones=actor.data.edit_bones
    orig=[(b,b.head.copy(),b.tail.copy()) for b in bones]
    def target(v,zone):
        return Vector(cold(body(np.array([v])*[1000.,-1000.,1000.],zone)[0]))
    dest={tuple(a):target(a,b.name) for b,a,_ in orig}
    for b,a,c in orig:
        b.head=dest[tuple(a)]
        b.tail=dest[tuple(c)] if tuple(c) in dest else target(c,b.name)
    bpy.ops.object.mode_set(mode='OBJECT')
    actor.select_set(False);actor.hide_set(True)
def sculpt(who):
    global reg,rim,C,H
    reg=who=='Reg'
    C=854 if reg else 874
    rim=amber if reg else green
    filename=source/(who+'.blend')
    assert hashlib.sha256(filename.read_bytes()).hexdigest()==filename.with_suffix('.sha256').read_text().strip()
    bpy.ops.wm.open_mainfile(filepath=str(filename),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    # Keep facial, lens and hair alignment exact as the helmet occupies
    # a slightly smaller part of the whole silhouette.
    pivot=Vector((.003,0.,.839 if reg else .865))
    translation=Vector((.002,-.002,.013)) if reg else Vector((.0007,.0014,-.002))
    h=Matrix.Translation(pivot+translation) @ Matrix.Rotation(.029 if reg else .014,4,'X') @ Matrix.Rotation(-.023 if reg else .012,4,'Y') @ Matrix.Rotation(-.053 if reg else .016,4,'Z') @ Matrix.Scale(.920 if reg else .980,4) @ Matrix.Translation(-pivot)
    H=np.array(h)
    seen=set()
    for ob in list(scene.objects):
        if ob.type!='MESH' or not ob.get('layer') or ob.name.startswith('Outline'):continue
        zone=ob['layer']
        if ob.data in seen:raise ValueError('Shared mesh: '+ob.name)
        seen.add(ob.data)
        if zone=='head':
            portrait(ob,int(ob.users_collection[0].name[:2]))
            ob.matrix_world=h@ob.matrix_world
        else:figure(ob)
    for ob in scene.objects:
        if ob.type=='MESH' and ob.name.startswith('Outline') and ob.get('layer')=='head':
            ob.matrix_world=h@ob.matrix_world
    rig(next(o for o in scene.objects if o.type=='ARMATURE'))
    scene['revision']='Expression and silhouette / 01'
    bpy.context.view_layer.update()
    dest=work/(who+'.blend')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    dest.with_suffix('.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'\n')
    print(who,len(seen),'editable groups in',dest,flush=True)
for name in sys.argv[sys.argv.index('--')+1:]:sculpt(name)
