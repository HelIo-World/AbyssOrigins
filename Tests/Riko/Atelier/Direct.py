"""Native edit-mode instructions for a disposable in-memory Blender session.
Only transform selected points of existing meshes. No object replacements,
surface generation, remeshing, boolean, UV unwrapping, rebind or saves."""
import bpy,bmesh,numpy as np,sys,json,hashlib
from mathutils import Vector
from pathlib import Path
wave=[]
def coord_xzy(x,y,z):
    return (x*.001,-z*.001,1.35-y*.001)
def vector_xzy(x,y,z):return x*.001,-z*.001,-y*.001
class Selected:
    def __init__(self,objects):
        self.obs=list(objects)
    def __enter__(self):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.obs:o.select_set(True)
        bpy.context.view_layer.objects.active=self.obs[0]
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type='VERT')
        bpy.ops.mesh.select_all(action='DESELECT')
        self.last=[]
        self.lookup={o.name:(o,bmesh.from_edit_mesh(o.data)) for o in self.obs}
        for _,bm in self.lookup.values():bm.verts.ensure_lookup_table()
        return self
    def __exit__(self,*args):
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.mode_set(mode='OBJECT')
    def clear(self):
        for v in self.last:v.select_set(False)
        self.last=[]
    def points(self,name,points):
        o,bm=self.lookup[name]
        for i in points:
            v=bm.verts[i]
            v.select_set(True)
            self.last.append(v)
    def loops(self,name,start,end):
        o,_=self.lookup[name]
        columns=o['knots'][1]
        self.points(name,range(start*columns,(end+1)*columns))
    def whole(self,name):
        _,bm=self.lookup[name]
        self.points(name,range(len(bm.verts)))
    def names(self,key,side):
        return [o.name for o in self.obs if o.get('key')==key and o['region'].endswith('.'+side)]
    def near(self,name,point):
        ob,bm=self.lookup[name]
        v=Vector(coord_xzy(*point))
        q=min(bm.verts,key=lambda u:(u.co-v).length_squared)
        if (q.co-v).length>.016:raise RuntimeError((name,point,(q.co-v).length))
        self.points(name,[q.index])
    def params(self,radius):
        assert self.last
        return dict(orient_type='GLOBAL',mirror=False,use_proportional_edit=radius>0,
            proportional_size=max(.001,.001*radius),proportional_edit_falloff='SMOOTH',
            use_proportional_connected=False,use_proportional_projected=False,
            use_snap_self=False,snap=False)
    def move(self,delta,radius=0.):
        op=self.params(radius)
        before=self.last[0].co.copy()
        result=bpy.ops.transform.translate(value=vector_xzy(*delta),**op)
        assert 'FINISHED' in result,(result,delta,radius,len(self.last))
        err=(self.last[0].co-before-Vector(vector_xzy(*delta))).length
        assert err<.00001,(err,delta)
        wave.append(['Move',delta,radius,len(self.last)])
        self.clear()
    def scale(self,factor,pivot,radius=0.):
        fx,fy,fz=factor
        op=self.params(radius)
        result=bpy.ops.transform.resize(value=(fx,fz,fy),center_override=coord_xzy(*pivot),**op)
        assert 'FINISHED' in result
        wave.append(['Scale',factor,pivot,radius,len(self.last)])
        self.clear()

def category(o):return int(o.users_collection[0].name[:2])
def pair(base):
    return ((1,base+'.001','L'),(-1,base,'R'))
