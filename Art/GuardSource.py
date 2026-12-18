"""Spot accidental divergence before making changes to procedural Blender masters."""
from pathlib import Path
import hashlib,sys,json
import numpy as np
import bpy
from collections import Counter
here=Path(__file__).parent
sys.path.insert(0,str(here))
def geom(x):
    return hashlib.sha256(np.ascontiguousarray(x,dtype='<f4').tobytes()).hexdigest()
def check(file,pieces):
    from Form import world
    path=here/(file+'.blend')
    planned=Counter(geom(world(o['p'])[:,[0,2,1]]) for o in pieces)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    actual=Counter()
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        p=np.empty((len(o.data.vertices),3),dtype='f')
        o.data.vertices.foreach_get("co",p.ravel())
        assert np.allclose(np.asarray(o.matrix_world),np.eye(4)),o.name
        actual[geom(p)]+=1
    a=sum((planned-actual).values());b=sum((actual-planned).values())
    print('ORIGIN master',file,len(pieces),'missing',a,'extras',b,flush=True)
    if a or b:raise ValueError('Preserve edits in '+file)
    return dict(parts=len(pieces),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def verify(name):
    import Form
    Form.data.clear()
    if name=='Herbarium':
        import Herbs
        Herbs.templates()
    elif name=='Traveler':
        import Traveler
        Traveler.assemble()
    elif name=='Waterway':
        import Grove
        Grove.collect()
    else:raise KeyError(name)
    return check(name,list(Form.data))
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        if name.startswith('--'):continue
        print(verify(name))
