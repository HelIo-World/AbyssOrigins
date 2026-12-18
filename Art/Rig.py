"""Bind the production Traveler in place. Distances are in metres in the bind
skeleton. Artist mesh construction data uses x-right, y-down, z-forward in mm.
Run in Blender with -- --install for the one-off master change, or with no
arguments to verify the bind and derive the per-LOD streams from the master.
The Unity pose graph is relative to aligned rest axes, not bone roll.
"""
from pathlib import Path
import sys,struct,hashlib,json
from collections import defaultdict,Counter
import bpy,numpy as np
from mathutils import Vector
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
from Form import data,world,OUT,vertex,soft,mix
import Traveler,Visage,Levels,GuardSource

arm='Wayfarer'
bones=[]
index={}
def bone(name,parent,head,end):
    index[name]=len(bones)
    bones.append(dict(label=name,parent=index[parent] if parent else -1,
                      at=np.asarray(head)*.001,end=np.asarray(end)*.001))

def chain():
    bone('Seat',None,[0,330,6],[0,472,6])
    bone('Waist','Seat',[0,472,6],[0,586,6])
    bone('Ribs','Waist',[0,586,6],[0,666,5])
    bone('Neck','Ribs',[0,666,5],[0,712,4])
    bone('Head','Neck',[0,712,4],[0,892,19])
    bone('Fleece','Ribs',[0,699,108],[0,482,134])
    bone('FleeceEnd','Fleece',[0,482,134],[0,267,142])
    bone('Tail','Seat',[0,229,105],[-146,150,149])
    bone('TailEnd','Tail',[-146,150,149],[-308,180,128])
    for s,h in [(-1,'.L'),(1,'.R')]:
        # .L and .R are screen sides in the front costume plate.
        def link(label,parent,a,b):
            bone(label+h,parent+h if parent+h in index else parent,[s*a[0],*a[1:]],[s*b[0],*b[1:]])
        link('Hip','Seat',[87,341,6],[90,198,-27])
        link('Knee','Hip',[90,198,-27],[89,60,0])
        link('Ankle','Knee',[89,60,0],[89,18,-92])
        link('Clavicle','Ribs',[20,652,6],[57,652,-19])
        link('Arm','Clavicle',[57,652,-19],[116.9,510,-72.1])
        link('Elbow','Arm',[116.9,510,-72.1],[146.6,438,-110.75])
        link('Paw','Elbow',[146.6,438,-110.75],[178.6,358.9,-149.3])
        if s<0:
            link('Ear','Head',[103,903,45],[159,1053,45])
            link('EarTip','Ear',[159,1053,45],[196,1171,76])
        else:
            link('Ear','Head',[89,905,37],[71,1048,56])
            link('EarTip','Ear',[71,1048,56],[43,1208,95])
        link('Lock','Head',[98,795,-89],[136,624,-122])
        link('Tress','Lock',[136,624,-122],[221,449,-139])
        link('Cord','Tress',[221,449,-139],[261,305,-141])
        link('Drop','Cord',[261,305,-141],[261,239,-141])
        link('Satchel','Seat',[197,325,-76],[224,212,-54])
    # Soft-fold drivers for voluminous breeches. The knee is inside the garment,
    # not the rotation pivot of the whole outer fabric shell.
    for s,h in [(-1,'.L'),(1,'.R')]:
        bone('Volume'+h,'Seat',[89*s,208,0],[89*s,126,0])
        bone('Wrap'+h,'Volume'+h,[89*s,126,0],[89*s,60,0])