def tailor(objects):
    # The mobile cap and its woven trims are selected together. The soft
    # transform picks up actual nearby thread points on the other objects.
    with Selected(o for o in objects if category(o)==13) as ed:
        for s,name,side in pair('Sleeve • upper'):
            for row,col in [(4,7),(6,7),(8,7)]:
                ed.points(name,[28*row+(col if s>0 else 28-col)])
            ed.move((-3.37*s,16.7,-.86),63.)
            ed.near(name,(s*137,383,30))
            ed.move((-.68*s,4.08,-.58),37.)
            ed.near(name,(s*111,440,39))
            ed.move((-4.*s,-1.4,-4.35),28.)
            ed.near(name,(s*104,454,-29))
            ed.move((-1.64*s,1.5,3.3),31.)
            # Take the socket and both edges of the roll together so
            # the cuff retains thickness on the inside as well as outside.
            ed.loops(name,28,36)
            for key in ('Rounded cuff with return','Sleeve piping','Fine • Sleeve pick'):
                for n in ed.names(key,side): ed.whole(n)
            ed.move((5.61*s,1.6,-1.3),52.)
    with Selected(o for o in objects if category(o)==15) as ed:
        for s,name,side in pair('Elbow skin'):
            ed.loops(name,5,12)
            ed.move((-7.12*s,.0,.0),86.)
            ed.loops(name,10,14)
            ed.scale((1.083,1.,1.094),(s*148,514,-12),53.)
            ed.loops(name,16,20)
            ed.scale((1.047,1.,1.072),(s*164,556,-16),29.)
            ed.loops(name,21,23)
            ed.scale((1.076,1.,1.068),(s*172,583,-13),23.)
    # Keep the underall, outer cloth and stitches in the same edit group.
    with Selected(o for o in objects if category(o) in (10,11,12)) as ed:
        for s in (-1,1):
            ed.near('Safari coat',(s*79.,350.,0.))
            ed.move((-.4*s,6.71,-1.16),51.)
            ed.near('Safari coat',(s*111.,434.,3.))
            ed.move((-7.22*s,.87,.0),87.)
            ed.near('Safari coat',(s*104.,561.,-8.))
            ed.move((-5.62*s,.77,.0),97.)
            ed.near('Safari coat',(s*78.,434.,-62.))
            ed.move((.89*s,-.68,-3.6),56.)
        for s,name,side in pair('Turned lapel'):
            ed.near(name,(s*84.,404.,64.))
            ed.move((-6.87*s,-5.11,-.25),44.)
            ed.near(name,(s*43.,340.,44.))
            ed.move((3.81*s,6.13,-1.29),37.)
        ed.points('Standing collar',[55*3+j for j in range(8,47)])
        ed.move((0.,4.8,-.1),31.)
    # Roll the coat corners underneath the standing collar, leaving its
    # upper edge open. Lining and return share this multi-object selection.
    with Selected(o for o in objects if o.get('key','').startswith(('Safari coat','Front rolled facing'))) as ed:
        for s,col in ((1,0),(-1,92)):
            ed.points('Safari coat',[col])
            ed.move((10.6*s,10.1,-3.85),38.)
    # Grade the cap into the yoke. Give the cap fold an underarm return
    # without flattening its shoulder stripe.
    with Selected(o for o in objects if category(o)==13) as ed:
        for s,name,side in pair('Sleeve • upper'):
            ed.near(name,(103*s,387,42))
            ed.move((1.24*s,.61,-4.15),39.)
            ed.near(name,(104*s,387,-42))
            ed.move((1.8*s,-.80,3.08),32.)
            ed.near(name,(107*s,363,0))
            ed.move((-1.74*s,-2.18,-.22),33.)
            ed.near(name,(113*s,409,45))
            ed.move((.05*s,-.53,1.75),21.)
            ed.near(name,(114*s,430,43))
            ed.move((.36*s,-.02,-1.53),17.)
            # A small pair of oblique compression folds starting at the
            # inner cuff. Do not carry them over the separately sewn band.
            ed.near(name,(109*s,420,42))
            ed.near(name,(123*s,430,43))
            ed.near(name,(137*s,447,37))
            ed.move((-.6*s,.42,-2.48),18.)
            ed.near(name,(114*s,411,43))
            ed.near(name,(126*s,418,45))
            ed.move((.12*s,.12,1.91),14.)
            ed.near(name,(126*s,412,-45))
            ed.near(name,(118*s,423,-46))
            ed.move((-.24*s,-.06,2.16),15.)
    # Let the side panels break slightly above the belt and below the
    # pockets. The stitch, facing and lining move with the same falloff.
    with Selected(o for o in objects if category(o) in (10,11,12)) as ed:
        for s in (-1,1):
            ed.near('Safari coat',(s*96,583,-33))
            ed.near('Safari coat',(s*92,568,-45))
            ed.near('Safari coat',(s*75,551,-64))
            ed.move((-2.64*s,-.83,2.10),30.)
            ed.near('Safari coat',(s*104,595,6))
            ed.near('Safari coat',(s*96,579,19))
            ed.move((1.64*s,-.52,.95),29.)
            ed.near('Safari coat',(s*101,559,2))
            ed.near('Safari coat',(s*94,543,22))
            ed.move((-2.49*s,1.4,-1.),30.)
            ed.near('Safari coat',(s*99,515,-18))
            ed.move((1.28*s,.23,-.72),35.)
        ed.near('Charcoal undershirt',(-23.,612.,63.))
        ed.near('Charcoal undershirt',(8.,634.,66.))
        ed.move((.16,1.,-2.64),31.)
        ed.near('Charcoal undershirt',(22.,609.,63.))
        ed.near('Charcoal undershirt',(-12.,588.,65.))
        ed.move((.16,-1.,1.62),31.)
    with Selected(o for o in objects if category(o) in (16,17)) as ed:
        for s,name,side in pair('Gloved finger 0'):
            ed.loops(name,12,16)
            ed.move((6.55*s,-.76,3.80),30.)
        for s,name,side in pair('Gloved finger 1'):
            ed.loops(name,13,16)
            ed.move((3.46*s,-.90,.13),23.)
        for s,name,side in pair('Gloved finger 3'):
            ed.loops(name,11,16)
            ed.move((-1.90*s,-3.28,-3.64),30.)
        for s,name,side in pair('Opposed thumb'):
            ed.loops(name,16,23)
            ed.move((-.28*s,-2.93,4.72),31.)
