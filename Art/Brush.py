"""Make a periodic, linear four-channel field for shader sampling. No source images."""
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent.parent/'Assets'/'Moss'/'Models'
D.mkdir(parents=True,exist_ok=True)
def fourier(n,rng,sx,sy,slope,axis=0.,power=1.):
    X=np.fft.rfftfreq(n)[None,:];Y=np.fft.fftfreq(n)[:,None]
    V=Y*np.cos(axis)-X*np.sin(axis)
    U=Y*np.sin(axis)+X*np.cos(axis)
    u=(U*sx)**2+(V*sy)**2
    transfer=1./(1.+np.power(u,power)*slope)
    transfer[0,0]=0.
    noisy=rng.normal(size=(n,n))
    R=np.fft.irfft2(np.fft.rfft2(noisy)*transfer)
    return (R-np.mean(R))/np.std(R)
def pigment(n=768):
    rng=np.random.default_rng(547533)
    # R broad tone, G independent moss fleck, B gouache drag, A small crossing blades.
    a=fourier(n,rng,193,196,.958,power=1.34)
    a+=.406*fourier(n,rng,76,57,.92,power=1.61)
    a+=.192*fourier(n,rng,26,27,1.14)
    a+=.121*fourier(n,rng,11,12,.86)
    b=fourier(n,rng,16,15,1.05,power=1.47)
    b+=.665*fourier(n,rng,6.47,4.24,1.12)
    b+=.36*fourier(n,rng,2.56,3.35,.76)
    c=fourier(n,rng,12.,61.7,1.15,.099,1.17)
    c+=.817*fourier(n,rng,4.76,24.,.898,-.128,1.24)
    c+=.42*fourier(n,rng,2.,8.11,.882)
    d=fourier(n,rng,5.18,14.18,1.03,-.8,1.27)
    d+=.74*fourier(n,rng,2.73,8.4,.877,.439)
    d+=.33*fourier(n,rng,2.16,5.4,.888,-.473)
    data=np.stack([a,b,c,d],-1)
    levels=np.std(data,axis=(0,1),keepdims=True)
    z=np.clip(128.+54.71*data/levels,0,255).astype('u1')
    z.tofile(D/'Gouache.bytes')
    print('ORIGIN pigment field',z.shape,z.mean(axis=(0,1)),flush=True)
if __name__=='__main__':pigment()

