"""One-time Reg rest fit from the approved Caravan 06 .blend.
Only the head object's placement and the upper neck change. The head-local
sculpt, emotion keys and their UVs stay in their authored coordinates.
"""
from pathlib import Path
import sys,hashlib,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut import *
from mathutils import Vector
import Orbit

Orbit.dest=proof/'Neck'
base=root/'Baselines/Caravan07-Neck/Art/Caravan/Reg.blend'
drop=.007

def fit():
    assert hashlib.sha256(base.read_bytes()).hexdigest()==base.with_suffix('.sha256').read_text().strip()
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    shift=Vector((0,0,-drop))
    count=0
    done=set()
    for o in scene.objects:
        if o.type!='MESH':continue
        if o.get('layer')=='head':
            assert o.parent is None
            o.location+=shift
            count+=1
        if o.get('layer')=='torso' and 'Neck to waist' in o.name:
            if o.data in done:continue  # outline uses the same mesh datablock
            done.add(o.data)
            # Smooth compression starts inside the ring and ends inside the
            # jaw. Same mapping on the outline shell and any shape keys.
            m=np.array(o.matrix_world)
            d=np.linalg.solve(m[:3,:3],np.array(shift))
            for k,block in Orbit.tracks(o):
                p=np.empty((len(block),3),'f')
                block.foreach_get('co',p.ravel())
                z=p@m[2,:3]+m[2,3]
                t=np.clip((z-.721)/.054,0.,1.)
                v=p+(t*t*(3.-2.*t))[:,None]*d
                assert z.max()>.79 and z.min()<.70
                block.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
            o.data.update()
            print('Collar fit',o.name,np.round([z.min(),z.max()],4))
    assert count>100 and done
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    b=rig.data.edit_bones
    p=b['Head'].head.copy()
    assert (b['Neck'].tail-p).length<1e-6 and not b['Head'].use_connect
    b['Neck'].tail=p+shift
    b['Head'].translate(shift)
    assert (b['Neck'].tail-b['Head'].head).length<1e-6
    print('Rest head Z',round(p.z,6),round(b['Head'].head.z,6),count)
    bpy.ops.object.mode_set(mode='OBJECT')
    scene['revision']='Caravan 07 / Reg / neck fit'
    Orbit.save('Reg')

if __name__=='__main__':
    fit()
    sys.argv=['blender','--','Reg','--proof=Neck']
    runpy.run_path(str(Path(__file__).resolve().with_name('Export.py')),run_name='__main__')