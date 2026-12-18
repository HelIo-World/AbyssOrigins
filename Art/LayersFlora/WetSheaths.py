"""Scale leaves and small, curled epiphytes clinging to the older stalks.
Low tessellation, all silhouettes held in the same streamed stem slabs."""
from Highlands import *

def scale_leaves(artist,lines,crowns,sections):
    cells=np.asarray([(*c.p,c.r*1.1) for c in crowns])
    count=0
    for parent in lines:
        if parent.gene>=12 and parent.root.kind!=0:continue
        rng=np.random.default_rng(76626+parent.gene)
        y=parent.start-rng.uniform(7.,21.)
        while y>max(parent.stop+17.,-681.):
            if y< -147. and rng.random()<.48:
                y-=49
                continue
            trunk=parent.strength(y)
            r=rng.uniform(.74,1.49)*trunk
            startAngle=rng.uniform(0,TAU)
            step=(-1 if rng.random()<.5 else 1)*rng.uniform(.42,1.07)
            pads=cells[np.abs(cells[:,1]-y)<max(12,r*2.5)]
            for j in range(int(rng.choice([1,2,3],p=[.44,.42,.14]))):
                current=y+rng.uniform(.584,1.1)*trunk*j
                angle=startAngle+j*step
                out=wide(angle)
                side=spun(out)
                climb=parent.spine(current)
                section=parent.strength(current)
                R=r*(1.-.185*j)
                p=climb+out*(section+.52*R)
                if np.any(np.hypot(p[0]-pads[:,0],p[2]-pads[:,2])<pads[:,3]+1.53*R+1.):continue
                # Tips point into the chasm by the outer bank, never onto
                # the trail. Cap the reach above the hanging platform.
                if parent.gene>=12 and radial2(p)>radial2(climb):continue
                count+=1
                width=rng.uniform(.412,.846)
                rise=rng.uniform(.549,1.221)
                twist=side*(rng.uniform(-.42,.42)*R)
                t=np.array([0,.201,.391,.613,.871,1.])[:,None]
                base=climb+out*section*.49
                a=(np.arange(7)/7*TAU)[None,:]
                bulge=np.array([.663,.731,1.,.941,.618,.003])[:,None]
                bone=mix(base,climb+out*(section+R*1.344),t)
                bone+=UP*R*rise*(.27*np.sin(pi*t)+.667*t)
                bone+=twist*t*t
                x=.128*np.sin(a*2.+j)+.071*np.sin(a*3.+.343*j)
                thickness=np.array([.327,.266,.214,.146,.094,.003])[:,None]*R
                wing=width*R*bulge*np.sin(a)*(1.+x)
                vein=thickness*np.cos(a)+.129*R*bulge*np.sin(a)**2
                edge=R*bulge*x*np.abs(np.sin(a))
                q=bone[:,None,:]+side*wing[...,None]+UP*vein[...,None]+out*edge[...,None]
                shade=.233+.174*np.cos(a)+t*(.314+.206*np.cos(a))+.126*np.sin(a*3.+t)
                dye=hue('1b3431','749552',shade)
                block=int(floor((y-sections[0][0])/120.))
                artist.group=sectionName(block)
                artist.mesh('Drip scale',q,dye,MOSS,loop=True)
                if j==0:
                    # Short, tapering cilia underneath an older offshoot.
                    for sideSign in (-1.,1.):
                        z=q[3,3 if sideSign>0 else 4]
                        p=z+.031*UP*R
                        root=out*.072*R
                        tip=p-UP*rng.uniform(.23,.62)*R+side*sideSign*.053*R
                        tips=np.array([p-root,p+side*.079*sideSign*R,p+root,tip])
                        addmesh('Drooping tip',tips,[(0,1,3),(1,2,3),(2,0,3)],
                            np.array([col('446a42')]*3+[col('263832')]),MOSS,artist.group)
            y-=rng.uniform(38.,98.)
    print('Wet sheaths',count,flush=True)
