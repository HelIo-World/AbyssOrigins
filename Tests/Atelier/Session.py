"""Background Blender editing tools. Every operation requires the actual saved master.
No surface constructors or remeshing. Coordinates on the artist's two annotated elevations
are millimetres, positive right, down and towards the viewer, respectively.
"""
from pathlib import Path
from mathutils import Vector
import bpy,bmesh,sys,math,hashlib,os,numpy as np,json,zipfile
sys.dont_write_bytecode=True
folder=Path(__file__).resolve().parent
root=folder.parents[1]
work=root/'Proof/Atelier'
who='Reg' if '--reg' in sys.argv else 'Riko'
out=root/'Art'/who
source=out/(who+'.blend')
origin='691c4221a2b2b8b6def432b7da4d39efc4ba03b77c5174d2c2e586fc70feb3b6' if who=='Reg' else '3d73f6ae4a775428c67844e77e981af2eba87b7bb203bb1c8dff2c8f29f5fcd0'
start=work/(who+'-06.blend')
header=work/(who+'-journal.json')
H=1360. if who=='Reg' else 1350.
def stamp(s):return hashlib.sha256(s.read_bytes()).hexdigest()
def objects():
    return sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o['serial' if who=='Reg' else 'record'])
def geo(x,y,z):return Vector((.001*x,-.001*z,.001*(H-y)))
def delta(x,y,z):return Vector((.001*x,-.001*z,-.001*y))
def mark(co):return (round(co.x*1000,2),round(H-1000*co.z,2),round(-1000*co.y,2))
def audit(obs):
    # Exact topology and Brush mapping. No silhouette replacement by name.
    h=hashlib.sha256()
    for o in obs:
        m=o.data
        idx=np.empty(len(m.loops),'i');uv=np.empty((len(idx),2),'f')
        m.loops.foreach_get('vertex_index',idx)
        m.uv_layers['Brush'].data.foreach_get('uv',uv.ravel())
        h.update(('%s|%s|%s'%(o.name,len(m.vertices),len(m.polygons))).encode());h.update(idx.tobytes());h.update(uv.tobytes())
    return h.hexdigest()
def setup():
    global obs,book,prior
    prior=stamp(source)
    book=json.loads(header.read_text(encoding='utf-8')) if header.exists() else []
    if prior!=origin and not any(p['sha']==prior for p in book):raise RuntimeError('New edits found in '+str(source)+'. Rebase on them first.')
    if prior==origin:path=source
    else:
        if not start.exists():
            with zipfile.ZipFile(root/'Baselines/Portrait_06.zip') as z:
                raw=z.read('Art/'+who+'/'+who+'.blend')
            assert hashlib.sha256(raw).hexdigest()==origin
            start.write_bytes(raw)
        assert stamp(start)==origin
        path=start
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    bpy.context.scene.tool_settings.use_mesh_automerge=False
    bpy.context.view_layer.update()
    obs=objects()
    assert len(obs)==(497 if who=='Reg' else 1664)
    return audit(obs)
strokes=[]
class Edit:
    def __init__(self,ids,label):
        self.ids=list(ids);self.label=label
    def __enter__(self):
        bpy.ops.object.select_all(action='DESELECT')
        for j in self.ids:
            o=obs[j]
            o.select_set(True)
            if o.data.shape_keys:o.active_shape_key_index=0
        bpy.context.view_layer.objects.active=obs[self.ids[0]]
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type='VERT')
        bpy.ops.mesh.select_all(action='DESELECT')
        self.m={j:bmesh.from_edit_mesh(obs[j].data) for j in self.ids}
        for m in self.m.values():m.verts.ensure_lookup_table()
        self.sel=[]
        return self
    def __exit__(self,*_):
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.context.view_layer.update()
    def add(self,verts):
        for v in verts:
            v.select_set(True);self.sel.append(v)
        return self
    def pick(self,j,at):
        p=geo(*at)
        v=min(self.m[j].verts,key=lambda x:(x.co-p).length_squared)
        return self.add([v])
    def many(self,ids):
        for j in ids:self.add(self.m[j].verts)
        return self
    def both(self,j,at):
        self.pick(j,at)
        return self.pick(j,(-at[0],at[1],at[2]))
    def take(self,fn):
        for j,m in self.m.items():self.add(v for v in m.verts if fn(j,*mark(v.co)))
        return self
    def options(self,r):
        assert self.sel
        return dict(orient_type='GLOBAL',mirror=False,use_proportional_edit=r>0,proportional_size=max(.001,.001*r),
                proportional_edit_falloff='SMOOTH',use_proportional_connected=False,use_proportional_projected=False,
                use_snap_self=False,snap=False)
    def done(self,res,kind,extra,r):
        assert 'FINISHED' in res
        strokes.append([self.label,kind,extra,r,len(self.sel)])
        for v in self.sel:v.select_set(False)
        self.sel=[]
    def shift(self,d,r=0.):
        self.done(bpy.ops.transform.translate(value=delta(*d),**self.options(r)),'grab',d,r)
    def scale(self,f,pivot,r=0.):
        self.done(bpy.ops.transform.resize(value=(f[0],f[2],f[1]),center_override=geo(*pivot),**self.options(r)),'scale',[f,pivot],r)
    def tilt(self,axis,deg,pivot,r=0.):
        self.done(bpy.ops.transform.rotate(value=math.radians(deg),orient_axis=axis,center_override=geo(*pivot),**self.options(r)),'tilt',[axis,deg,pivot],r)
    def mirrored(self,j,point,d,r):
        for s in [1,-1]:
            self.pick(j,(point[0]*s,point[1],point[2])).shift((s*d[0],d[1],d[2]),r)
def finish(previous):
    meshes=objects()
    assert audit(meshes)==previous,'Check topology or UV'
    scene=bpy.context.scene
    bpy.ops.object.select_all(action='DESELECT')
    scene['EditNotes']='Edition 07 | Existing base was script-built. Proportional Edit, form, binding and gesture pass in Blender. Export the saved master only.'
    bpy.context.preferences.filepaths.save_version=0
    path=work/(who+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)
    assert stamp(source)==prior
    entry={'sha':stamp(path),'prior':prior,'startingMesh':origin,'topologyUV':previous,'count':len(meshes),'objects':len(strokes),'headStrokes':strokes}
    book.append(entry)
    header.write_text(json.dumps(book,indent=1,ensure_ascii=False),encoding='utf8')
    print('Verified unchanged connectivity and UVs',previous,len(meshes),'meshes,',len(strokes),'head edits. Staged',entry['sha'],flush=True)
    if '--commit' in sys.argv:
        assert not (root/'Temp/UnityLockfile').exists()
        os.replace(path,source)
        print('Installed',source,flush=True)
def portrait():
    previous=setup()
    sys.path[:0]=[str(folder),str(out),str(root/'Tests'/'Riko'/'Atelier')]
    from Refinement import riko,reg
    if who=='Reg':
        import ShoulderEdit
        ShoulderEdit.apply()
        reg(Edit)
    else:
        import Direct
        Direct.apply(proof=work,prefix='Body')
        riko(Edit)
    finish(previous)
if __name__=='__main__':portrait()
