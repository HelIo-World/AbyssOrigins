"""Endemic pollinators. Quills are articulated at x=0 by Watershed.
Coordinate convention +Z forward, metres. Both mesh levels share roots."""
from Calyx import *

def make(name,low):
    s=Sketch(low)
    mist=name=='Mistwing'
    s.group='01 Velvet thorax'
    s.orb('Thorax',v(0,0,0),[.014,.014,.041],'2d2534',BARK,s.n(11,6),s.n(8,4))
    s.orb('Abdomen',v(0,0,-.046),[.008,.009,.042],'ce9243' if mist else '794437',BARK,s.n(9,5),s.n(7,4))
    s.orb('Hood',v(0,.003,.038),[.014,.012,.012],'ebc572',BARK,s.n(10,6),s.n(7,4))
    for sign in (-1,1):
        if not low:
            s.stroke('Clubbed feeler',[v(.006*sign,.004,.041),v(.015*sign,.02,.062),v(.037*sign,.023,.081)],[.0015,.00086,.0019],'493040',BARK,5,3)
            s.orb('Eye',v(.0098*sign,.007,.044),[.005,.006,.005],'162335',BARK,7,4)
        for fore in (False,True):
            s.group='02 Forewing' if fore else '03 Tailed hindwing'
            n=s.n(25,8);m=s.n(23,9)
            t=np.linspace(0,1,n)[:,None]
            u=np.linspace(-1,1,m)[None,:]
            radius=(.19 if mist else .148) if fore else (.147 if mist else .116)
            x=.005+radius*t
            w=np.maximum(.002,np.sin(pi*(.013+.986*t))**.66)
            width=(.069 if fore else .058)*w*(.47+.79*t)
            if fore:
                z=.011+(.106 if mist else .065)*t**1.86+width*u
            else:
                tip=np.exp(-((t-.77)/.081)**2)
                z=-.026-.063*t+width*u-(.104 if mist else .041)*tip*((1-u)*.5)**2
            y=t*(.031+.011*u+.009*u**2)+.016*w-.01*t**3+(.003 if fore else -.004)
            P=point(sign*x,y,z)
            pulse=np.cos(14*u+.85*np.cos(5.6*t))
            val=.32+.51*t+.24*pulse
            c=hue('216680' if mist else 'b43828','b7fded' if mist else 'ffce54',val)
            edge=soft(.66,.91,np.abs(u))+.83*soft(.78,.94,t)+soft(.17,.03,t)
            c=hue(c,'163848' if mist else '452439',edge)
            c=hue(c,'f9f4be',soft(.56,.04,np.abs(u-.671))*soft(.67,.982,pulse)*soft(.36,.64,t))
            eye=((t-.72)/.143)**2+((u+.26)/.341)**2
            c=hue(c,'fff0ad',soft(1.1,.78,eye))
            c=hue(c,'213645',soft(.63,.39,eye))
            c=hue(c,'a8e9f9' if mist else 'ffc754',soft(.215,.021,eye))
            s.mesh('Wing with ocellus',P,c,FLOWER,flip=sign>0,weight=-11. if fore else -12.)
