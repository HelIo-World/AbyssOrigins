"""Detect unit mistakes in geometric contact and verify the imported data.
Near and wide-radius visibility are monotone for every measured ray. Check
both levels and require sufficient spread to distinguish dark and light."""
from Library import *
import sys
tag='after' if '--strict' in sys.argv else 'before'
rows={};problems=[]
for name in NAMES:
    for suffix in ('','Far'):
        label=name+suffix
        v,f=header(ASSET/'Mesh'/(label+'.meshbin'))
        keep=~np.isin(v['paint'][:,2],[109.,110.,115.,118.])
        ao=v['ao'][keep].astype(np.float32)
        rev=np.count_nonzero(ao[:,0]<ao[:,1]-.0005)
        spread=np.percentile(ao,[1,25,50,75,99],axis=0)
        result=dict(centiles=spread.round(4).tolist(),mean=ao.mean(axis=0).round(5).tolist(),
            samples=len(ao),invertedNear=int(rev))
        rows[label]=result
        print(label,len(ao),rev,*np.round(result['mean'],3))
        if rev>0:problems.append(label)
        if not suffix and np.max(np.ptp(ao,axis=0))<.03:problems.append(label+' flat')
report=dict(groups=rows,problems=problems)
(PROOF/('visibility_'+tag+'.json')).write_text(json.dumps(report,indent=2)+'\n','utf-8')
print('Bad meshes',len(problems),problems)
if '--strict' in sys.argv and problems:raise SystemExit(1)