def artist_weights(o):
    name=o['name']
    group=int(o['group'][:2])
    x,y,z=o['p'].T
    side=1 if x.mean()>=0 else -1
    h='.R' if side==1 else '.L'
    n=len(x)
    w=np.zeros((n,len(bones)),dtype=float)
    def add(id,k=1.):
        col=index[id+h] if id+h in index else index[id]
        w[:,col]+=k
    def joints(labels,weights):
        left=1.
        for id,k in zip(labels,weights):
            add(id,left*(1-k))
            left=left*k
        add(labels[-1],left)
    if name=='Neck • inset':
        joints(['Ribs','Neck','Head'],[soft(557,526,y),soft(539,504,y)])
    elif name=='Tail':
        joints(['Seat','Tail','TailEnd'],[soft(8,83,-x)+0*y,soft(89,201,-x)])
    elif group==2:
        joints(['Head','Ear','EarTip'],[soft(314,246,y),soft(222,119,y)])
    elif group==10:
        add('Drop')
    elif name.startswith(('Sidelock','Silk filament','Loose curl')):
        # Neighbouring lock lines and the core use the same four longitudinal bands.
        joints(['Head','Lock','Tress','Cord','Drop'],
               [soft(403,488,y),soft(516,674,y),soft(694,833,y),soft(868,912,y)])
    elif group in (1,3,4,11,12):
        add('Head')
    elif group==5:
        if name.startswith('Soft arm'):
            # All weights are by arc station, not height. The middle driver
            # rolls around the flexion crease as the forepaw turns up.
            u=o['uv'][:,1]
            arc=np.where(u<.46,187.*(u/.46-1.),177.4*(u-.46)/.54)
            joints(['Ribs','Clavicle','Arm','Elbow','Paw'],
                [soft(-187.,-153.,arc),soft(-164.,-102.,arc),
                 soft(-109.,10.,arc),soft(-13.,103.,arc)])
            # The socket rim is welded in pose space. A vertex on either
            # side of the shoulder contour must quantize to the same weights.
            arm=w.copy()
            w[:]=0.
            joints(['Seat','Waist','Ribs','Neck'],[soft(853,728,y),soft(720,584,y),soft(576,493,y)*.34])
            w[:]=mix(w,arm,soft(0.,.15,u)[:,None])
        elif name.startswith(('Palm pad','Pearl claw','Claw shine')):
            add('Paw')
        else:
            joints(['Seat','Waist','Ribs','Neck'],[soft(853,728,y),soft(720,584,y),soft(576,493,y)*.34])
    elif group in (6,7):
        # The leather attaches high to the shoulders. The fur underneath can lag
        # the torso. All trim shares the field to keep seams together.
        amount=.26 if group==7 else .75
        head=.425*soft(558,436,y)
        follow=soft(501,664,y)*amount
        end=soft(658,853,y)
        add('Head',head);add('Ribs',1.-head-follow)
        add('Fleece',follow*(1-end));add('FleeceEnd',follow*end)
    elif group==8:
        add('Waist',.72*soft(876,711,y))
        add('Seat',1.-.72*soft(876,711,y))
    elif group==9:
        if name.startswith(('Foot','Toe split','Gathered ankle','Folded ankle')):add('Ankle')
        else:
            # Preserve the shared central seam, opening up the two cuff volumes below.
            split=soft(-2,71,abs(x))+soft(1054,1121,y)*(1.-soft(-2,71,abs(x)))
            joints(['Seat','Volume','Wrap','Ankle'],
                [soft(893,1039,y)*split,soft(1019,1120,y),soft(1093,1147,y)])
            if name.startswith(('Trousers','Leg wrap')):
                # Quantization must not split the shared fold down the centre.
                common=np.abs(x)<.001
                w[common]=0.
                w[common,index['Seat']]=1.
    elif group==13:add('Satchel')
    else:raise ValueError((name,group))
    assert np.allclose(w.sum(1),1.) and w.min()>=-1e-7 and w.max()<=1.001,(name,np.min(w),np.max(w))
    return w

def morph(o):
    """True lid closure and closed-mouth targets. Chin and cheek outline do not move."""
    p=o['p']
    x,y,z=p.T
    name=o['name']
    group=int(o['group'][:2])
    S=1 if x.mean()>0 else -1
    to=p.copy()
    flag=0
    if name.startswith(('Eye ','Upper lid','Lid turnover','Lower lid','Corner','Ash brow')):
        flag=1
        u=np.clip((abs(x)-37.6)/46.1,0,1)
        Y=443.45+2.21*u+3.07*np.sin(np.pi*u)+.7*S
        Z=Traveler.depth
        if name.startswith('Eye '):
            u=o['aux'][:,0]
            to[:,0]=(37.6+46.1*u)*S
            to[:,1]=443.45+2.21*u+3.07*np.sin(np.pi*u)+.7*S
            to[:,2]=Z(to[:,0],to[:,1])-.36
        elif name.startswith(('Lower lid','Corner ','Lid turnover')) and not name.startswith('Corner curl'):
            to[:,1]=Y;to[:,2]=Z(x,Y)-1.3
        elif name.startswith('Ash brow'):
            to[:,1]+=1.63
            to[:,2]+=Z(x,to[:,1])-Z(x,y)
        elif name.startswith('Upper'):
            u=np.clip((abs(x)-37.6)/47.,0,1)
            up=423.82+3.7*u-6.75*np.sin(np.pi*u)**.83+.7*S
            to[:,1]=Y+(y-up)*.872
            to[:,2]+=Z(x,to[:,1])-Z(x,y)+.2
        else:
            mid=Y+(y-424.6)*.483+.63*soft(83,89,abs(x))
            to[:,1]=mid
            to[:,2]+=Z(x,mid)-Z(x,y)-1.03-1.21*soft(422,419,y)
    elif group==11 or name=='Face • split lip topology':
        flag=2
        u=x/26.18
        top,low=Visage.profile(u)
        # Curve through the two corners and keep the characteristic little peak.
        mid=497.+4.31*np.maximum(.0,1-u*u)-1.84*np.exp(-(u/.199)**2)
        Z=Traveler.depth
        if group==1:
            isUpper=y<=(top+low)*.5
            reach=soft(478,top,y)*soft(526.4,low,y)*(abs(x)<26.18)*soft(64,87,z)
            to[:,1]+=np.where(isUpper,mid-top,mid-low)*reach
            to[:,2]+=(Z(x,to[:,1])-Z(x,y))*reach.clip(0.,1.)**.21
        elif name.startswith('Lip fold'):
            # Translate each entire round knot. Off-axis vertices cannot be
            # evaluated individually near the vertical mouth corners.
            cent=p.reshape(-1,7,3).mean(1).repeat(7,axis=0)
            a,b,c=cent.T
            target=497.+4.31*np.maximum(0.,1-(a/26.18)**2)-1.84*np.exp(-(a/5.21)**2)
            to[:,1]=target+(y-b)*.835
            to[:,2]=Z(a,target)+.674+(z-c)*.82
        elif not name.startswith('Raised'):
            to[:,1]=mid+.043*(y-mid)
            to[:,2]=Z(x,to[:,1])-.91-.5*soft(26,14,abs(x))
    return flag,world(to)-world(p)

