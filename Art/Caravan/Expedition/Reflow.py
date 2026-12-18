"""Redistribute Reg's lower face inside the existing head silhouette.
Input is the saved Caravan05 model, before fitting the new front reference.
This is a one-off history step. Later exports use the active .blend directly.
"""
from pathlib import Path
import sys,hashlib,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
import Orbit
Orbit.C=854
Orbit.dest=proof/'RegRatio'
base=root/'Baselines/Caravan06-RegRatio/Art/Caravan/Reg.blend'

def jaw(p):
    # Local head coordinates in mm. Both sides of the mouth and its lining
    # use the same continuous mapping for the open and closed shape keys.
    x,y,z=p.T.copy()
    r=np.abs(x)
    anterior=smooth(3.,61.,z)
    bridge=smooth(13.,26.,y)*smooth(27.,11.,r)
    muzzle=smooth(29.,49.,y)
    side=smooth(20.,57.,r)
    # Carry the cheek plates with their skin. The outside starts the
    # transition earlier, keeping the tall markings from stretching.
    # Transition in the space between the outer eyelid and the upper
    # edge of the red inlay, following the diagonal of that edge.
    oblique=y+.48*np.clip(r-59.,-18.,20.)
    cheek=smooth(21.,32.25,oblique)
    anchor=1.-smooth(61.,89.2,y)
    drop=(bridge*1.06*(1.-muzzle)+6.58*muzzle)*(1.-side)+4.46*cheek*side
    yy=y+drop*anchor*anterior
    # Small arc at the lip corners, slightly less width in the relaxed smile.
    mouth=smooth(38.,53.,y)*(1.-smooth(64.,80.,y))*smooth(41.,21.,r)*anterior
    xx=x*(1.-.077*mouth)
    yy-=.21*mouth*smooth(16.,0.,r)
    zz=z-.51*mouth
    return cols(xx,yy,zz)

def build():
    assert hashlib.sha256(base.read_bytes()).hexdigest()==base.with_suffix('.sha256').read_text().strip()
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    for o in scene.objects:
        if o.type!='MESH' or o.get('layer')!='head' or o.name.startswith('Outline'):continue
        g=int(o.users_collection[0].name[:2])
        if g not in (1,3,12) and not (g==2 and o.name.startswith(('Nose','Chin light','Mouth','Smile'))):continue
        for key,block in Orbit.tracks(o):
            p=Orbit.read(block)
            q=jaw(p)
            assert np.isfinite(q).all() and np.max(np.abs(q-p))<6.7,o.name
            Orbit.write(block,q)
            if key=='mesh':print('Reflow',o.name, np.round((q-p).min(0),3),np.round((q-p).max(0),3))
        o.data.update()
    scene['revision']='Caravan 06 / Reg / lower face / front reference'
    Orbit.save('Reg')

if __name__=='__main__':
    quick='quick' in sys.argv
    build()
    sys.argv=['blender','--','Reg','--proof=RegRatio']+(['quick'] if quick else [])
    runpy.run_path(str(Path(__file__).resolve().with_name('Export.py')),run_name='__main__')
