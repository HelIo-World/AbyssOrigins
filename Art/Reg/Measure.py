"""Final scale of Reg's authored sections in the common standing sheet.

Reference 004 has 458 px from dome to the ground. At 1360 drawing mm that
is 2.97 mm/px. 063 checks the slope in profile. All parts, moving landmarks,
and shape keys pass through this step before the Blender master is made.
No transforms are baked into the Unity instance.
"""
from Bench import *
# Primary hard landmarks. A common shoulder and waist station prevents a jump
# between the rigid collar and the cloth. The soles and IK contact stay 1:1.
def landmarks(p,kind):
    x,y,z=np.asarray(p).T
    if kind in (HEAD,EYE,LIP,HAIR,HAT,GLASS):
        # A round crown seated over narrower cheekbones. Keep the lower
        # neck pivot and mouth floor independent of the brow clearance.
        sx=.805 if kind in (HAT,GLASS) else .821
        if kind in (HAT,GLASS):
            return parallel(x*sx,.90*y+3.4-11.3*soft(-66.,132.,z),z*.845)
        if kind==HAIR:
            return parallel(x*sx,y*.90+3.4-7.6*soft(-12.,129.,z),z*.845)
        return parallel(x*sx,.93*(y-368.)+334.6,z*.845)
    if kind in (RING,SLEEVE,HAND):
        if kind==RING:
            return parallel(x*.94,y-31.,z*.94)
        # Translate the shoulder hinge into the rib cage while keeping the
        # circular sections of the mechanical arm perfectly circular.
        return parallel(x-8.*np.sign(x),y-31.,z)
    if kind in (CAPE,TAPE):
        a=soft(472.,839.,y)
        if kind==CAPE:
            # shoulder follows its actual pivot; preserve clearance aft
            g=soft(437.,590.,y)
            x=x*(.94+.048*g+.012*a)
            z=z*(.94+.06*g)
            y=y-31.+49.*soft(546.,1091.,y)
        else:
            x=x*(.94+.049*a)
            z=z*(.94+.061*a)
            y=y-31.+46.*soft(449.,1034.,y)
        return parallel(x,y,z)
    if kind==SHIN:
        # Preserve round knee ball and foot. Shorten only the long shin.
        return parallel(x,y+42.*(1.-soft(1054.,1234.,y)),z)
    if kind==PANT:
        return parallel(x*(.927+.073*soft(710.,863.,y)),
                  y+21.+21.*soft(742.,987.,y),z*(.951+.049*soft(721.,861.,y)))
    if kind==BELT:return parallel(x*.917,y+21.,z*.946)
    assert kind==BODY
    neck=soft(395.,453.,y)
    belly=soft(524.,655.,y)
    sx=.86+.062*neck-.084*belly+.087*soft(660.,779.,y)
    sy=y+mix(3.4-.1*y,-31.,soft(357.,445.,y))+52.*soft(475.,722.,y)
    return parallel(x*sx,sy,z*(.86+.087*neck))
def transform(o):
    family=o['group']
    p=o['p']
    to=landmarks(p,family)
    for key in ('smile','shut'):
        if key in o:o[key]=landmarks(p+o[key],family)-to
    # Preserve specifically drawn normal directions e.g. chin and seams.
    if o.get('n') is not None:
        dx,dy,dz=[landmarks(p+axis*.05,family)-to for axis in np.eye(3)]
        n=o['n']
        o['n']=norm(n[:,0:1]*np.cross(dy,dz)+n[:,1:2]*np.cross(dz,dx)+n[:,2:3]*np.cross(dx,dy))
    o['p']=to
def joint(kind):
    if kind=='Head':return HEAD
    if kind in ('Neck','Chest','Spine'):return BODY
    if kind.startswith(('Basin','Hip')):return PANT
    if kind.startswith(('Knee','Ankle','Toe')):return SHIN
    if kind.startswith('Braid'):return TAPE
    if kind.startswith(('Cape','Mantle','Wing')):return CAPE
    return SLEEVE
