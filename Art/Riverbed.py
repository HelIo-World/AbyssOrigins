"""Trace the actual planted channel. Cache the 4 cm surface survey outside Assets."""
import sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Reach import *
def trace():
    import Basin
    a,b=binary()
    water,_=binary('Brook')
    key=hashlib.sha256((OUT/'Vale.meshbin').read_bytes()).hexdigest()
    assert key==json.loads((D/'Skylight.json').read_text())['model']
    N=896
    S=36./N
    z,x=np.meshgrid(-11.+S*(np.arange(N)+.5),-18.+S*(np.arange(N)+.5),indexing='ij')
    center,width,h=Basin.channel(z)
    sheet=water['position'][water['paint'][:,2]==41].reshape(544,38,3)
    level=np.interp(z,sheet[:,0,2],sheet[:,0,1])
    distance=x-center
    margin=width-abs(distance)
    waterHeight=np.clip(margin-.14,-.2,.56)
    proximity=margin>-.68
    floor=bvh(a,b)
    direction=Vector((0.,-1.,0.))
    down=floor.ray_cast
    def depths():
        for xx,yy,zz in zip(x[proximity],level[proximity],z[proximity]):
            hit=down(Vector((xx,yy+.46,zz)),direction,1.51)
            # Terrain more than .46 m above its water level is not a void.
            if hit[0] is None:yield -.46
            else:yield hit[3]-.46
    waterHeight[proximity]=np.fromiter(depths(),float,int(proximity.sum()))
    slope=np.gradient(center,S,axis=0)
    np.savez_compressed(D/'cache/Stream.npz',key=key,d=waterHeight.astype('f'),lateral=distance.astype('f'),
        width=width.astype('f'),level=level.astype('f'),slope=slope.astype('f'),cell=S)
    print('ORIGIN survey',N,int(proximity.sum()),'wet area',round((waterHeight>0).sum()*S*S,3),flush=True)
if __name__=='__main__':trace()
