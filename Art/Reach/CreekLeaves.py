"""Recover the live creek support mask without altering any seed or master."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import Flora, Frost
import numpy as np

def verify(tag,seeds):
    stored=np.fromfile(Flora.OUT/(tag+'.bytes'),dtype='<f4').reshape(-1,12)
    if stored.shape!=seeds.shape or not np.allclose(stored,seeds,rtol=0,atol=1.e-5):
        raise ValueError('Seed coordinates do not match tag '+tag)
    print('ANCHOR reprojected',tag,len(seeds),flush=True)

if __name__=='__main__':
    removed=Frost.scatter(verify,Flora.seeds)
    Frost.anchors(removed,'--check' in sys.argv)
