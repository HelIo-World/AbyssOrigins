"""Soft, centimetre-scale ambient and cast occlusion under the flower beds.
Two fields in a 36 x 36 m chart. Only the plants are projected here; the
characters and rocks are lit independently. No dependency on a camera."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Form import *
N=2048
def chart():
    lo=np.array([-18.,-12.45])
    r=N/36.
    pads=np.zeros((N,N,2),np.float32)
    ii=np.zeros((N,N),np.float32)
    def stamp(pts,lobe,w,sigma):
        # Continuous splat, accumulating energy before optical depth.
        ix=(pts-lo)*r-.5
        ok=((ix[:,0]>=.0)&(ix[:,1]>=.0)&(ix[:,0]<N-1.)&(ix[:,1]<N-1.))
        ix=ix[ok]
        x,y=np.floor(ix).astype(int).T
        u,v=(ix-np.floor(ix)).T
        ii.fill(0.)
        for i,a in enumerate((1-u,u)):
            for j,b in enumerate((1-v,v)):
                np.add.at(ii,(y+j,x+i),a*b*w[ok])
        val=ii
        sr=sigma*r
        for axis in range(2):
            out=val.copy()
            for j in range(1,1+int(3.079*sr)):
                wj=np.exp(-.5*(j/sr)**2)
                if axis==0:
                    out[j:]+=wj*val[:-j];out[:-j]+=wj*val[j:]
                else:
                    out[:,j:]+=wj*val[:,:-j];out[:,:-j]+=wj*val[:,j:]
            val=out
        pads[:,:,lobe]+=val
    for k,(names,wr,rad,amp,hs,shadow) in enumerate([
        (['Spike','Fescue'],.498,.029,.266,.072,.043),
        (['Eden','Bold','Lilac'],.399,.029,.632,.156,.036),
        (['Bay'],.513,.092,.662,.221,.109)]):
        seeds=np.concatenate([np.fromfile(OUT/(s+'.bytes'),dtype='<f4').reshape(-1,12) for s in names])
        pts=seeds[:,[0,2]].astype('d')
        scale=seeds[:,3]
        stamp(pts,0,wr*scale,rad)
        spin=seeds[:,7];cs=np.cos(spin);sn=np.sin(spin)
        offset=seeds[:,[4,6]]*hs-hs*np.array([.3367,-.1642])/.9272
        if k==1:
            offset+=np.column_stack((-.018*cs+.016*sn,.018*sn+.016*cs))
        stamp(pts+offset*scale[:,None],1,amp*scale,shadow)
    out=np.rint((1.-np.exp(-pads))*255.).astype('u1')
    out.tofile(OUT/'Lowshade.bytes')
    print("ORIGIN floor contact",N,np.percentile(out[650:1100,850:1150],[10,50,90],axis=(0,1)))
if __name__=='__main__':chart()