def packweights(w):
    ids=np.argsort(-w,axis=1,kind='stable')[:,:4]
    selected=np.take_along_axis(w,ids,1)
    selected/=selected.sum(axis=1,keepdims=True)
    values=np.rint(selected*255).astype(int)
    values[:,0]+=255-values.sum(1)
    assert values.min()>=0 and values.max()<=255
    return np.concatenate([ids,values],axis=1).astype('u1')

def new_skeleton():
    skeleton=bpy.data.armatures.new(arm)
    obj=bpy.data.objects.new(arm,skeleton)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True);obj.show_in_front=True;skeleton.display_type='OCTAHEDRAL'
    bpy.ops.object.mode_set(mode='EDIT')
    for b in bones:
        item=skeleton.edit_bones.new(b['label'])
        item.head=Vector(b['at'][[0,2,1]]);item.tail=Vector(b['end'][[0,2,1]])
        if b['parent']>=0:
            item.parent=skeleton.edit_bones[bones[b['parent']]['label']]
            item.use_connect=(item.head-item.parent.tail).length<.000001
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in bones:
        k=b['label']
        if '.' in k:skeleton.bones[k].color.palette='THEME04' if k.endswith('.R') else 'THEME03'
    return obj

def bake(o,obj,skeleton):
    packed=packweights(artist_weights(o))
    for label,b in index.items():
        union=packed[:,:4]==b
        allweights=np.sum(union*packed[:,4:],axis=1)
        used=np.unique(allweights)
        if used[-1]==0:continue
        slot=obj.vertex_groups.new(name=label)
        for weight in used:
            if weight:slot.add(np.where(allweights==weight)[0].tolist(),weight/255.,'REPLACE')
    mod=obj.modifiers.new(arm,'ARMATURE')
    mod.object=skeleton
    obj.parent=skeleton
    tag,delta=morph(o)
    if tag and np.max(np.abs(delta))>1.e-7:
        obj.shape_key_add(name='Basis')
        block=obj.shape_key_add(name='Blink' if tag==1 else 'SmileRest')
        closed=world(o['p'])+delta
        block.data.foreach_set('co',np.ascontiguousarray(closed[:,[0,2,1]]).ravel())

def from_master(o,obj):
    n=len(o['p'])
    data=np.zeros((n,len(index)))
    mapping={v.index:index[v.name] for v in obj.vertex_groups if v.name in index}
    for v in obj.data.vertices:
        for paint in v.groups:
            if paint.group in mapping:data[v.index,mapping[paint.group]]=paint.weight
    assert np.allclose(data.sum(1),1.,atol=1e-4),obj.name
    packed=packweights(data)
    values=np.zeros((n,4),dtype='<f2')
    if obj.data.shape_keys:
        keys=obj.data.shape_keys.key_blocks
        for tag,label in [(1,'Blink'),(2,'SmileRest')]:
            if label not in keys:continue
            raw=np.empty((n,3),'f')
            keys[label].data.foreach_get('co',raw.ravel())
            values[:,:3]=raw[:,[0,2,1]]-world(o['p'])
            values[:,3]=tag
    assert np.isfinite(values).all()
    return np.concatenate([packed,values.view('u1')],1)

