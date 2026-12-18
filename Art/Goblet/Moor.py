"""Hand-polished timber at the threshold. Each part attaches to the curved
shell of the nest or to an actual rung. Dimensions are in Unity metres."""
from Nest import *

def lug(s,origin,R,i,sign):
    # Irregular wooden slots of the round lintel. The paler cut end
    # protrudes just enough to catch a highlight under the dark moss.
    nx,ny,d=R[:,0],R[:,1],-R[:,2]
    span=.205+.022*cos(i*5.761+sign)
    rad=.142+.014*sin(i*3.71+sign*2.)
    profile=np.array([(-.091,.67,.79),(-.026,.918,.96),(.049,1.,1.),
        (.084,.911,.955),(.091,.736,.701),(.074,.22,.16),(.074,.004,.004)])
    if s.far:profile=profile[[0,2,3,-1]]
    k=s.n(16,8)
    A=np.arange(k)[None,:]*TAU/k
    t=profile[:,0:1]
    width=profile[:,1:2]*rad
    h=profile[:,2:3]*span
    x=width*signed(np.sin(A),.43)
    y=h*signed(np.cos(A),.512)
    p=origin+point(x,y,-t+.016*np.sin(A*2+t*4.271)*profile[:,1:2]+.035*y*sign)@R.T
    c=hue('3f392a','7c7757',.173+.339*soft(-.057,.084,t)+.261*np.sin(A*2.143+t*3.43+sign))
    s.mesh('Mortised timber ear',p,c,WOOD,loop=True,st=curve_uv(x,y))
    if s.far:return
    pos=origin+d*.079
    tie=pos+.04*ny-.015*sign*nx
    s.ellipse('Weathered inset',tie,.038,.046,.007,'423922',WOOD,(nx,ny),10,4)
    s.orb('Split dowel',tie,(.036,.039,.025),'756143',WOOD,9,5,frame=R,power=.819)
    for j in (-1,1):
        q=origin+.07*d-ny*.083+.025*nx*j
        s.stroke('Join mark',[q-.036*nx,q+.018*d+.022*nx,q+.028*d+.067*nx],
                [.004,.009,.003],'453a26',WOOD,3,1,axis=d)
    # A few tufts taking hold along the outside of the arch.
    for j in range(5):
        q=origin+nx*sign*(.071+.013*sin(j*4.71))+.019*d+ny*j*.023
        t=q+nx*sign*(.062+.115*cos(i*1.789+j)**2)+ny*(.058+.132*sin(j*.938+i))+.057*d
        s.blade('Lintel moss',q,t,.028+.021*sin(i*2.31+j*3.758)**2,
                norm(ny+nx*.488), '30412f','627c39',MOSS,bend=.043*d,steps=4,cols=3)

def fringe(s,p,n,d,name):
    center=p.mean(0)
    width=norm(p-center)
    sideways=norm(np.cross(n,width))
    a=np.linspace(.0,TAU,len(p),endpoint=False)
    t=np.array([-.16,-.083,-.01,.039,.077,.117,.202,.251])[:,None]
    if s.far:t=t[[0,2,4,-1]]
    bulge=.087-.219*soft(.015,-.155,t)-.145*soft(.056,.251,t)
    bulge=bulge+.02*np.sin(13.*a+t*17.)+.015*np.cos(4.17*a+t*2.)
    q=p[None]+bulge[...,None]*n[None]+t[...,None]*width[None]
    b=soft(-.061,.113,t)*(.74+.116*np.sin(23.*a)+.221*np.cos(a*3.43))
    c=hue('1c3725','689444',b)
    c=hue(c,'497a44',soft(.101,.212,t))
    s.mesh('Ruffled window edge',q,c,MOSS,loop=True)
    if s.far:return
    rng=np.random.default_rng(317+len(name))
    for i in range(len(p)):
        if i%3==1:continue
        root=q[5,i]-.024*n[i]
        if i%4==0:
            s.orb('Lichen island',q[5,i],(.072,.079,.074),'4f7535',MOSS,7,5,ruffle=.155)
        # The tips grow around the opening, longer on the bottom rim.
        t=.1+.09*max(.0,-width[i,1])
        for j in (-1.,1.):
            tip=root+n[i]*.054+sideways[i]*rng.uniform(.043,.118)+j*width[i]*t*rng.uniform(.52,1.27)
            s.blade('Peat fibre',root,tip,rng.uniform(.026,.057),
                    norm(width[i]*.662+j*sideways[i]),'385e33','86a244',MOSS,bend=.052*n[i],
                    phase=i*5.11,steps=4,cols=3)

