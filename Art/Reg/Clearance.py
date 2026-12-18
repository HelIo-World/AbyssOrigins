"""Geometry intersections on recorded RegMotion frames, with world dimensions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Act import *
from mathutils.bvhtree import BVHTree
def family(o):
    g=o['group'];n=o['name']
    if '--digits' in sys.argv:
        if g!=HAND:return
        if 'Finger ' in n:return 'finger'+n.split('Finger ')[1].split(' ')[0]+n.split(' / ')[1][0]
        if 'Palm ' in n and 'mortise' not in n:return 'plate'
        if 'Thumb ' in n and 'root' not in n:return 'thumb'
        return
    if g==CAPE and ('folding planes' in n or '--lined' in sys.argv):return 'cape'
    if g==HAIR and '--locks' in sys.argv:return 'hair'
    if g==HEAD and '--locks' in sys.argv:return 'jaw'
    if g==TAPE:return 'braid'
    if g==PANT:return 'leg'
    if g==BODY:return 'body'
    if g==SHIN:return 'boot'
    if g==HAND:return 'hand'
    if g==RING:return 'ring'
    if g==BELT:return 'belt'
    if g==SLEEVE:
        if 'Forearm' in n or 'Knurl' in n:return 'fore'
        if 'Shoulder' in n:return 'skin'
        return 'arm'
def prepare_groups():
    groups={}
    for o in data:
        family_name=family(o)
        if not family_name:continue
        grp=groups.setdefault(family_name,dict(p=[],f=[],indices=[],n=0))
        grp['p'].append(o)
        F=triangles(o['f'])
        grp['f'].append(F+grp['n'])
        grp['indices'].extend([o['name']]*len(F))
        grp['n']+=len(o['p'])
    for g in groups.values():
        g['f']=np.concatenate(g['f'])
        g['faces']=g['f'].tolist()
        g['packet']=dict(p=np.concatenate([o['p'] for o in g['p']]),
            binding=np.concatenate([o['binding'] for o in g['p']]))
        g['uv']=np.concatenate([o['uv'] for o in g['p']])
    return groups
def cut(groups,frame):
    pairs=arg('--pairs','').split(',')
    focus={family for pair in pairs if pair for family in pair.split('-')}
    for family_name,g in groups.items():
        if focus and family_name not in focus:continue
        pos=frame.posed(g['packet'])
        g['pos']=pos
        g['tree']=BVHTree.FromPolygons(pos.tolist(),g['faces'],all_triangles=True,epsilon=.001*float(arg('--guard','0')))
    tests={'cape':['leg','arm','skin','fore','hand','boot','body','belt'],
        'braid':['leg','fore','hand','arm','skin','boot','body','belt'],
        'hand':['leg','belt','boot'],'fore':['leg','belt'],'ring':['skin']}
    if '--locks' in sys.argv:
        tests={'ring':['hair','jaw'],'cape':['hair','jaw']}
    if '--digits' in sys.argv:
        tips=['finger%d%d'%(i,j) for i in range(1,5) for j in (2,3)]
        tests={'plate':tips,'thumb':tips}
        tests.update({'finger%d3'%i:['finger%d%d'%(i+1,j) for j in range(1,4)] for i in range(1,4)})
    report={}
    for a,partners in tests.items():
        for b in partners:
            if focus and a+'-'+b not in pairs:continue
            g=groups[a];h=groups[b]
            hits=g['tree'].overlap(h['tree'])
            if not hits:continue
            idx=np.array(hits)
            v=h['pos'][h['f'][np.unique(idx[:,1])]].mean(1)*1000.
            # Report each side independently; front view negative-X first.
            side={}
            for cut,label in ((v[:,0]<0,'R'),(v[:,0]>=0,'L')):
                if not cut.any():continue
                patch=v[cut]
                side[label]=dict(n=int(cut.sum()),lo=patch.min(0).round(),hi=patch.max(0).round())
            area=g['f'][np.unique(idx[:,0])]
            uv=g['uv'][area].mean(1)
            p=g['packet']['p'][area].mean(1)
            report[a+'-'+b]=dict(n=len(hits),where=side,parts=sorted(set(h['indices'][j] for j in idx[:,1])),
                support=sorted(set(g['indices'][j] for j in idx[:,0])),
                brief=[p.mean(0).round(2),uv.mean(0).round(3)])
    return report
def main():
    prepare()
    groups=prepare_groups()
    results={}
    step=int(arg('--step','9'))
    for name in arg('--poses','still,hello,amble,sprint,hillside,pivot').split(','):
        track=frames(name)
        seq=range(0,len(track),step)
        if name=='still':seq=[0,45,102,193,311,453]
        if name=='hello':seq=range(23,246,step)
        if name=='amble':seq=range(50,109,max(1,step//3))
        if name=='sprint':seq=range(48,91,max(1,step//3))
        if name=='hillside':seq=range(58,len(track),step+4)
        if '--dense' in sys.argv:seq=range(0,len(track),step)
        if '--slice' in sys.argv:
            first,last=map(int,arg('--slice','0:1').split(':'))
            seq=range(first,min(last,len(track)),step)
        ret={}
        worst={}
        for k in seq:
            row=cut(groups,track[k]);ret[k]=row
            for label,item in row.items():
                old=worst.get(label,(0,-1))
                worst[label]=max(old,(item['n'],k))
        results[name]=ret
        print(name,','.join(label+' '+str(w[0])+'@'+str(w[1]) for label,w in worst.items()),flush=True)
        spit(PROOF/(arg('--out','contact')+'.json'),results)
    if '--strict' in sys.argv and any(any(rows.values()) for rows in results.values()):
        raise ValueError('Intersections found, review the JSON file.')
if __name__=='__main__':main()
