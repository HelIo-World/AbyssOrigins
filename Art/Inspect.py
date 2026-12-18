"""Check saved source assets in a new process. Never instantiate an editor window."""
import bpy,json,numpy as np,sys,struct
from pathlib import Path
D=Path(__file__).resolve().parent
def inspect(name):
    path=D/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    low=np.full(3,1.e9);high=-low
    verts=faces=invalid=0
    collections={}
    for ob in objects:
        m=ob.data
        assert m.uv_layers.get('Brush') and m.color_attributes.get('Palette') and m.attributes.get('PaintData'),ob.name
        pts=np.empty(3*len(m.vertices),'f')
        m.vertices.foreach_get('co',pts)
        pts=pts.reshape(-1,3)[:,[0,2,1]]
        assert np.isfinite(pts).all()
        low=np.minimum(low,pts.min(0));high=np.maximum(high,pts.max(0))
        verts+=len(m.vertices)
        faces+=len(m.loops)-2*len(m.polygons)
        if m.validate(verbose=False,clean_customdata=False):invalid+=1
        group=ob.users_collection[0].name
        collections[group]=collections.get(group,0)+1
    prefix=D.parent/'Assets'/'Moss'/'Models'
    if name=='Herbarium':
        ids=[f['name'] for f in json.loads((D/'Herbarium.json').read_text())]
    elif name=='Waterway':ids=['Vale','Brook']
    else:ids=[name]
    low2=np.full(3,1.e9);high2=-low2
    vc=tc=0
    for source in ids:
        with (prefix/(source+'.meshbin')).open('rb') as stream:
            fmt,v,t,s=struct.unpack('<4sIII',stream.read(16))
            assert fmt==b'MSH1' and s==40
            vc+=v;tc+=t
            pts=np.fromfile(stream,dtype=np.dtype([('p','f',3),('n','f',3),('c','u1',4),('uv','f2',6)]),count=v)
            ix=np.fromfile(stream,dtype='<i4',count=t*3)
            assert len(ix)==3*t and ix.min()>=0 and ix.max()<v
            assert np.isfinite(pts['uv']).all() and np.isfinite(pts['n']).all()
            low2=np.minimum(low2,pts['p'].min(0));high2=np.maximum(high2,pts['p'].max(0))
    assert vc==verts and tc==faces
    assert np.allclose(low,low2) and np.allclose(high,high2)
    metrics=dict(objects=len(objects),points=verts,triangles=faces,invalid=invalid,collections=collections,bounds=[low.tolist(),high.tolist()])
    (D/(name+'.inspect.json')).write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
    print('ORIGIN inspect',name,len(objects),verts,faces,'Blender validation changed meshes',invalid,flush=True)
    if invalid:raise ValueError('Repair generated topology in source')
inspect(sys.argv[-1])