def weight_brush(objects):
    # Soft strokes over the original deform layer. Transfer existing Ribs
    # and Upper weights into the same Shoulder that already drives the rig.
    # Other influences remain as painted in the master.
    panels=['Shoulder yoke','Safari coat','Safari coat • lining','Dark back facing',
            'Upper shoulder seam','Side panel seam','Vertical lap seam','Standing collar',
            'Collar turnover','Collar top piping','Fine • Collar return','Turned lapel',
            'Turned lapel • cut','Turned lapel • lining','Collar corner','Collar cream edge',
            'Fine • Lapel pick']
    targets=[o for o in objects if o.get('key') in panels or (category(o)==13 and o.get('key') in ('Sleeve • upper','Shoulder stripe','Sleeve shoulder seam','Sleeve side piping'))]
    for o in targets:
        if o.get('key') not in panels:continue
        for side,sign in (('R',-1),('L',1)):
            name='Shoulder.'+side
            if not any(v.co.x*sign>.045 and v.co.z>.902 for v in o.data.vertices):continue
            if name not in o.vertex_groups:o.vertex_groups.new(name=name)
    def dab(v,point,span):
        x=1.-min(1.,(v.co-Vector(coord_xzy(*point))).length/(.001*span))
        return x*x*(3.-2.*x)
    with Selected(targets) as ed:
        for name,(o,bm) in ed.lookup.items():
            coat=o.get('key') in panels
            groups={g.name:g.index for g in o.vertex_groups}
            layer=bm.verts.layers.deform.active
            assert layer
            hits=0
            for v in bm.verts:
                s=1 if v.co.x>0 else -1
                side='L' if s>0 else 'R'
                if coat:
                    strength=max(dab(v,(99*s,362,0),53.)*.55,
                                 dab(v,(109*s,394,-23),49.)*.35,
                                 dab(v,(102*s,389,20),41.)*.30)
                    source='Ribs'
                else:
                    strength=max(dab(v,(101*s,362,0),66.)*.93,
                                 dab(v,(97*s,381,33),41.)*.41,
                                 dab(v,(137*s,393,40),41.)*.208,
                                 dab(v,(95*s,382,-34),48.)*.65)
                    source='Upper.'+side
                if strength<.001 or source not in groups or 'Shoulder.'+side not in groups:continue
                a=groups[source];b=groups['Shoulder.'+side]
                d=v[layer];power=d.get(a,0.)*strength
                if power<.001:continue
                d[a]=d[a]-power;d[b]=d.get(b,0.)+power
                hits+=1
            if hits:wave.append(['Transfer to shoulder',name,hits])
            bmesh.update_edit_mesh(o.data,loop_triangles=False,destructive=False)
def fingerprint(o):
    m=o.data
    idx=np.empty(len(m.loops),'i')
    m.loops.foreach_get('vertex_index',idx)
    uv=np.empty((len(idx),2),'f')
    m.uv_layers['Brush'].data.foreach_get('uv',uv.ravel())
    return (len(m.vertices),len(m.polygons),len(idx),hashlib.sha256(idx.tobytes()+uv.tobytes()).hexdigest())
def read(o):
    a=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',a.ravel())
    return a
def apply(objects=None,proof=None,prefix="Fit"):
    wave.clear()
    if objects is None:objects=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    objects=list(objects)
    snapshots={o.name:(read(o),fingerprint(o)) for o in objects}
    tailor(objects)
    weight_brush(objects)
    bpy.context.view_layer.update()
    rows={}
    for o in objects:
        p,fp=snapshots[o.name]
        assert fingerprint(o)==fp,o.name+' topology / UV'
        q=read(o)
        if np.array_equal(p,q):continue
        assert 10<=category(o)<=17,o.name
        change=np.linalg.norm(q-p,axis=1)
        rows[o.name]=[int(np.count_nonzero(change>1.e-7)),round(1000*float(change.max()),3)]
    assert set(snapshots)=={o.name for o in objects}
    if proof is not None:(proof/(prefix+'-changes.json')).write_text(json.dumps(dict(actions=wave,moved=rows),indent=1,ensure_ascii=False),'utf-8')
    print('Edit mode',len(wave),'moves and scales;',len(rows),'changed objects. Original topology, UV, all vertex counts and names retained.',flush=True)
    return snapshots