def stream(fname,base,parts,weights):
    # LOD simplification selects original knots. Refuse unrelated surfaces.
    path=OUT/(fname+'.meshbin')
    with open(path,'rb') as io:
        tag,n,tris,stride=struct.unpack('<4sIII',io.read(16))
        assert tag==b'MSH1' and stride==40
        raw=np.fromfile(io,vertex,count=n)
    assert 0<len(parts)<=len(base)
    offset=0;output=[]
    for b in parts:
        j=b['masterPiece']
        a,local=base[j],weights[j]
        m=len(b['p'])
        p=world(b['p'])
        assert b['name']==a['name']
        assert np.array_equal(p,raw['position'][offset:offset+m]),(fname,offset,b['name'])
        if len(a['p'])!=m:
            tbl={row.tobytes():j for j,row in enumerate(world(a['p']))}
            local=local[[tbl[row.tobytes()] for row in p]]
        output.append(local)
        offset+=m
    assert offset==n
    record=np.concatenate(output)
    assert record.shape==(n,16) and np.all(record[:,4:8].sum(1)==255)
    sig=hashlib.sha256(path.read_bytes()[16:16+n*40]).digest()
    name=OUT/(fname+'Binding.bytes')
    name.write_bytes(struct.pack('<4sII',b'BND1',n,len(bones))+sig+record.tobytes())
    print('ORIGIN rig',fname,n,tris,len(bones),flush=True)
    return dict(name=fname,vertices=n,faces=tris,sha256=sig.hex())

def go(assembled=False):
    install=assembled or '--install' in sys.argv
    if not assembled:Traveler.assemble()
    base=list(data)
    for j,o in enumerate(base):o['masterPiece']=j
    chain()
    path=folder/'Traveler.blend'
    original=GuardSource.check('Traveler',base)
    pin='--pin-centre' in sys.argv
    if pin and (install or original['sha256']!='6073095657ce046a757a59056d27fce36c3df49b2f3597e5f95a9c940c1410fc'):
        raise ValueError('Only pin the inspected, unchanged master')
    vertices=0
    lookup=defaultdict(list)
    for obj in bpy.context.scene.objects:
        if obj.type=='MESH':
            p=np.empty((len(obj.data.vertices),3),'f')
            obj.data.vertices.foreach_get('co',p.ravel())
            lookup[GuardSource.geom(p)].append(obj)
    skeleton=bpy.data.objects.get(arm)
    if install:
        if skeleton or any(o.vertex_groups or o.data.shape_keys for o in bpy.context.scene.objects if o.type=='MESH'):
            raise ValueError('Existing bind / sculpt, preserve edits')
        skeleton=new_skeleton()
    if not skeleton:raise RuntimeError('Run --install once')
    for b in bones:
        source=skeleton.data.bones[b['label']]
        b['at']=np.asarray(source.head_local)[[0,2,1]]
        b['end']=np.asarray(source.tail_local)[[0,2,1]]
        assert (source.parent.name if source.parent else None)==(bones[b['parent']]['label'] if b['parent']>=0 else None)
    weights=[]
    for o in base:
        key=GuardSource.geom(world(o['p'])[:,[0,2,1]])
        obj=lookup[key].pop()
        if install:bake(o,obj,skeleton)
        assert any(m.type=='ARMATURE' and m.object==skeleton for m in obj.modifiers)
        if pin and o['name'].startswith(('Trousers','Leg wrap')):
            common=np.where(np.abs(o['p'][:,0])<.001)[0].tolist()
            for group in obj.vertex_groups:
                if group.name!='Seat':group.remove(common)
            obj.vertex_groups['Seat'].add(common,1.,'REPLACE')
            vertices+=len(common)
        weights.append(from_master(o,obj))
    if pin:
        print('ORIGIN central seam',vertices,flush=True)
        assert vertices==104
    reports=[]
    for level,name in enumerate(['Traveler','TravelerWalk','TravelerHill']):
        part=base if not level else Levels.decimate(base,level-1)
        reports.append(stream(name,base,part,weights))
    info=dict(meshes=reports,bones=bones,objects=len(weights),
        shapeKeys=sum(bool(o.data.shape_keys) for o in bpy.context.scene.objects if o.type=='MESH'))
    chart=folder/'Bind.json'
    chart.write_text(json.dumps(info,indent=2,default=lambda v:v.tolist()),encoding='utf8')
    if install or pin:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print('ORIGIN master weights',len(weights),'objects',len(bones),'bones',info['shapeKeys'],'shaped')
if __name__=='__main__':go()

