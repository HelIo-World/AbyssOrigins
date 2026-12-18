"""Verify the authored walking areas against exported triangles in both LODs.
Run in Blender background mode. No playtest input or desktop capture.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project/'Art'/'Goblet'))
from Workshop import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter


def live_lanes():
    # Exercise rounded ends and the *exact* widths selected by FourthGround.
    # Derive the segments from the production data; no asset or C# is modified.
    import re
    code=(project/'Assets'/'Moss'/'Reach'/'FourthGround.cs').read_text('utf-8-sig')
    lodge=code.split('float Lodge(')[1].split('static float WalkHeight')[0]
    fields=re.findall(r'float\s+(\w+)\s*=\s*Lane\(x,\s*z,([^)]*)\)',lodge)
    terrain=(project/'Assets'/'Moss'/'Reach'/'Descent.cs').read_text('utf-8-sig')
    # On the shelter's flat district, the open rock beneath the bridge
    # simplifies exactly to this profile until z=11. The width and scatter
    # factors are constant there. Refuse to assume this after a route edit.
    for key in ('4.59f*Fade(6.8f,10.36f,z)','Near(x,0,19,34)*Fade(-16,-10,z)',
                'x*x*(3-2*x)','Square(Hut,14,3.95f)','roll*Fade(11,16,z)'):
        assert key in terrain,'Review shelter ramp in Descent.Rise'
    assert len(fields)>=6,'Check FourthGround.Lodge format'
    assert '3.95f/5.6f' in code and '(q.y-6.95f)/3.35f' in code,'Check walk height'
    points=[]
    for key,series in fields:
        x0,z0,x1,z1,half=(float(t.strip().rstrip('f')) for t in series.split(','))
        start=np.array([x0,z0])
        end=np.array([x1,z1])
        tangent=norm(end-start)
        lateral=np.array([-tangent[1],tangent[0]])
        seg=[]
        for center in np.linspace(start,end,1+int(np.ceil(np.linalg.norm(end-start)/.05))):
            for off in np.linspace(-half,half,1+int(np.ceil(half/.034))*2):
                seg.append(center+off*lateral)
        # Include the semicircular endcaps that are not part of the simple
        # proposed walking strip. Terrain beyond either ramp is measured by
        # the parent trail test, not the two local mesh records.
        for tip,direction in ((start,-1.),(end,1.)):
            for angle in np.linspace(-pi*.5,pi*.5,45):
                for radius in np.linspace(half*.25,half,4):
                    seg.append(tip+radius*(direction*cos(angle)*tangent+sin(angle)*lateral))
        for x,z in seg:
            if z< -5.6 or z>10.54:continue
            floor=z*3.95/5.6 if z<0 else .64*np.clip((z-6.95)/3.35,.0,1.)
            role=('ladder' if z<0 else 'bridge' if z>6.95 else 'rear' if z>4.2 else
                  'bedroom' if x<-.6 else 'kitchen' if x>.6 else 'main')
            points.append((x,z,floor,role))
    return points

def usable(name):
    if name=="Hideout" and "--live" in sys.argv:return live_lanes()
    if name=='Shallow':
        a,z=np.mgrid[-9.:9.001:.108,-11.:11.001:.108]
        inside=(a*a+z*z<=81.)|((np.abs(a)<=1.75)&(np.abs(z)<=11.))
        t=np.linspace(0,TAU,480,endpoint=False)
        l=np.linspace(-1.75,1.75,71)
        x1=np.r_[a[inside],9*np.sin(t),l,l]
        z1=np.r_[z[inside],9*np.cos(t),11.+l*0,-11.+l*0]
        return np.column_stack([x1,z1])
    points=[]
    # Sample explicitly along the same ramps as the parent locomotion solver.
    # Axis samples are dense enough to bound the .25 m walking capsule.
    for q0,q1,half,role in [
        ((.0,-3.95,-5.6),(.0,.0,.0),.43,'ladder'),
        ((.0,.0,.0),(.0,.0,4.2),.30,'main'),
        ((.0,.0,4.2),(1.5,.0,5.69),.30,'rear'),
        ((1.5,.0,5.69),(2.68,.0,6.95),.30,'rear'),
        ((2.68,.0,6.95),(5.80,.64,10.30),.48,'bridge'),
        ((.0,.0,3.55),(-2.52,.0,3.55),.20,'bedroom'),
        ((.0,.0,3.55),(5.5,.0,3.55),.20,'kitchen')]:
        a,b=np.array(q0),np.array(q1)
        lateral=norm(np.cross(b-a,UP))
        for center in np.linspace(a,b,1+int(np.ceil(np.linalg.norm(b-a)/.063))):
            for off in np.linspace(-half,half,int(np.ceil(half/.038))*2+1):
                p=center+off*lateral
                points.append((p[0],p[2],p[1],role))
    return points
def proof(name,far,source=False):
    label=name+('Far' if far else '')
    parts=actor(name,far)
    count=np.cumsum([0]+[len(triangles(o['f'])) for o in parts])
    if source:
        offs=np.cumsum([0]+[len(o['p']) for o in parts])
        P=np.vstack([space(o) for o in parts]);F=np.vstack([triangles(o['f'])+offset for o,offset in zip(parts,offs)])
    else:
        with (DEST/(label+'.meshbin')).open('rb') as f:
            magic,n,m,stride=struct.unpack('<4sIII',f.read(16))
            assert magic==b'MSH1' and stride==40 and m==count[-1]
            P=np.fromfile(f,dtype=vertex,count=n)['position']
            F=np.fromfile(f,dtype='<i4').reshape(-1,3)
    def identify(i):
        if i is None:return 'missing'
        k=np.searchsorted(count,i,side='right')-1
        return parts[k]['group']+' · '+parts[k]['name']
    r=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    # Separate surveyed ground surfaces, rung tops and mats from the body
    # solver. Check all the woodwork around these surfaces, including curtain.
    def omit(o):
        if name=='Shallow':return False
        if o['group'].startswith('02 ') or o['group'].startswith('12 '):return True
        return o['name'].startswith(('Ladder stringer','Landing','Weathered rung','Reclaimed corner',
                 'Peg','Rootway','Turf on tread','Side deck','Salvage','Hand-pieced','Piping','Outer braid',
                 'Velvet tab','Braided bridge root','Reed cushion'))
    if name=='Shallow':mask=P[F,1].max(axis=1)>.03
    else:mask=np.repeat(np.array([not omit(o) for o in parts],bool),np.diff(count))
    if name=='Hideout':
        # The new rug seams are part of the floor. Exclude the stitching only
        # where all three corners sit within the walkable mat thickness.
        seams=np.repeat(np.array([o['name']=='Embroidery' for o in parts],bool),np.diff(count))
        mask &= ~(seams & (P[F,1].max(axis=1)<.055))
    ids=np.where(mask)[0]
    solid=BVHTree.FromPolygons(P.tolist(),F[mask].tolist(),all_triangles=True)
    path=usable(name)
    if name=='Shallow':path=[(x,z,0.,'disk') for x,z in path]
    highest=-999.;lowest=999.;badFloor=Counter();intrusions=Counter()
    minDistance=100.
    bad=[];door=[];regions={}
    for x,z,floor,role in path:
        stats=regions.setdefault(role,dict(n=0,radius=.43,high=-100.,low=100.,plankTicks=0))
        stats['n']+=1
        anchor,_,idx,dist=r.ray_cast(Vector((x,floor+1.67,z)),Vector((0,-1,0)),2.38)
        # Narrow gaps between successive rungs are intended. For these, verify
        # that the foot is supported by an adjacent rung in a 0.23 m sphere.
        if role=='ladder' and (anchor is None or abs(anchor.y-floor)>.195):
            foot,nr,jd,d0=r.find_nearest(Vector((x,floor+.015,z)),.221)
            if foot is not None and abs(foot.y-floor)<.212 and jd is not None:
                anchor=foot;idx=jd;stats['plankTicks']+=1
        if '--live' in args and role=='bridge':
            # Sample the ground beneath the bridge as well as the bridge
            # itself. Count the places where soil is higher than the deck.
            blend=np.clip((z-6.8)/(10.36-6.8),0.,1.)
            mesa=4.59*(blend*blend*(3.-2.*blend))-3.95
            if anchor is None or mesa>anchor.y:
                anchor=Vector((x,mesa,z));idx=None
                stats['soil']=stats.get('soil',0)+1
        dmax={'ladder':.22,'bridge':.106,'main':.079,'kitchen':.092,'bedroom':.076,
              'rear':.091,'disk':.035}[role]
        if anchor is None or abs(anchor.y-floor)>dmax:
            badFloor[identify(idx)]+=1
            if len(bad)<10:bad.append([round(float(x),3),round(float(z),3),round(float(anchor.y-floor),4) if anchor is not None else None,role,identify(idx)])
        if anchor is not None:
            highest=max(highest,anchor.y);lowest=min(lowest,anchor.y)
            stats['high']=max(stats['high'],round(float(anchor.y-floor),4))
            stats['low']=min(stats['low'],round(float(anchor.y-floor),4))
        levels=np.linspace(.25,1.60,17) if name=='Hideout' else np.linspace(.25,1.60,10)
        for y in levels:
            pt,_,idx,d=solid.find_nearest(Vector((x,y+floor,z)),.43)
            if d is not None:
                minDistance=min(minDistance,d)
                stats['radius']=min(stats['radius'],d)
                if d<.25:
                    key=identify(ids[idx])
                    intrusions[key]+=1
                    if intrusions[key]<4 and len(door)<30:door.append([key,round(float(x),3),round(float(z),3),round(float(y),3),round(d,3),role])
    result=dict(samples=len(path),floor=[round(lowest,5),round(highest,5)],radius=minDistance,regions=regions,
                missed=dict(badFloor),clashes=dict(intrusions),floorPoints=bad,collisions=door)
    print('SURVEY',label,json.dumps(result,ensure_ascii=False),flush=True)
    return result

args=sys.argv[sys.argv.index('--')+1:]
models=[q for q in args if not q.startswith('-')] or ['Shallow','Hideout']
table={name+('Far' if far else ''):proof(name,far,'--draft' in args) for name in models for far in (False,True)}
(PROOF/('livecaps.json' if '--live' in args else 'clearance_draft.json' if '--draft' in args else 'clearance.json')).write_text(json.dumps(table,ensure_ascii=False,indent=2),'utf-8')
if '--strict' in args:
    assert all(not (o['missed'] or o['clashes']) for o in table.values())
