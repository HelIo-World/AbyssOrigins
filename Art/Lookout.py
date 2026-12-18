"""Conservative camera-to-water tests for the reflection pass. No color data.
Rays can be occluded by the ground only, never by mist, plants or the player."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Reach import *
def export_map():
    a,b=binary()
    ledger=json.loads((D/'Vale-sets.json').read_text())
    floor=bvh(a,b[:ledger[0][0]])
    down=Vector([0.,-1.,0.])
    # 64m square, 25cm cells. Keep the lowest sampled height in each cell,
    # then take the neighbourhood minimum. This errs on the side of drawing.
    n=256;step=64./n
    X=np.linspace(-32,32,n*2+1)
    z,x=np.meshgrid(X,X,indexing='ij')
    sample=np.fromiter((floor.ray_cast(Vector((i,42.,j)),down,82.)[0].y for i,j in zip(x.ravel(),z.ravel())),float,x.size)
    sample=sample.reshape(x.shape)
    h=np.minimum.reduce([sample[i:i+n*2:2,j:j+n*2:2] for j in range(3) for i in range(3)])
    h-=.038
    exact=sample.astype('<f4')
    h=np.pad(h,1,mode='edge')
    h=np.minimum.reduce([h[j:n+j,i:n+i] for i in range(3) for j in range(3)])
    # Read the actual water vertices including another point at each bank.
    a,_=binary('Brook')
    p=a['position'][a['paint'][:,2]==41].reshape(544,38,3)
    p=p[::2,::3,:]
    shore=np.array([floor.ray_cast(Vector((x,42.,z)),down,82.)[0].y for x,_,z in p.reshape(-1,3)]).reshape(p.shape[:2])
    valid=shore<p[:,:,1]+.032
    q=np.concatenate([p,valid[...,None].astype('f')],-1)
    order=np.argsort(abs(p[:,0,2]-4.))
    with (OUT/'Cove.bytes').open('wb') as out:
        h.astype('<f4').tofile(out)
        exact.tofile(out)
        q[order].astype('<f4').tofile(out)
    print('ORIGIN brook',h.size,'heights',q.shape,valid.sum(),'samples')
if __name__=='__main__':export_map()

