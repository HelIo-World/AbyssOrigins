"""Dressed profile and bare face alignment. No changes to the master."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Art'/'Riko'))
from Create import *
import Rigging
Rigging.check_master()
assemble()
p=[o for o in data if o['p'][:,1].min()<=438]
clay=[o for o in data if o['group'] in (FACE,NECK,EYES,LIPS)]
seq=[Draft.take(p,a,box=388,centre=(0,263,0),w=521,h=437,ss=2,blink=0,mouth=m)
      for a,m in [(0,1),(-37,1),(-90,1),(38,.7),(90,.65),(-116,1)]]
seq+=[Draft.take(clay,a,box=368,centre=(0,203,0),w=521,h=437,ss=2,blink=0,mouth=1,clay=True,ink=.01) for a in [0,-37,-90]]
Draft.sheet('occiput',seq,3)
Ys=np.concatenate([o['p'] for o in data if o['name'].startswith('Cheek ')])
X,Y,Z=Ys.T
for h in [223,242,266,290,301,310]:
    row=abs(Y-h)<3.
    print(h,X[row].ptp() if hasattr(X,'ptp') else np.ptp(X[row]),np.ptp(Z[row]),flush=True)
