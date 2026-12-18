"""Measure the worst short-range opacity jumps without modifying proof images.

Run on two matching LayersFloraBuild.CascadeLook() sheets. The first is the
unsoftened reference. Fail if any of three known intersections still has a
wide, coherent step. This is a near-field regression check, not a substitute
for inspecting the water and fog at gameplay distances.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image

# Board coordinates at native resolution. Sample 30px bands so fine leaf
# veins do not dominate, but curved contacts remain measurable. Blue carries
# the largest fog/leaf contrast. Luminance works better over pale water.
zones = (
    ('cup',413,255,525, (.31,.58,.11)),
    ('foam',348,630,780, (.31,.58,.11)),
    ('leaf',857,435,765, (0.,0.,1.)),
)
def score(path):
    with Image.open(path) as src:
        if src.size != (1596,1467):
            raise ValueError(f'Expected the original six views, got {src.size}')
        frame=np.asarray(src,dtype=np.float32)[:,:,:3]
    result=[]
    for label,y,x0,x1,weights in zones:
        signal=(frame[y-9:y+9,x0:x1] @ np.array(weights)).reshape(18,-1,30).mean(axis=2)
        edges=-np.diff(signal,axis=0).min(axis=0)
        result.append(float(np.median(edges)))
        print(path.name, label, 'step', f'{result[-1]:.3f}', 'of 255')
    return np.array(result)
if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('Spray.py original.png [new.png]')
    before=score(Path(sys.argv[1]))
    if len(sys.argv)>2:
        after=score(Path(sys.argv[2]))
        print('residual', (after/np.maximum(before,.001)).round(3))
        if np.any(after>before*.385+1.0):
            raise SystemExit('Inspect the plume again. At least one sharp jump remains.')
