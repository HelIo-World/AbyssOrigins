"""Read the saved Blender data blocks without changing scene, pose or geometry."""
import sys,bpy,hashlib,json,numpy as np,csv,struct
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[3]
source=root/'Art/Riko/Riko.blend'
proof=root/'Proof/Riko/Atelier'
binding=json.loads((source.parent/'Bind.json').read_text('utf-8'))
def verify():
    if binding['master']!=hashlib.sha256(source.read_bytes()).hexdigest():
        raise RuntimeError('Saved Riko.blend differs from the live Bind.json.')
verify()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
rig=bpy.data.objects['Riko']
bones=rig.data.bones
objects=sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda x:x['record'])
def drawing(p):return np.asarray(p)[...,[0,2,1]]*[1000.,-1000.,-1000.]+[0.,1350.,0.]
def summary(o):
    p=np.empty((len(o.data.vertices),3),dtype='f')
    o.data.vertices.foreach_get('co',p.ravel())
    p=drawing(p)
    return p
def groups(o):
    names=[v.name for v in o.vertex_groups]
    values=np.zeros((len(o.data.vertices),len(names)))
    for index,v in enumerate(o.data.vertices):
        for g in v.groups:values[index,g.group]=g.weight
    return names,values
def csvfile(name):return (proof/(name+'.tsv')).open('w',newline='',encoding='utf-8-sig')
def triplet(v):return ' '.join('%.1f'%x for x in v)
with csvfile('objects') as f,csvfile('loops') as sections,csvfile('pivots') as bf,(proof/'bind.bin').open('wb') as pins:
    w=csv.writer(f,delimiter='\t')
    s=csv.writer(sections,delimiter='\t')
    b=csv.writer(bf,delimiter='\t')
    b.writerow(('Joint','Parent','At XYZ mm down','Tail XYZ mm down'))
    for i,entry in enumerate(binding['bones']):
        bone=bones[entry['label']]
        point=np.asarray(bone.head_local)[[0,2,1]]
        assert np.linalg.norm(point-entry['at'])<1.e-6
        assert (bone.parent.name if bone.parent else '')==(binding['bones'][entry['parent']]['label'] if entry['parent']>=0 else '')
        b.writerow((bone.name,bone.parent.name if bone.parent else '-',triplet(drawing(bone.head_local)),triplet(drawing(bone.tail_local))))
        pins.write(struct.pack('<i3f',entry['parent'],*point))
    w.writerow(('Name','Collection','Region','Vertices','Faces','Low XYZ mm','High XYZ mm','Logic','Bone range'))
    s.writerow(('Object','Index','Point count','Mean','Low','High','Mean fraction'))
    for o in objects:
        if o.users_collection[0].name<'08':continue
        p=summary(o)
        names,values=groups(o)
        assert np.max(np.abs(values.sum(1)-1.))<2.e-5
        sizes=list(o.get('knots',[]))
        w.writerow((o.name,o.users_collection[0].name,o['region'],len(p),len(o.data.polygons),triplet(p.min(0)),triplet(p.max(0)),sizes,
           ' '.join('%s=%.3f..%.3f'%(k,w.min(),w.max()) for k,w in zip(names,values.T))))
        if not sizes or o['key'] not in ('Sleeve • upper','Elbow skin','Rounded cuff with return','Long gauntlet','Safari coat','Standing collar','Shoulder stripe','Rolled palm','Ribbed tights','Charcoal undershirt','Shoulder yoke'):continue
        for idx,(pts,weights) in enumerate(zip(p.reshape(*sizes[:2],3),values.reshape(*sizes[:2],-1))):
            s.writerow((o.name,idx,len(pts),triplet(pts.mean(0)),triplet(pts.min(0)),triplet(pts.max(0)),' '.join('%s=%.3f'%(n,v) for n,v in zip(names,weights.mean(0)))))
print('Blender source',source,binding['master'])
print('Body mesh records',len(objects),'bones',len(bones),'unsaved changes?',bpy.data.is_dirty)
verify()