def tread(s,p,R,width,i):
    if s.far:
        s.timber('Weathered rung %02d'%i,p,(width,.117,.354),WOODROW[(i+4)%7],frame=R,bevel=.0)
        return
    # Each tread comes from a single split branch, sawn across the grain.
    # Cut outer shoulders, broad slightly concave middle, rounded front lip.
    k=14
    a=np.arange(k)[None,:]*TAU/k
    t=np.array([-1.,-.98,-.938,-.79,-.517,-.223,.045,.391,.499,.687,.917,.967,.993,1.])[:,None]
    y=.06*signed(np.cos(a),.513)
    z=-.181*signed(np.sin(a),.372)
    w=soft(.912,1.,abs(t))
    x=t*width*.5+.013*np.cos(4.2*a+i)*w+.023*np.sign(t)*np.sin(2.76*a+3.7*i)*w
    y=y*(1.-.164*w)+.011*(t**2-.1)+.006*np.sin(7*t+i+a*.64)
    z=z*(1.-.108*w)+.013*np.cos(t*4.21+a+i*1.145)
    q=p+point(x,y,z)@R.T
    c=col(WOODROW[(i+4)%7])
    tint=hue(c*.62,c*1.26,.498+.244*np.cos(3.*a+1.3*t+i)+.171*np.cos(8.*t+1.69*i+a)+.26*np.cos(a))
    tint=hue(tint,'6c7241',.384*soft(.417,.933,abs(t)))
    s.mesh('Weathered rung %02d'%i,q,tint,WOOD,loop=True,st=curve_uv(x,z+y))
    for side in (-1,1):
        cap=q[0 if side==-1 else -1]
        mid=cap.mean(axis=0)
        e=np.array([1.,.705,.393,.226,.047,.001])[:,None]
        end=mid[None,None]+(cap-mid)[None]*e[...,None]
        g=.16*np.sin(a*1.843+i)+.47+.213*np.cos(e*9.75-i*1.31)
        s.mesh('Growth rings',end,hue('55402b','a18353',g),WOOD,loop=True,flip=side==1,
               st=curve_uv(e*np.cos(a),e*np.sin(a)))
    # Thin dark checks in the heart, with the split concentrated at an end.
    for j in range(2):
        sign=-1 if (i+j)%2 else 1
        idx=np.arange(2,8) if sign<0 else np.arange(len(t)-3,len(t)-9,-1)
        edge=q[idx,j]+R[:,1]*.002
        s.stroke('Weathered rung checks',edge,[.004,.006,.003,.003,.002,.001],
                '453427',WOOD,3,1,axis=R[:,1])
    if i%4!=3:
        # A dark knot with one partly polished edge.
        a=1+(7*i)%2
        q0=q[5+i%4,a]+R[:,1]*.001
        s.orb('Weathered rung knot',q0,(.061,.0035,.024),'4c3724',WOOD,11,4,frame=R)
    if i%3==1:
        # Lashings loop underneath the diagonal stiles, outboard of boots.
        for direction in (-1.,1.):
            for j in range(3):
                root=.718*direction*RIGHT+p*v(0.,1.,1.)
                t=np.linspace(.0,TAU,16,endpoint=False)
                pos=root+point(direction*(.001+.012*j+.008*np.cos(t)),-.036+.117*signed(np.cos(t),.557),
                               .191*signed(np.sin(t),.539))
                s.stroke('Binding',pos,.009,'aa874b' if j==2 else '776036',THREAD,4,1,True,axis=RIGHT)
