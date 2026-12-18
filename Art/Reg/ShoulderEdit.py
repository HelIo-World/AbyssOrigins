"""Replay the Reg/Shoulder Blender edit strokes on the existing artist master.

Use apply() once in Object mode with the current master open. This file only
drives Edit Mode and the existing two armature influences on each deltoid.
It does not create mesh data, reset the file, touch the rig, save or export.
The vertex selections belong to the topology of Reg-691c4221.
"""
import bpy
import bmesh
from mathutils import Vector

def _active(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for item in objects:item.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.select_all(action='DESELECT')

def _grab(ob,indices,delta,radius):
    # An actual Blender proportional grab. Disconnected lining and returns
    # are included in the edit selection, so coincident seams stay sewn.
    bpy.ops.mesh.select_all(action='DESELECT')
    bm=bmesh.from_edit_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    for index in indices:
        bm.verts[index].select_set(True)
    bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    done=bpy.ops.transform.translate(value=Vector(delta)*.001,
        orient_type='GLOBAL',use_proportional_edit=True,
        proportional_edit_falloff='SMOOTH',proportional_size=radius*.001,
        use_proportional_connected=False,use_proportional_projected=False,
        snap=False,mirror=False)
    assert 'FINISHED' in done

def _deltoid(ob,side):
    _active([ob])
    _grab(ob,[434],(-1.7*side,-1.18,-1.35),51.)
    _grab(ob,[611],(-.6*side,-1.08,.3),37.)
    # Feather the inward, stationary side into the rib wall. Only existing
    # vertices within this measured brush get new weights, normalised to 1.
    bm=bmesh.from_edit_mesh(ob.data)
    arm=ob.vertex_groups['Arm.L' if side>0 else 'Arm.R'].index
    chest=ob.vertex_groups['Chest'].index
    deform=bm.verts.layers.deform.active
    assert deform is not None
    brush=Vector((.075*side,-.012,.893))
    for v in bm.verts:
        falloff=1.-(v.co-brush).length/.042
        if falloff<=0 or v.co.z>.929:continue
        layer=v[deform]
        w=layer.get(chest,0.)
        w+=.287*falloff*(1.-w)
        layer[chest]=w
        layer[arm]=1.-w
    bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    bpy.ops.object.mode_set(mode='OBJECT')

def _drape(objects):
    outer=objects[0]
    _active(objects)
    pull=lambda selection,step,r:_grab(outer,selection,step,r)
    # Lift the two armholes from their old hooked positions. Each cheek
    # of the hem then falls under the weight of its own torn cloth edge.
    pull([4563],(-17.,-38.,-4.),134.)
    pull([4731],(18.,-37.,-4.),134.)
    pull([5239],(-10.,-17.,-4.),132.)
    pull([5407],(11.,-18.,-5.),130.)
    pull([6084],(-4.,8.,-7.),142.)
    pull([6252],(2.,7.,-6.),144.)
    pull([7605,8281],(5.,13.,-29.),145.)
    pull([7773,8449],(-13.,10.,-24.),156.)
    # Tension from the upper corner travels over the shoulder in two
    # directions. Leave the collar itself and all anchor points unmoved.
    pull([2366],(-12.2,.8,2.1),75.)
    pull([2534],(8.,-.2,1.4),74.)
    pull([2263,2592],(-1.,10.,-3.),52.)
    pull([2298,2650],(2.,9.,-2.),52.)
    pull([3109,3604],(-10.,-12.,-7.),86.)
    pull([3150,4168],(6.,-6.,-7.),84.)
    pull([3632],(-5.,10.,-8.),102.)
    pull([4629,4655],(3.,-14.,-4.),103.)
    pull([5279],(-7.,11.,-6.),104.)
    pull([4686,4858],(12.,14.,-8.),101.)
    # The train on the support side gathers more than on the free side.
    pull([5343],(-13.,-14.,6.),123.)
    pull([5635,6653],(17.,10.,6.),125.)
    pull([6163,7000],(-6.,-13.,-3.),73.)
    pull([6183],(10.,8.,-2.),83.)
    pull([6108],(7.,-5.,4.),82.)
    pull([6727,7047],(8.,-15.,3.),107.)
    pull([7305,7651],(11.,5.,-4.),99.)
    pull([7361],(-9.,14.,3.),88.)
    pull([8350],(5.,-8.,-12.),64.)
    pull([8387],(-8.,8.,10.),70.)
    pull([8306],(-5.,8.,7.),60.)
    pull([8417],(7.,-14.,-9.),64.)
    bpy.ops.object.mode_set(mode='OBJECT')

def _hem(index):
    # The reverse folds under two tears ran through the outer fabric on
    # the original garment. Select just those lining vertices, along with
    # their existing folded edge. The corrections are in millimetres.
    outer,inside,edge=(index[k] for k in (483,484,487))
    _active([outer,inside,edge])
    def nudge(pieces,rows,columns,step):
        bpy.ops.mesh.select_all(action='DESELECT')
        for ob in pieces:
            bm=bmesh.from_edit_mesh(ob.data)
            bm.verts.ensure_lookup_table()
            for row in rows:
                for col in columns:bm.verts[row*169+col].select_set(True)
            bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
        if 49 in rows:
            bm=bmesh.from_edit_mesh(edge.data)
            bm.verts.ensure_lookup_table()
            for ob in pieces:
                for col in columns:
                    bm.verts[(169 if ob==inside else 0)+col].select_set(True)
            bmesh.update_edit_mesh(edge.data,loop_triangles=False,destructive=False)
        bpy.ops.transform.translate(value=Vector(step)*.001,orient_type='GLOBAL',
           use_proportional_edit=False,snap=False,mirror=False)
    nudge([inside],range(43,45),[6,7],(1.98,1.05,.24))
    nudge([inside],range(45,50),[6,7],(4.27,1.62,.24))
    nudge([inside],range(46,50),[152,153],(-2.37,1.62,.44))
    nudge([inside],range(46,50),[151],(-.82,.91,.24))
    # Smooth selected tangles of the existing lining. Both layers are
    # edited in place, then the old folded edge is snapped to its seams.
    bpy.ops.mesh.select_all(action='DESELECT')
    for ob in (outer,inside):
        bm=bmesh.from_edit_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        for row in range(40,50):
            for c in (*range(2,12),*range(20,27),*range(148,158)):
                bm.verts[row*169+c].select_set(True)
        bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    bpy.ops.mesh.vertices_smooth(factor=.68,repeat=5)
    bpy.ops.mesh.select_all(action='DESELECT')
    for ob in (outer,inside):
        bm=bmesh.from_edit_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        for row in range(40,50):
            for c in range(3,12):
                bm.verts[row*169+c].select_set(True)
        bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    bpy.ops.mesh.vertices_smooth(factor=.86,repeat=11)
    border=bmesh.from_edit_mesh(edge.data)
    border.verts.ensure_lookup_table()
    for ob,base in ((outer,0),(inside,169)):
        bm=bmesh.from_edit_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        for k in (*range(2,12),*range(20,27),*range(148,158)):
            border.verts[base+k].co=bm.verts[8281+k].co
    bmesh.update_edit_mesh(edge.data,loop_triangles=False,destructive=False)
    # Separate the two near-coincident edge loops behind the left hip.
    nudge([outer,inside],range(10,50),[136],(-.34,.31,-.36))
    nudge([outer,inside],range(10,50),[137],(.57,-.61,-1.22))
    nudge([outer,inside],range(18,38),[155],(-.04,.487,0.))
    nudge([outer,inside],range(18,38),[156],(.04,-.472,0.))
    bpy.ops.mesh.select_all(action='DESELECT')
    for ob in (outer,inside):
        bm=bmesh.from_edit_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        for row in range(36,48):
            for c in (*range(84,94),*range(135,140)):
                bm.verts[row*169+c].select_set(True)
        bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    bpy.ops.mesh.vertices_smooth(factor=.56,repeat=1)
    bpy.ops.object.mode_set(mode='OBJECT')

def _press(ob):
    # Quiet the top edge while the arm lifts. Transfer a little weight
    # from the original moving flap to the existing chest anchor.
    _active([ob])
    bm=bmesh.from_edit_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    deform=bm.verts.layers.deform.active
    chest=ob.vertex_groups['Chest'].index
    pulls=[(3,.29),(4,.41),(5,.5),(6,.55),(7,.57),(8,.58),(9,.57),
           (10,.55),(11,.49),(12,.38),(13,.25),(14,.13),(15,.05)]
    width=ob['stations'][1]
    for group in ('Mantle.R','Mantle.L'):
        if group not in ob.vertex_groups:continue
        arm=ob.vertex_groups[group].index
        for row,mix in pulls:
            for j in range(row*width,(row+1)*width):
                layer=bm.verts[j][deform]
                w=layer.get(arm,0.)*mix
                if w>0:
                    layer[arm]-=w
                    layer[chest]=layer.get(chest,0.)+w
    bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    bpy.ops.object.mode_set(mode='OBJECT')

def apply():
    ctx=bpy.context
    assert ctx.mode=='OBJECT','Switch to Object mode first'
    index={o.get('serial'):o for o in ctx.scene.objects if o.type=='MESH'}
    expected={161:('Shoulder • deltoid',675),278:('Shoulder • deltoid R',675),
       483:('Mantle • folding planes',8450),484:('Mantle • wine lining',8450),
       485:('Mantle • folded edge',338),486:('Mantle • turned opening',200),
       487:('Mantle • folded edge',338),488:('Mantle • turned opening',200)}
    counts={}
    for key,(tag,count) in expected.items():
        o=index[key]
        assert tag in o.name and len(o.data.vertices)==count and not o.hide_get(),o.name
        assert len(o.modifiers)>0 and o.modifiers[0].type=='ARMATURE',o.name
        m=o.data
        counts[key]=(len(m.vertices),len(m.edges),len(m.polygons))
    # Refuse double application, including after saving under another name.
    check=index[483].data.vertices[5239].co
    assert (check-Vector((-.220,.093,.642))).length<.002,'Different paint session or edited drape'
    old=list(ctx.selected_objects)
    active=ctx.view_layer.objects.active
    s=ctx.tool_settings
    state=(s.mesh_select_mode[:],s.use_mesh_automerge,s.use_proportional_edit,
           s.proportional_size,s.proportional_edit_falloff,s.use_proportional_connected,s.use_proportional_projected)
    s.use_mesh_automerge=False
    try:
        _deltoid(index[161],1)
        _deltoid(index[278],-1)
        _drape([index[i] for i in range(483,489)])
        _hem(index)
        for i in (483,484,486,488):_press(index[i])
    finally:
        if ctx.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
        (s.mesh_select_mode,s.use_mesh_automerge,s.use_proportional_edit,
           s.proportional_size,s.proportional_edit_falloff,s.use_proportional_connected,s.use_proportional_projected)=state
        bpy.ops.object.select_all(action='DESELECT')
        for o in old:o.select_set(True)
        ctx.view_layer.objects.active=active
        ctx.view_layer.update()
    for key,c in counts.items():
        m=index[key].data
        assert c==(len(m.vertices),len(m.edges),len(m.polygons)),index[key].name
    print('Reg: edited',len(counts),'original objects in memory. Topology unchanged.',flush=True)
